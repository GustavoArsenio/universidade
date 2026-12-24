import builtins
import importlib.util
import io
import subprocess
import sys
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from unittest.mock import patch

TARGET = str(
    Path(__file__).resolve().parent.parent
    / "orientacao_obj"
    / "impar_par_GustavoArsenioDeSousa.py"
)


def _load_module():
    """Carrega o módulo alvo sem efeitos colaterais de input()."""
    spec = importlib.util.spec_from_file_location("impar_par", TARGET)
    module = importlib.util.module_from_spec(spec)

    def _fail_input(*args, **kwargs):
        raise AssertionError("input() foi chamado durante a importação do módulo")

    original_input = builtins.input
    previous_stdout = sys.stdout
    captured = io.StringIO()
    try:
        builtins.input = _fail_input
        sys.stdout = captured
        spec.loader.exec_module(module)
    finally:
        builtins.input = original_input
        sys.stdout = previous_stdout
    return module, captured


class TestParidade(unittest.TestCase):

    # ── Import sem efeitos colaterais ──────────────────────────────────────
    def test_import_sem_chamar_input(self):
        """Importação não deve chamar input() nem imprimir nada."""
        mod, captured = _load_module()
        self.assertTrue(hasattr(mod, "paridade"))
        self.assertEqual(captured.getvalue(), "")

    # ── Casos válidos: paridade pura ────────────────────────────────────────
    def test_zero_e_par(self):
        mod, _ = _load_module()
        self.assertEqual(mod.paridade(0), "par")

    def test_positivo_par(self):
        mod, _ = _load_module()
        self.assertEqual(mod.paridade(4), "par")

    def test_positivo_impar(self):
        mod, _ = _load_module()
        self.assertEqual(mod.paridade(7), "ímpar")

    def test_negativo_par(self):
        mod, _ = _load_module()
        self.assertEqual(mod.paridade(-2), "par")

    def test_negativo_impar(self):
        mod, _ = _load_module()
        self.assertEqual(mod.paridade(-3), "ímpar")

    # ── CLI real: zero ───────────────────────────────────────────────────────
    def test_cli_zero(self):
        mod, _ = _load_module()
        buf = io.StringIO()
        with patch.object(builtins, "input", return_value="0"):
            with redirect_stdout(buf):
                code = mod.main()
        self.assertEqual(code, 0)
        self.assertIn("PAR", buf.getvalue())

    # ── CLI real: positivo ímpar ─────────────────────────────────────────────
    def test_cli_positivo_impar(self):
        mod, _ = _load_module()
        buf = io.StringIO()
        with patch.object(builtins, "input", return_value="9"):
            with redirect_stdout(buf):
                code = mod.main()
        self.assertEqual(code, 0)
        self.assertIn("ÍMPAR", buf.getvalue())

    # ── CLI real: negativo par ───────────────────────────────────────────────
    def test_cli_negativo_par(self):
        mod, _ = _load_module()
        buf = io.StringIO()
        with patch.object(builtins, "input", return_value="-4"):
            with redirect_stdout(buf):
                code = mod.main()
        self.assertEqual(code, 0)
        self.assertIn("PAR", buf.getvalue())

    # ── CLI real: entrada inválida ───────────────────────────────────────────
    def test_cli_invalida(self):
        mod, _ = _load_module()
        buf = io.StringIO()
        with patch.object(builtins, "input", return_value="abc"):
            with redirect_stdout(buf):
                code = mod.main()
        saida = buf.getvalue()
        self.assertEqual(code, 2)
        self.assertNotIn("Traceback", saida)
        self.assertNotIn("abc", saida)
        self.assertIn("inválida", saida)

    # ── CLI real: entrada vazia ──────────────────────────────────────────────
    def test_cli_vazia(self):
        mod, _ = _load_module()
        buf = io.StringIO()
        with patch.object(builtins, "input", return_value=""):
            with redirect_stdout(buf):
                code = mod.main()
        saida = buf.getvalue()
        self.assertEqual(code, 2)
        self.assertNotIn("Traceback", saida)
        self.assertIn("inválida", saida)

    # ── Prova de CLI real via subprocesso ────────────────────────────────────
    def test_subprocesso_cli_real(self):
        proc = subprocess.run(
            [sys.executable, TARGET],
            input="abc\n",
            capture_output=True,
            text=True,
            timeout=5,
        )
        self.assertEqual(proc.returncode, 2)
        self.assertNotIn("Traceback", proc.stdout + proc.stderr)
        self.assertNotIn("abc", proc.stdout)


if __name__ == "__main__":
    unittest.main()
