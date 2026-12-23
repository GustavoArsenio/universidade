"""Cliente UI para protocolo de socket local.

Limitações: não autentica servidor e só funciona em localhost.
"""

import sys
from pathlib import Path

# Resolve raiz do projeto a partir deste arquivo, sem depender de PYTHONPATH.
# Estrutura: client/src/main.py -> sobe 4 níveis até a raiz (universidade/)
_PROJECT_ROOT = str(Path(__file__).resolve().parents[4])
if _PROJECT_ROOT not in sys.path:
    sys.path.insert(0, _PROJECT_ROOT)

from sistemas_distribuidos.Sockets.client.src.user_interface import Interface  # noqa: E402


def run_client():
    """Conecta ao servidor e executa UI interativa."""
    from sistemas_distribuidos.Sockets.protocol import DEFAULT_HOST, DEFAULT_PORT
    import socket

    print(f"Conectando a {DEFAULT_HOST}:{DEFAULT_PORT}...")
    try:
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.connect((DEFAULT_HOST, DEFAULT_PORT))
    except OSError as exc:
        print(f"Erro ao conectar: {exc}")
        sys.exit(1)

    ui = Interface(sock)
    try:
        ui.run_ui()
    finally:
        sock.close()


if __name__ == "__main__":
    run_client()
