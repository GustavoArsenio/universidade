"""Protocolo de enquadramento para comunicação cliente-servidor local.

Frame: 4 bytes unsigned length (network byte order) + payload JSON UTF-8.

Limitações conhecidas: bind loopback não autentica processos locais e este
protocolo não é serviço para exposição remota. Não usar sem camada adicional
de autenticação/criptografia se exposto além de localhost.
"""

import json
import socket
import struct

DEFAULT_HOST = "127.0.0.1"
DEFAULT_PORT = 9998
MAX_FRAME_BYTES = 65536


def send_message(sock: socket.socket, message: dict) -> None:
    """Envia uma mensagem como frame de comprimento + JSON UTF-8."""
    payload = json.dumps(message, ensure_ascii=False).encode("utf-8")
    if len(payload) > MAX_FRAME_BYTES:
        raise ValueError(f"Payload excede {MAX_FRAME_BYTES} bytes antes do envio")
    header = struct.pack("!I", len(payload))
    sock.sendall(header + payload)


def receive_message(sock: socket.socket) -> dict | None:
    """Recebe um frame completo ou retorna None em EOF limpo.

    Levanta ValueError se o frame for truncado, tiver comprimento inválido,
    contiver JSON não-objeto ou for profundamente aninhado (RecursionError).
    """
    # Lê cabeçalho de 4 bytes
    header = b""
    while len(header) < 4:
        chunk = sock.recv(4 - len(header))
        if not chunk:
            if header:
                raise ValueError("Frame truncado no cabeçalho")
            return None  # EOF limpo antes de qualquer byte
        header += chunk

    length = struct.unpack("!I", header)[0]

    # Valida comprimento
    if length == 0:
        raise ValueError("Comprimento zero inválido")
    if length > MAX_FRAME_BYTES:
        raise ValueError(f"Frame excede {MAX_FRAME_BYTES} bytes")

    # Lê corpo em loop até o comprimento exato
    body = b""
    while len(body) < length:
        chunk = sock.recv(min(4096, length - len(body)))
        if not chunk:
            raise ValueError("Frame truncado no corpo")
        body += chunk

    # Decodifica e valida JSON objeto; captura RecursionError de JSON profundo
    try:
        message = json.loads(body.decode("utf-8"))
    except (json.JSONDecodeError, UnicodeDecodeError) as exc:
        raise ValueError("JSON inválido no frame") from exc
    except RecursionError as exc:
        raise ValueError("JSON profundamente aninhado rejeitado") from exc

    if not isinstance(message, dict):
        raise ValueError("Frame não contém objeto JSON")

    return message


def validate_request(request: dict) -> tuple[bool, str]:
    """Valida estrutura de request. Retorna (válido, mensagem_erro)."""
    if not isinstance(request, dict):
        return False, "Requisição inválida"

    # Exige exatamente as chaves 'method' e 'data'; nenhum extra ou ausente
    expected_keys = {"method", "data"}
    actual_keys = set(request.keys())
    if actual_keys != expected_keys:
        return False, "Envelope deve conter exatamente as chaves method e data"

    method = request["method"]
    data = request["data"]

    if method not in ("add", "read", "remove"):
        return False, "Método desconhecido"

    if method == "add":
        if not isinstance(data, dict):
            return False, "Dados inválidos para add"
        required = {"nome", "cpf", "endereco"}
        if set(data.keys()) != required:
            return False, "Campos obrigatórios ausentes ou extras"
        for key in required:
            if not isinstance(data[key], str):
                return False, f"Campo {key} deve ser string"

    elif method in ("read", "remove"):
        if not isinstance(data, str):
            return False, "Dados devem ser string para read/remove"

    return True, ""


def make_response(ok: bool, message: str = "", data=None) -> dict:
    """Cria envelope de resposta padrão."""
    return {
        "ok": ok,
        "message": message,
        "data": data if data is not None else None,
    }
