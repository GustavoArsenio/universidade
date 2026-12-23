"""Interface de usuário para cliente socket."""

import sys
from pathlib import Path

# Resolve raiz do projeto a partir deste arquivo, sem depender de PYTHONPATH.
_PROJECT_ROOT = str(Path(__file__).resolve().parents[4])
if _PROJECT_ROOT not in sys.path:
    sys.path.insert(0, _PROJECT_ROOT)

from sistemas_distribuidos.Sockets.protocol import receive_message, send_message  # noqa: E402


class Interface:
    """UI interativa com operações 1-4 (add/remove/consult/exit)."""

    def __init__(self, sock):
        self.sock = sock
        self.operations = {
            "1": self._add_op,
            "2": self._remove_op,
            "3": self._consult_op,
        }

    def _render_menu(self) -> str:
        return """
           # ======================== #
           # 1) Adcionar funcionario  #
           # 2) Remover Funcionario   #
           # 3) Consultar Funcionario #
           # 4) Exit                  #
           # ======================== #
"""

    def _add_op(self):
        nome = input("Digite o Nome: ")
        cpf = input("Digite o CPF: ")
        endereco = input("Digite o Endereço: ")
        request = {"method": "add", "data": {"nome": nome, "cpf": cpf, "endereco": endereco}}
        self._send_and_display(request)

    def _remove_op(self):
        nome = input("Digite o Nome: ")
        request = {"method": "remove", "data": nome}
        self._send_and_display(request)

    def _consult_op(self):
        nome = input("Digite o Nome: ")
        request = {"method": "read", "data": nome}
        self._send_and_display(request)

    def _validate_response(self, response):
        """Valida envelope de resposta. Retorna (ok, message, data) ou lança ValueError."""
        if not isinstance(response, dict):
            raise ValueError("Resposta inválida do servidor")
        ok = response.get("ok")
        if not isinstance(ok, bool):
            raise ValueError("Resposta sem campo 'ok' booleano válido")
        message = response.get("message", "")
        if not isinstance(message, str):
            message = ""
        data = response.get("data")
        return ok, message, data

    def _send_and_display(self, request: dict):
        """Envia request e exibe resposta ao usuário sem log de payload."""
        try:
            send_message(self.sock, request)
            response = receive_message(self.sock)
            if response is None:
                print("Servidor encerrou conexão.")
                return

            ok, message, data = self._validate_response(response)

            if ok:
                print(f"Sucesso: {message}")
                # Valida que data é um dict antes de acessar .items()
                if data is not None and isinstance(data, dict):
                    for key, value in data.items():
                        print(f"  {key}: {value}")
                elif data is not None:
                    # data tem tipo incorreto — exibe erro genérico sem traceback
                    print("Erro: resposta com formato inesperado do servidor.")
            else:
                print(f"Erro: {message}")

        except ValueError as exc:
            print(f"Erro de protocolo: {exc}")
        except OSError as exc:
            print(f"Erro de conexão: {exc}")

    def run_ui(self):
        """Loop principal da UI até usuário escolher exit."""
        while True:
            choice = input(self._render_menu()).strip()
            if choice == "4":
                break

            handler = self.operations.get(choice)
            if handler is None:
                print("Opção inválida. Tente novamente.")
                continue

            handler()
