"""Servidor socket sequencial para operações CRUD de clientes.

Limitações: bind loopback não autentica processos locais e este protocolo
não é serviço para exposição remota.
"""

import logging
import sys
from pathlib import Path

import socket

# Resolve raiz do projeto a partir deste arquivo, sem depender de PYTHONPATH.
# Estrutura: server/src/main.py -> sobe 4 níveis até a raiz (universidade/)
_PROJECT_ROOT = str(Path(__file__).resolve().parents[4])
if _PROJECT_ROOT not in sys.path:
    sys.path.insert(0, _PROJECT_ROOT)

from sistemas_distribuidos.Sockets.protocol import (  # noqa: E402
    DEFAULT_HOST,
    DEFAULT_PORT,
    make_response,
    receive_message,
    send_message,
    validate_request,
)
from sistemas_distribuidos.Sockets.server.src.data_manipulation.data_manipulator import (  # noqa: E402
    Cliente,
    Gerenciador_clientes,
)

# Imports acima precisam vir depois de adicionar a raiz para suportar execução direta.

logger = logging.getLogger(__name__)


def serve_connection(conn: socket.socket, manager: "Gerenciador_clientes") -> None:
    """Processa uma conexão até EOF ou erro de protocolo.

    Handler limpo: fecha em finally e não propaga exceções ao chamador.
    """
    try:
        while True:
            request = receive_message(conn)
            if request is None:
                break  # EOF limpo

            valid, error_msg = validate_request(request)
            if not valid:
                response = make_response(ok=False, message="Requisição inválida")
                send_message(conn, response)
                continue

            method = request["method"]
            data = request["data"]

            try:
                if method == "add":
                    cliente = Cliente(**data)
                    manager.add_cliente(cliente)
                    response = make_response(ok=True, message="Cliente adicionado")

                elif method == "remove":
                    manager.remove_cliente(data)
                    response = make_response(ok=True, message="Cliente removido")

                elif method == "read":
                    cliente = manager.clientes_dict.get(data)
                    if cliente:
                        # Retorna apenas nome, cpf, endereco; exclui path
                        client_data = {
                            "nome": cliente.nome,
                            "cpf": cliente.cpf,
                            "endereco": cliente.endereco,
                        }
                        response = make_response(
                            ok=True, message="Cliente encontrado", data=client_data
                        )
                    else:
                        response = make_response(ok=False, message="Cliente não encontrado")

                send_message(conn, response)

            except Exception:
                # Handler genérico sem expor stack trace ou dados
                response = make_response(ok=False, message="Erro interno ao processar")
                send_message(conn, response)

    except ValueError:
        logger.warning("Erro de protocolo na conexão; encerrando")
    except OSError:
        logger.debug("Conexão encerrada pelo cliente")
    finally:
        conn.close()


def run_server(
    port: int = DEFAULT_PORT,
    data_path: str | None = None,
) -> None:
    """Inicializa servidor e aceita uma conexão sequencial."""
    if data_path is None:
        local_path = Path(__file__).parent.parent
        data_path = str(local_path / "data")

    logger.info("Inicializando servidor em %s:%d", DEFAULT_HOST, port)

    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.bind((DEFAULT_HOST, port))
        s.listen(1)
        logger.info("Aguardando conexão...")

        conn, addr = s.accept()
        logger.info("Conexão aceita de %s", addr)

        try:
            # Carrega dados apenas aqui, dentro do entry point real.
            manager = Gerenciador_clientes(path_info=data_path)
            manager.load_meta_dados()
            serve_connection(conn, manager)
        finally:
            conn.close()


if __name__ == "__main__":
    logging.basicConfig(
        level=logging.DEBUG,
        format="%(asctime)s - %(levelname)s [%(module)s:%(lineno)s] : %(message)s",
    )
    run_server()
