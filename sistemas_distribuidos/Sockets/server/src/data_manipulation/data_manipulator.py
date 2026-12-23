"""Persistência de clientes com validação de caminho e escrita atômica.

Limitações conhecidas: não protege contra TOCTOU ou writer local concorrente
além das APIs Python usadas (os.replace, os.remove).
"""
import os
import json
import logging
import tempfile
import unicodedata

logger = logging.getLogger(__name__)


def _validar_nome(nome: str) -> bool:
    """Valida nome para impedir path traversal.

    Rejeita vazio, . / .., separadores / e \\, caracteres de controle
    e componentes de caminho. Aceita Unicode comum.
    """
    if not isinstance(nome, str) or not nome:
        return False
    if nome in ('.', '..'):
        return False
    if '/' in nome or '\\' in nome:
        return False
    for ch in nome:
        cat = unicodedata.category(ch)
        if cat.startswith('C'):  # control, format, surrogate, private use, unassigned
            return False
    return True


def _caminho_seguro(root: str, nome: str) -> str:
    """Retorna caminho canônico dentro de root ou levanta ValueError."""
    if not _validar_nome(nome):
        raise ValueError('Nome inválido para persistência')
    destino = os.path.join(root, f'{nome}.json')
    # Resolve e garante que está sob root
    destino_real = os.path.realpath(destino)
    root_real = os.path.realpath(root)
    try:
        common = os.path.commonpath([destino_real, root_real])
    except ValueError:
        raise ValueError('Destino fora da raiz configurada')
    if common != root_real:
        raise ValueError('Destino fora da raiz configurada')
    return destino


class Gerenciador_clientes:
    def __init__(self, path_info: str):
        self.path_info = path_info
        self.clientes_dict: dict[str, 'Cliente'] = {}
        self._nome_para_path: dict[str, str] = {}

    def load_meta_dados(self):
        """Carrega JSONs regulares não ocultos da raiz, somente leitura.

        Symlinks de arquivo são ignorados. Entradas malformadas geram log
        sem expor conteúdo ou campos do cliente.

        Nomes mismatched (A.json com nome="B") são preservados: o mapeamento
        interno _nome_para_path registra o path canônico do arquivo real carregado.
        Determinístico: último arquivo em sorted() order wins para duplicatas.
        """
        if not os.path.isdir(self.path_info):
            logger.warning('Diretório raiz não encontrado')
            return

        for entry in sorted(os.listdir(self.path_info)):
            # Ignora ocultos e não-JSON
            if entry.startswith('.'):
                continue
            if not entry.endswith('.json'):
                continue

            full = os.path.join(self.path_info, entry)

            # Não segue symlink de arquivo
            if os.path.islink(full):
                logger.debug('Symlink ignorado na carga')
                continue
            if not os.path.isfile(full):
                continue

            try:
                with open(full, 'r', encoding='utf-8') as f:
                    dados = json.load(f)
            except (json.JSONDecodeError, UnicodeDecodeError, OSError):
                logger.warning('Arquivo JSON malformado ignorado (sem conteúdo)')
                continue

            # Finding 2: validar que o top-level é um dict antes de .get
            if not isinstance(dados, dict):
                logger.warning('Registro JSON não-dict ignorado; continuando carga')
                continue

            nome = dados.get('nome')
            if not _validar_nome(nome):
                logger.warning('Nome inválido ou ausente no registro; ignorado')
                continue

            # Finding 2: validar tipos de cpf e endereco se presentes (não obrigatórios)
            # Rejeita registro com tipo não-string para campos presentes
            cpf = dados.get('cpf', '')
            if 'cpf' in dados and not isinstance(cpf, str):
                logger.warning('Campo cpf com tipo inválido; registro ignorado')
                continue
            endereco = dados.get('endereco', '')
            if 'endereco' in dados and not isinstance(endereco, str):
                logger.warning('Campo endereco com tipo inválido; registro ignorado')
                continue

            # Preserva nomes mismatched: A.json com nome="B" é aceito.
            # Mapeia nome interno para path canônico do arquivo real carregado.
        # Determinístico: último arquivo em sorted() order wins para duplicatas.

            # Ignora qualquer 'path' serializado; deriva canônico do arquivo encontrado
            caminho_canonico = os.path.realpath(full)
            self._nome_para_path[nome] = caminho_canonico
            self.clientes_dict[nome] = Cliente(
                nome=nome,
                cpf=cpf,
                endereco=endereco,
                path=caminho_canonico,
            )

    def add_cliente(self, cliente: 'Cliente'):
        """Adiciona cliente com escrita atômica e validação de nome.

        Não sobrescreve registro existente. Escreve temporário privado no
        diretório destino, substitui atômicamente e só atualiza memória
        após sucesso. Falha limpa temporário e não altera estado em memória.
        """
        if not _validar_nome(cliente.nome):
            logger.warning('Nome inválido; add rejeitado')
            return
        if not isinstance(cliente.cpf, str) or not isinstance(cliente.endereco, str):
            logger.warning('Campos do cliente inválidos; add rejeitado')
            return
        if cliente.nome in self.clientes_dict:
            logger.debug('Cliente já existe em memória; add ignorado')
            return

        try:
            destino = _caminho_seguro(self.path_info, cliente.nome)
        except ValueError:
            logger.warning('Containment falhou em add; rejeitado sem exceção')
            return

        # Não sobrescreve
        if os.path.lexists(destino):
            logger.debug('Arquivo já existe no disco')
            return

        dados = cliente.json_format()
        dados['path'] = str(destino)  # caminho canônico, não o que veio do objeto

        tmp_path = None
        sucesso = False
        try:
            fd, tmp_path = tempfile.mkstemp(
                dir=self.path_info, suffix='.tmp', prefix='.add_'
            )
            with os.fdopen(fd, 'w', encoding='utf-8') as f:
                json.dump(dados, f, ensure_ascii=False, indent=4)

            os.replace(tmp_path, destino)
            sucesso = True

        except (OSError, UnicodeEncodeError, ValueError):
            logger.warning('Falha de escrita ou serialização; temporário limpo')
            return

        finally:
            # Finding 4: sempre remover temporário em caso de falha
            if not sucesso and tmp_path is not None:
                try:
                    os.unlink(tmp_path)
                except OSError:
                    pass

        # Só atualiza memória após sucesso confirmado
        cliente.path = str(destino)
        self.clientes_dict[cliente.nome] = cliente
        self._nome_para_path[cliente.nome] = os.path.realpath(destino)

    def update_cliente(self):
        """Stub público restaurado do baseline. Sem nova semântica."""
        pass

    def remove_cliente(self, nome_cliente: str):
        """Remove cliente derivando e validando caminho sob a raiz.

        Usa mapeamento interno _nome_para_path validado em carga, nunca path
        do objeto ou serializado. Confirma que é arquivo regular não-symlink
        antes de excluir.
        """
        if not _validar_nome(nome_cliente):
            logger.warning('Nome inválido; remove rejeitado')
            return

        cliente = self.clientes_dict.get(nome_cliente)
        if cliente is None:
            logger.debug('Usuário não existe no dicionário')
            return

        # Usa mapeamento interno validado, nunca path do objeto ou serializado
        destino = self._nome_para_path.get(nome_cliente)
        if destino is None:
            logger.warning('Path canônico não encontrado para remoção; rejeitado')
            return

        # Confirma arquivo regular não-symlink antes de excluir
        if os.path.islink(destino):
            logger.warning('Symlink detectado; remoção bloqueada')
            return
        if not os.path.isfile(destino):
            logger.debug('Arquivo destino não existe no disco')
            del self.clientes_dict[nome_cliente]
            self._nome_para_path.pop(nome_cliente, None)
            return

        try:
            os.remove(destino)
        except OSError:
            logger.warning('Falha ao remover arquivo')
            return

        del self.clientes_dict[nome_cliente]
        self._nome_para_path.pop(nome_cliente, None)


class Cliente:
    def __init__(self, nome: str, cpf: str, endereco: str, path=None):
        self.nome = nome
        self.cpf = cpf
        self.endereco = endereco
        self.path = path

    def json_format(self) -> dict:
        return {
            'nome': f'{self.nome}',
            'cpf': f'{self.cpf}',
            'endereco': f'{self.endereco}',
            'path': f'{self.path}',
        }

    def __str__(self):
        return 'Cliente(<dados omitidos>)'


if __name__ == '__main__':
    import tempfile as _tmpmod

    logging.basicConfig(
        level=logging.DEBUG,
        format='%(asctime)s - %(levelname)s [%(module)s:%(lineno)s] : %(message)s',
    )

    # Finding 1: demo isolada com diretório temporário e dados sintéticos.
    # Nunca abre caminho real nem loga conteúdo/campos de clientes.
    with _tmpmod.TemporaryDirectory() as _demo_dir:
        gen = Gerenciador_clientes(path_info=_demo_dir)
        gen.load_meta_dados()

        TEST_CLIENT = Cliente(
            nome='Demo Sintetico', cpf='CPF_SINTETICO', endereco='Endereco Demo'
        )
        gen.add_cliente(TEST_CLIENT)
        logger.info('add concluído; %d registro(s) em memória', len(gen.clientes_dict))

        gen.remove_cliente('Demo Sintetico')
        logger.info('remove concluído; %d registro(s) em memória', len(gen.clientes_dict))
