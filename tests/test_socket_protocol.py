"""Testes unitários para protocolo socket com fake sockets e manager sintético."""

import json
import struct
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from sistemas_distribuidos.Sockets.protocol import (
    MAX_FRAME_BYTES,
    receive_message,
    send_message,
    validate_request,
)


# ---------------------------------------------------------------------------
# FakeSocket helpers
# ---------------------------------------------------------------------------

class FakeSocket:
    """Socket fake para testes sem operações de rede reais."""

    def __init__(self):
        self._buffer = bytearray()
        self._eof_sent = False

    def sendall(self, data):
        if self._eof_sent:
            raise OSError("Socket fechado")
        self._buffer.extend(data)

    def recv(self, bufsize):
        if not self._buffer:
            return b""
        chunk = bytes(self._buffer[:bufsize])
        self._buffer = self._buffer[len(chunk):]
        return chunk

    def close(self):
        self._eof_sent = True


class SlowSocket:
    """Socket que devolve no máximo 2 bytes por chamada recv (fragmentação forçada)."""

    def __init__(self, data: bytes):
        self._data = data
        self._pos = 0

    def recv(self, bufsize):
        chunk = self._data[self._pos : self._pos + min(bufsize, 2)]
        self._pos += len(chunk)
        return chunk if chunk else b""


class DuplexFakeSocket:
    """Fake duplex que limita recv e separa os bytes de saída."""

    def __init__(self, incoming: bytes, max_recv: int = 2):
        self.incoming = bytearray(incoming)
        self.sent = bytearray()
        self.max_recv = max_recv
        self.closed = False

    def recv(self, bufsize):
        size = min(bufsize, self.max_recv, len(self.incoming))
        chunk = bytes(self.incoming[:size])
        del self.incoming[:size]
        return chunk

    def sendall(self, data):
        if self.closed:
            raise OSError("Socket fechado")
        self.sent.extend(data)

    def close(self):
        self.closed = True


# ---------------------------------------------------------------------------
# Req 1: send_message size limit
# ---------------------------------------------------------------------------

class TestSendMessageSizeLimit(unittest.TestCase):
    """send_message rejeita payload > MAX_FRAME_BYTES antes de enviar qualquer byte."""

    def test_payload_at_limit_succeeds(self):
        """Payload exatamente em MAX_FRAME_BYTES é aceito."""
        sock = FakeSocket()
        overhead = len(json.dumps({"method": "read", "data": ""}, ensure_ascii=False).encode("utf-8"))
        padding_len = MAX_FRAME_BYTES - overhead
        if padding_len < 0:
            self.skipTest("MAX_FRAME_BYTES muito pequeno para este teste")
        message = {"method": "read", "data": "A" * padding_len}
        encoded = json.dumps(message, ensure_ascii=False).encode("utf-8")
        if len(encoded) != MAX_FRAME_BYTES:
            diff = len(encoded) - MAX_FRAME_BYTES
            if diff > 0:
                message["data"] = "A" * (padding_len - diff)
            encoded = json.dumps(message, ensure_ascii=False).encode("utf-8")
        self.assertEqual(len(encoded), MAX_FRAME_BYTES)
        send_message(sock, message)
        self.assertGreater(len(sock._buffer), 0)

    def test_payload_one_byte_over_raises(self):
        """Payload um byte acima do limite levanta ValueError antes de enviar."""
        sock = FakeSocket()
        base = {"method": "read", "data": ""}
        overhead = len(json.dumps(base, ensure_ascii=False).encode("utf-8"))
        padding_len = MAX_FRAME_BYTES - overhead + 1
        message = {"method": "read", "data": "A" * padding_len}
        encoded = json.dumps(message, ensure_ascii=False).encode("utf-8")
        self.assertGreater(len(encoded), MAX_FRAME_BYTES)
        with self.assertRaises(ValueError):
            send_message(sock, message)
        self.assertEqual(len(sock._buffer), 0)


# ---------------------------------------------------------------------------
# Req 2: validate_request strict keys + RecursionError
# ---------------------------------------------------------------------------

class TestValidateRequestStrict(unittest.TestCase):
    """validate_request exige exatamente method e data."""

    def test_extra_key_fails(self):
        request = {"method": "read", "data": "x", "extra": 1}
        valid, msg = validate_request(request)
        self.assertFalse(valid)
        self.assertIn("exatamente", msg.lower())

    def test_missing_data_key_fails(self):
        request = {"method": "read"}
        valid, msg = validate_request(request)
        self.assertFalse(valid)

    def test_missing_method_key_fails(self):
        request = {"data": "x"}
        valid, msg = validate_request(request)
        self.assertFalse(valid)

    def test_valid_exact_keys_passes(self):
        request = {"method": "read", "data": "x"}
        valid, _ = validate_request(request)
        self.assertTrue(valid)


class TestRecursionErrorControlled(unittest.TestCase):
    """JSON profundamente aninhado vira ValueError controlado, não RecursionError."""

    def test_deep_nesting_raises_value_error_not_recursion(self):
        """receive_message levanta ValueError (não RecursionError) para JSON profundo."""
        sock = FakeSocket()
        # Criar JSON com 2000 níveis de aninhamento
        deep = "[" * 2000 + "]" * 2000
        payload = deep.encode("utf-8")
        header = struct.pack("!I", len(payload))
        sock._buffer.extend(header + payload)
        sock.close()

        with self.assertRaises(ValueError):
            receive_message(sock)


# ---------------------------------------------------------------------------
# Req 4: Fragmentação forçada e handler com socketpair
# ---------------------------------------------------------------------------

class TestFragmentation(unittest.TestCase):
    """recv devolve no máximo poucos bytes por chamada; frames são remontados."""

    def test_fragmented_frame_reconstructed(self):
        """Frame enviado em fragmentos de 2 bytes é remontado corretamente."""
        message = {"method": "read", "data": "Teste"}
        payload = json.dumps(message, ensure_ascii=False).encode("utf-8")
        header = struct.pack("!I", len(payload))
        raw = header + payload

        sock = SlowSocket(raw)
        result = receive_message(sock)
        self.assertIsNotNone(result)
        self.assertEqual(result["method"], "read")
        self.assertEqual(result["data"], "Teste")

    def test_fragmented_large_payload(self):
        """Payload grande fragmentado em 2 bytes é remontado."""
        message = {"method": "add", "data": {"nome": "José Silva", "cpf": "123.456.789-00", "endereco": "Rua das Flores, 123"}}
        payload = json.dumps(message, ensure_ascii=False).encode("utf-8")
        header = struct.pack("!I", len(payload))
        raw = header + payload

        sock = SlowSocket(raw)
        result = receive_message(sock)
        self.assertIsNotNone(result)
        self.assertEqual(result["data"]["nome"], "José Silva")


class TestHandlerSocketPair(unittest.TestCase):
    """Handler processa request sintético e responde corretamente."""

    def _make_manager(self):
        class SyntheticManager:
            def __init__(self):
                self.clientes_dict = {}

        return SyntheticManager()

    def test_read_response_ok_no_path_and_socket_closed(self):
        """Handler processa read, responde ok sem path e fecha socket no EOF."""
        from sistemas_distribuidos.Sockets.server.src.main import serve_connection

        manager = self._make_manager()

        class FakeCliente:
            def __init__(self):
                self.nome = "Teste"
                self.cpf = "000.000.000-00"
                self.endereco = "Rua X"

        manager.clientes_dict["Teste"] = FakeCliente()

        request_writer = FakeSocket()
        send_message(request_writer, {"method": "read", "data": "Teste"})
        handler_socket = DuplexFakeSocket(bytes(request_writer._buffer))
        serve_connection(handler_socket, manager)

        response_reader = FakeSocket()
        response_reader._buffer = handler_socket.sent.copy()
        final_response = receive_message(response_reader)
        self.assertIsNotNone(final_response)
        self.assertTrue(final_response["ok"])
        self.assertEqual(final_response["data"]["nome"], "Teste")
        self.assertNotIn("path", final_response["data"])
        self.assertTrue(handler_socket.closed)

    def test_server_binds_loopback_and_closes_connection_on_load_failure(self):
        """run_server mantém bind local e fecha o accepted socket se load falha."""
        from unittest.mock import patch

        from sistemas_distribuidos.Sockets.server.src import main as server_main

        class AcceptedSocket:
            closed = False

            def close(self):
                self.closed = True

        class Listener:
            def __init__(self, accepted):
                self.accepted = accepted
                self.bound = None

            def __enter__(self):
                return self

            def __exit__(self, exc_type, exc, traceback):
                return False

            def bind(self, address):
                self.bound = address

            def listen(self, backlog):
                self.backlog = backlog

            def accept(self):
                return self.accepted, ("127.0.0.1", 12345)

        class BrokenManager:
            def __init__(self, path_info):
                self.path_info = path_info

            def load_meta_dados(self):
                raise RuntimeError("synthetic load failure")

        accepted = AcceptedSocket()
        listener = Listener(accepted)
        with patch.object(server_main.socket, "socket", return_value=listener):
            with patch.object(server_main, "Gerenciador_clientes", BrokenManager):
                with self.assertRaisesRegex(RuntimeError, "synthetic"):
                    server_main.run_server(data_path="synthetic-only")

        self.assertEqual(listener.bound, ("127.0.0.1", server_main.DEFAULT_PORT))
        self.assertTrue(accepted.closed)

    def test_run_server_has_no_host_override(self):
        """API não permite ampliar o bind além do loopback."""
        import inspect

        from sistemas_distribuidos.Sockets.server.src.main import run_server

        self.assertNotIn("host", inspect.signature(run_server).parameters)


# ---------------------------------------------------------------------------
# Req 5: Client valida envelope antes de acessar data.items()
# ---------------------------------------------------------------------------

class TestClientEnvelopeValidation(unittest.TestCase):
    """Cliente valida envelope recebido antes de usar; erro genérico sem traceback."""

    def test_data_not_dict_shows_generic_error(self):
        """Se data não é dict, _send_and_display mostra erro genérico."""
        from sistemas_distribuidos.Sockets.client.src.user_interface import Interface

        response_writer = FakeSocket()
        send_message(response_writer, {"ok": True, "message": "Encontrado", "data": "não é dict"})
        sock = DuplexFakeSocket(bytes(response_writer._buffer))
        ui = Interface(sock)
        from contextlib import redirect_stdout
        from io import StringIO

        output = StringIO()
        with redirect_stdout(output):
            ui._send_and_display({"method": "read", "data": "Teste"})
        self.assertIn("formato inesperado", output.getvalue())

    def test_validate_response_non_dict_raises(self):
        """_validate_response levanta ValueError se resposta não é dict."""
        from sistemas_distribuidos.Sockets.client.src.user_interface import Interface

        sock = FakeSocket()
        ui = Interface(sock)

        with self.assertRaises(ValueError):
            ui._validate_response("não é dict")

    def test_validate_response_missing_ok_raises(self):
        """_validate_response levanta ValueError se ok não é booleano."""
        from sistemas_distribuidos.Sockets.client.src.user_interface import Interface

        sock = FakeSocket()
        ui = Interface(sock)

        with self.assertRaises(ValueError):
            ui._validate_response({"message": "sem ok"})


# ---------------------------------------------------------------------------
# Req 3 + 6: Import safety — sem efeito de rede durante import
# ---------------------------------------------------------------------------

class TestImportSafety(unittest.TestCase):
    """Imports não criam sockets, não conectam, não fazem bind."""

    def test_client_import_no_network(self):
        """Importar cliente não cria socket nem conecta."""
        self._load_entrypoints_with_socket_creation_blocked()

    def test_server_import_no_network(self):
        """Importar servidor não faz bind nem aceita conexões."""
        self._load_entrypoints_with_socket_creation_blocked()

    def _load_entrypoints_with_socket_creation_blocked(self):
        project_root = Path(__file__).resolve().parents[1]
        client_py = project_root / "sistemas_distribuidos" / "Sockets" / "client" / "src" / "main.py"
        server_py = project_root / "sistemas_distribuidos" / "Sockets" / "server" / "src" / "main.py"
        script = f"""
import builtins
import importlib.util
import io
import os
import socket
def blocked(*args, **kwargs):
    raise AssertionError('socket operation during import')
def forbidden_path(path):
    try:
        normalized = os.fspath(path).replace('\\\\', '/').lower()
    except TypeError:
        return False
    return '/server/data/' in normalized or normalized.endswith('/server/data') or normalized.endswith('.zip')
real_builtin_open = builtins.open
real_io_open = io.open
real_listdir = os.listdir
real_scandir = os.scandir
def guarded_builtin_open(path, *args, **kwargs):
    if forbidden_path(path):
        raise AssertionError('forbidden project data read during import')
    return real_builtin_open(path, *args, **kwargs)
def guarded_io_open(path, *args, **kwargs):
    if forbidden_path(path):
        raise AssertionError('forbidden project data read during import')
    return real_io_open(path, *args, **kwargs)
def guarded_listdir(path='.'):
    if forbidden_path(path):
        raise AssertionError('forbidden project data listing during import')
    return real_listdir(path)
def guarded_scandir(path='.'):
    if forbidden_path(path):
        raise AssertionError('forbidden project data listing during import')
    return real_scandir(path)
socket.socket = blocked
socket.create_connection = blocked
builtins.open = guarded_builtin_open
io.open = guarded_io_open
os.listdir = guarded_listdir
os.scandir = guarded_scandir
for name, path, expected in (
    ('client_entry', r'{client_py}', 'run_client'),
    ('server_entry', r'{server_py}', 'run_server'),
):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    assert callable(getattr(module, expected))
"""
        with tempfile.TemporaryDirectory() as tmpdir:
            result = subprocess.run(
                [sys.executable, "-c", script], capture_output=True, cwd=tmpdir, timeout=10
            )
        self.assertEqual(
            result.returncode,
            0,
            f"Import isolado/seguro falhou:\n{result.stderr.decode()}",
        )

    def test_client_main_file_absolute_path(self):
        """Carregar client/src/main.py por caminho absoluto com cwd temporário funciona."""
        project_root = Path(__file__).resolve().parents[1]
        main_py = project_root / "sistemas_distribuidos" / "Sockets" / "client" / "src" / "main.py"

        with tempfile.TemporaryDirectory() as tmpdir:
            result = subprocess.run(
                [sys.executable, "-c", f"import importlib.util; spec = importlib.util.spec_from_file_location('m', r'{main_py}'); mod = importlib.util.module_from_spec(spec); spec.loader.exec_module(mod)"],
                capture_output=True,
                cwd=tmpdir,
                timeout=10,
            )
        self.assertEqual(result.returncode, 0, f"Import por caminho absoluto falhou:\n{result.stderr.decode()}")

    def test_server_main_file_absolute_path(self):
        """Carregar server/src/main.py por caminho absoluto com cwd temporário funciona."""
        project_root = Path(__file__).resolve().parents[1]
        main_py = project_root / "sistemas_distribuidos" / "Sockets" / "server" / "src" / "main.py"

        with tempfile.TemporaryDirectory() as tmpdir:
            result = subprocess.run(
                [sys.executable, "-c", f"import importlib.util; spec = importlib.util.spec_from_file_location('m', r'{main_py}'); mod = importlib.util.module_from_spec(spec); spec.loader.exec_module(mod)"],
                capture_output=True,
                cwd=tmpdir,
                timeout=10,
            )
        self.assertEqual(result.returncode, 0, f"Import por caminho absoluto falhou:\n{result.stderr.decode()}")


# ---------------------------------------------------------------------------
# Testes existentes preservados (framing básico)
# ---------------------------------------------------------------------------

class TestProtocolFraming(unittest.TestCase):
    """Testa framing de mensagens com fake sockets."""

    def test_roundtrip_unicode(self):
        sock = FakeSocket()
        request = {"method": "add", "data": {"nome": "José", "cpf": "123.456.789-00", "endereco": "São Paulo"}}
        send_message(sock, request)
        recv_sock = FakeSocket()
        recv_sock._buffer = sock._buffer.copy()
        sock.close()
        received = receive_message(recv_sock)
        self.assertIsNotNone(received)
        self.assertEqual(received["method"], "add")
        self.assertEqual(received["data"]["nome"], "José")

    def test_truncated_header(self):
        recv_sock = FakeSocket()
        recv_sock._buffer.extend(bytes([0, 5]))
        recv_sock.close()
        with self.assertRaises(ValueError):
            receive_message(recv_sock)

    def test_truncated_body(self):
        recv_sock = FakeSocket()
        payload = b'{"method":"read"}'
        header = struct.pack("!I", len(payload))
        recv_sock._buffer.extend(header + payload[:5])
        recv_sock.close()
        with self.assertRaises(ValueError):
            receive_message(recv_sock)

    def test_clean_eof_before_header(self):
        recv_sock = FakeSocket()
        recv_sock.close()
        result = receive_message(recv_sock)
        self.assertIsNone(result)

    def test_zero_length_frame(self):
        recv_sock = FakeSocket()
        header = struct.pack("!I", 0)
        recv_sock._buffer.extend(header)
        recv_sock.close()
        with self.assertRaises(ValueError):
            receive_message(recv_sock)

    def test_oversize_frame_no_allocation(self):
        header = struct.pack("!I", 70000)
        class HeaderOnlySocket:
            def __init__(self):
                self.calls = 0

            def recv(self, size):
                self.calls += 1
                if self.calls == 1:
                    return header
                raise AssertionError("o parser tentou ler corpo oversize")

        recv_sock = HeaderOnlySocket()
        with self.assertRaisesRegex(ValueError, "excede"):
            receive_message(recv_sock)
        self.assertEqual(recv_sock.calls, 1)

    def test_invalid_json(self):
        recv_sock = FakeSocket()
        payload = b"{invalid json"
        header = struct.pack("!I", len(payload))
        recv_sock._buffer.extend(header + payload)
        recv_sock.close()
        with self.assertRaises(ValueError):
            receive_message(recv_sock)

    def test_non_object_json(self):
        recv_sock = FakeSocket()
        payload = b"[1,2,3]"
        header = struct.pack("!I", len(payload))
        recv_sock._buffer.extend(header + payload)
        recv_sock.close()
        with self.assertRaises(ValueError):
            receive_message(recv_sock)


class TestRequestValidationBasic(unittest.TestCase):
    """Validação básica de requests."""

    def test_valid_add_request(self):
        request = {"method": "add", "data": {"nome": "Teste", "cpf": "123", "endereco": "Rua"}}
        valid, _ = validate_request(request)
        self.assertTrue(valid)

    def test_invalid_method(self):
        request = {"method": "delete", "data": "Teste"}
        valid, msg = validate_request(request)
        self.assertFalse(valid)

    def test_add_missing_fields(self):
        request = {"method": "add", "data": {"nome": "Teste"}}
        valid, _ = validate_request(request)
        self.assertFalse(valid)

    def test_read_non_string_data(self):
        request = {"method": "read", "data": 123}
        valid, _ = validate_request(request)
        self.assertFalse(valid)


if __name__ == "__main__":
    unittest.main()
