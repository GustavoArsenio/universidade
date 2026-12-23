"""Testes para data_manipulator - UNI-A07 follow-up 2.

Todos os dados são sintéticos e usam TemporaryDirectory.
"""
import json
import os
import tempfile
import unittest
from unittest.mock import patch


from sistemas_distribuidos.Sockets.server.src.data_manipulation.data_manipulator import (
    Cliente,
    Gerenciador_clientes,
    _caminho_seguro,
    _validar_nome,
)


class TestDataManipulator(unittest.TestCase):
    """Suite de testes para o manipulador de dados."""

    def setUp(self):
        """Cria diretório temporário para cada teste."""
        self.test_dir = tempfile.TemporaryDirectory()
        self.test_path = self.test_dir.name

    def tearDown(self):
        """Limpa diretório temporário."""
        self.test_dir.cleanup()

    # =========================================================================
    # Item 1: A.json/nome=B scenario + deterministic duplicates
    # =========================================================================

    def test_a_json_nome_b_scenario(self):
        """A.json/nome=B deve preservar B.json/nome=C e remover só a origem de B."""
        # Cria A.json com nome="B" (mismatched)
        a_path = os.path.join(self.test_path, "A.json")
        with open(a_path, 'w', encoding='utf-8') as f:
            json.dump({"nome": "B", "cpf": "123.456.789-00", "endereco": "Rua A"}, f)

        # B.json é outro registro, não o registro carregado como B.
        b_path = os.path.join(self.test_path, "B.json")
        with open(b_path, 'w', encoding='utf-8') as f:
            json.dump({"nome": "C", "cpf": "CPF_SINTETICO_C", "endereco": "Endereco C"}, f)

        gen = Gerenciador_clientes(path_info=self.test_path)
        gen.load_meta_dados()

        # Deve carregar B da origem A.json e C do arquivo B.json.
        self.assertIn("B", gen.clientes_dict)
        self.assertIn("C", gen.clientes_dict)
        self.assertEqual(len(gen.clientes_dict), 2)

        # Verifica que o mapeamento aponta para a origem A.json.
        expected_path = os.path.realpath(a_path)
        self.assertEqual(gen._nome_para_path["B"], expected_path)

        # Duplicata carregada não pode substituir B nem trocar seu path.
        duplicate = Cliente("B", "CPF_SINTETICO_NOVO", "Endereco Novo")
        gen.add_cliente(duplicate)
        self.assertEqual(gen._nome_para_path["B"], expected_path)
        self.assertEqual(gen.clientes_dict["B"].path, expected_path)

        # Remove "B" - deve deletar A.json, que é a origem do registro carregado.
        gen.remove_cliente("B")

        # Verifica que B foi removido da memória
        self.assertNotIn("B", gen.clientes_dict)

        # Verifica que a origem A.json foi deletada e o outro B.json preservado.
        self.assertFalse(os.path.exists(a_path))
        self.assertTrue(os.path.exists(b_path))
        with open(b_path, encoding='utf-8') as f:
            self.assertEqual(json.load(f)['nome'], 'C')

    def test_non_object_json_is_skipped_and_loading_continues(self):
        """Array/null/string/número são ignorados e o JSON válido posterior carrega."""
        for name, value in (
            ('array', []),
            ('null', None),
            ('string', 'valor sintético'),
            ('number', 42),
        ):
            with open(os.path.join(self.test_path, f'{name}.json'), 'w', encoding='utf-8') as f:
                json.dump(value, f)

        valid_path = os.path.join(self.test_path, 'valid_record.json')
        with open(valid_path, 'w', encoding='utf-8') as f:
            json.dump({'nome': 'ValidRecord', 'cpf': 'CPF_SINTETICO', 'endereco': 'Endereco Sintetico'}, f)

        gen = Gerenciador_clientes(self.test_path)
        gen.load_meta_dados()

        self.assertEqual(list(gen.clientes_dict), ['ValidRecord'])

    def test_add_rejects_non_string_customer_fields(self):
        gen = Gerenciador_clientes(self.test_path)

        gen.add_cliente(Cliente('TipoInvalido', [], 'Endereco Sintetico'))

        self.assertNotIn('TipoInvalido', gen.clientes_dict)
        self.assertEqual(os.listdir(self.test_path), [])

    def test_deterministic_duplicate_names(self):
        """Múltiplos arquivos com mesmo nome: último em sorted() order wins (determinístico)."""
        # Cria dois arquivos com mesmo nome="Duplicate"
        a_path = os.path.join(self.test_path, "A.json")
        with open(a_path, 'w', encoding='utf-8') as f:
            json.dump({"nome": "Duplicate", "cpf": "111.111.111-11", "endereco": "Rua A"}, f)

        b_path = os.path.join(self.test_path, "B.json")
        with open(b_path, 'w', encoding='utf-8') as f:
            json.dump({"nome": "Duplicate", "cpf": "222.222.222-22", "endereco": "Rua B"}, f)

        gen = Gerenciador_clientes(path_info=self.test_path)
        gen.load_meta_dados()

        # Deve ter uma entrada (último wins)
        self.assertEqual(len(gen.clientes_dict), 1)
        self.assertIn("Duplicate", gen.clientes_dict)

        # Verifica que é a versão de B.json (último em sorted order)
        record = gen.clientes_dict["Duplicate"]
        self.assertEqual(record.cpf, "222.222.222-22")
        self.assertEqual(record.endereco, "Rua B")

    def test_add_then_remove_same_manager(self):
        """Uma inclusão recém-persistida pode ser removida pelo mesmo manager."""
        gen = Gerenciador_clientes(path_info=self.test_path)
        cliente = Cliente("CriadoNestaInstancia", "CPF_SINTETICO", "Endereco Sintetico")

        gen.add_cliente(cliente)
        cliente_path = os.path.join(self.test_path, "CriadoNestaInstancia.json")
        self.assertTrue(os.path.isfile(cliente_path))
        self.assertEqual(gen._nome_para_path[cliente.nome], os.path.realpath(cliente_path))

        gen.remove_cliente(cliente.nome)

        self.assertFalse(os.path.lexists(cliente_path))
        self.assertNotIn(cliente.nome, gen.clientes_dict)
        self.assertNotIn(cliente.nome, gen._nome_para_path)

    # =========================================================================
    # Item 2: Type validation for cpf/endereco
    # =========================================================================

    def test_type_validation_cpf_endereco(self):
        """JSON com cpf=[] ou null ou número, endereco=[] ou null: apenas registros válidos carregam."""
        # Registro válido
        valid_path = os.path.join(self.test_path, "valid.json")
        with open(valid_path, 'w', encoding='utf-8') as f:
            json.dump({"nome": "Valido", "cpf": "111.222.333-44", "endereco": "Rua Valid"}, f)

        # cpf inválido (lista)
        invalid_cpf_list_path = os.path.join(self.test_path, "invalid_cpf_list.json")
        with open(invalid_cpf_list_path, 'w', encoding='utf-8') as f:
            json.dump({"nome": "InvalidoCPFList", "cpf": [], "endereco": "Rua Invalid"}, f)

        # cpf inválido (null)
        invalid_cpf_null_path = os.path.join(self.test_path, "invalid_cpf_null.json")
        with open(invalid_cpf_null_path, 'w', encoding='utf-8') as f:
            json.dump({"nome": "InvalidoCPFNull", "cpf": None, "endereco": "Rua Invalid"}, f)

        # cpf inválido (número)
        invalid_cpf_num_path = os.path.join(self.test_path, "invalid_cpf_num.json")
        with open(invalid_cpf_num_path, 'w', encoding='utf-8') as f:
            json.dump({"nome": "InvalidoCPFNum", "cpf": 12345678900, "endereco": "Rua Invalid"}, f)

        # endereco inválido (lista)
        invalid_end_list_path = os.path.join(self.test_path, "invalid_end_list.json")
        with open(invalid_end_list_path, 'w', encoding='utf-8') as f:
            json.dump({"nome": "InvalidoEndList", "cpf": "555.666.777-88", "endereco": []}, f)

        # endereco inválido (null)
        invalid_end_null_path = os.path.join(self.test_path, "invalid_end_null.json")
        with open(invalid_end_null_path, 'w', encoding='utf-8') as f:
            json.dump({"nome": "InvalidoEndNull", "cpf": "999.000.111-22", "endereco": None}, f)

        # Registro válido sem cpf/endereco (deve aceitar com defaults)
        minimal_path = os.path.join(self.test_path, "minimal.json")
        with open(minimal_path, 'w', encoding='utf-8') as f:
            json.dump({"nome": "Minimal"}, f)

        gen = Gerenciador_clientes(path_info=self.test_path)

        # Captura logs para verificar que warnings são gerados sem expor conteúdo
        with self.assertLogs(
            'sistemas_distribuidos.Sockets.server.src.data_manipulation.data_manipulator',
            level='WARNING'
        ) as log_context:
            gen.load_meta_dados()

        # Apenas registros válidos devem carregar
        self.assertIn("Valido", gen.clientes_dict)
        self.assertIn("Minimal", gen.clientes_dict)

        # Registros inválidos não devem estar no dict
        self.assertNotIn("InvalidoCPFList", gen.clientes_dict)
        self.assertNotIn("InvalidoCPFNull", gen.clientes_dict)
        self.assertNotIn("InvalidoCPFNum", gen.clientes_dict)
        self.assertNotIn("InvalidoEndList", gen.clientes_dict)
        self.assertNotIn("InvalidoEndNull", gen.clientes_dict)

        # Verifica que warnings foram logados (sem expor conteúdo)
        log_output = '\n'.join(log_context.output)
        self.assertIn('Campo cpf com tipo inválido', log_output)
        self.assertIn('Campo endereco com tipo inválido', log_output)

    # =========================================================================
    # Item 3: Symlink tests for load, add, remove (existing + dangling)
    # =========================================================================

    def test_symlink_ignorados_load_non_vacuous(self):
        """Symlinks (externo existente e dangling) são ignorados na carga - prova não-vacuosa."""
        # Cria arquivo JSON real
        real_path = os.path.join(self.test_path, "real.json")
        with open(real_path, 'w', encoding='utf-8') as f:
            json.dump({"nome": "Real", "cpf": "111.111.111-11", "endereco": "Rua Real"}, f)

        # Cria target externo para symlink
        external_target = tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False)
        external_target.write('{"nome": "External", "cpf": "222.222.222-22", "endereco": "Rua Ext"}')
        external_target.close()

        # Cria symlink para arquivo externo
        symlink_path = os.path.join(self.test_path, "symlink.json")
        os.symlink(external_target.name, symlink_path)

        # Cria symlink dangling (aponta para local inexistente)
        dangling_link = os.path.join(self.test_path, "dangling.json")
        os.symlink("/nonexistent/path/file.json", dangling_link)

        gen = Gerenciador_clientes(path_info=self.test_path)

        # Captura logs debug para verificar que symlinks são ignorados
        with self.assertLogs(
            'sistemas_distribuidos.Sockets.server.src.data_manipulation.data_manipulator',
            level='DEBUG'
        ) as log_context:
            gen.load_meta_dados()

        # Apenas arquivo real deve carregar
        self.assertIn("Real", gen.clientes_dict)
        self.assertNotIn("External", gen.clientes_dict)
        self.assertEqual(len(gen.clientes_dict), 1)

        # Verifica que symlink foi ignorado (log debug presente = prova não-vacuosa)
        log_output = '\n'.join(log_context.output)
        self.assertIn('Symlink ignorado na carga', log_output)

        # Limpa target externo
        os.unlink(external_target.name)

    def test_symlink_reject_add_existing(self):
        """Add com symlink existente como destino: rejeitado sem exception."""
        gen = Gerenciador_clientes(path_info=self.test_path)

        # Cria target externo
        external_target = tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False)
        external_target.write('{"nome": "External", "cpf": "222.222.222-22", "endereco": "Rua Ext"}')
        external_target.close()

        # Cria symlink que seria o destino do add
        cliente = Cliente(nome="TestSymlink", cpf="333.333.333-33", endereco="Rua Test")
        symlink_dest = os.path.join(self.test_path, "TestSymlink.json")
        os.symlink(external_target.name, symlink_dest)

        # Tenta adicionar - deve rejeitar porque arquivo (symlink) já existe
        gen.add_cliente(cliente)

        # Verifica que não adicionou à memória
        self.assertNotIn("TestSymlink", gen.clientes_dict)

        # Limpa
        os.unlink(symlink_dest)
        os.unlink(external_target.name)

    def test_symlink_reject_add_dangling(self):
        """Add com symlink dangling como destino: rejeitado sem exception."""
        gen = Gerenciador_clientes(path_info=self.test_path)

        # Cria symlink dangling que seria o destino
        cliente = Cliente(nome="DanglingTarget", cpf="444.444.444-44", endereco="Rua Dangling")
        dangling_dest = os.path.join(self.test_path, "DanglingTarget.json")
        os.symlink("/nonexistent/path/target.json", dangling_dest)

        # Tenta adicionar - deve rejeitar (symlink existe mas aponta para lugar inválido)
        gen.add_cliente(cliente)

        # Verifica que não adicionou à memória
        self.assertNotIn("DanglingTarget", gen.clientes_dict)

        # Limpa
        os.unlink(dangling_dest)

    def test_add_does_not_replace_internal_dangling_symlink(self):
        """Uma entrada symlink local dangling também é existente e não deve ser substituída."""
        gen = Gerenciador_clientes(path_info=self.test_path)
        symlink_path = os.path.join(self.test_path, 'InternalDangling.json')
        target_path = os.path.join(self.test_path, 'missing_target.json')
        os.symlink(target_path, symlink_path)

        gen.add_cliente(Cliente('InternalDangling', 'CPF_SINTETICO', 'Endereco Sintetico'))

        self.assertTrue(os.path.islink(symlink_path))
        self.assertFalse(os.path.exists(target_path))
        self.assertNotIn('InternalDangling', gen.clientes_dict)

    def test_replace_failure_cleans_temp_and_memory(self):
        gen = Gerenciador_clientes(self.test_path)
        cliente = Cliente('FalhaReplace', 'CPF_SINTETICO', 'Endereco Sintetico')

        with patch(
            'sistemas_distribuidos.Sockets.server.src.data_manipulation.data_manipulator.os.replace',
            side_effect=OSError('falha sintética'),
        ):
            gen.add_cliente(cliente)

        self.assertNotIn(cliente.nome, gen.clientes_dict)
        self.assertNotIn(cliente.nome, gen._nome_para_path)
        self.assertFalse(os.path.lexists(os.path.join(self.test_path, f'{cliente.nome}.json')))
        self.assertFalse(any(name.startswith('.add_') for name in os.listdir(self.test_path)))

    def test_serialization_failure_cleans_temp_and_memory(self):
        gen = Gerenciador_clientes(self.test_path)
        cliente = Cliente('FalhaUnicode', '\ud800', 'Endereco Sintetico')

        gen.add_cliente(cliente)

        self.assertNotIn(cliente.nome, gen.clientes_dict)
        self.assertNotIn(cliente.nome, gen._nome_para_path)
        self.assertFalse(any(name.startswith('.add_') for name in os.listdir(self.test_path)))

    def test_symlink_reject_remove_existing(self):
        """Remove com symlink existente no lugar do arquivo: rejeitado sem exception."""
        gen = Gerenciador_clientes(path_info=self.test_path)

        # Adiciona cliente real primeiro
        cliente = Cliente(nome="RealClient", cpf="555.555.555-55", endereco="Rua Real")
        gen.add_cliente(cliente)

        real_file = os.path.join(self.test_path, "RealClient.json")
        self.assertTrue(os.path.exists(real_file))

        # Substitui por symlink (simula ataque)
        os.unlink(real_file)
        external_target = tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False)
        external_target.write('{"nome": "Fake", "cpf": "000.000.000-00", "endereco": "Fake"}')
        external_target.close()
        os.symlink(external_target.name, real_file)

        # Atualiza mapeamento interno para apontar para o symlink
        gen._nome_para_path["RealClient"] = real_file

        # Tenta remover - deve rejeitar (symlink detectado)
        gen.remove_cliente("RealClient")

        # Verifica que ainda está na memória (remove foi bloqueado)
        self.assertIn("RealClient", gen.clientes_dict)

        # Limpa
        os.unlink(real_file)
        os.unlink(external_target.name)

    def test_symlink_reject_remove_dangling(self):
        """Remove com symlink dangling no lugar do arquivo: rejeitado sem exception."""
        gen = Gerenciador_clientes(path_info=self.test_path)

        # Adiciona cliente real primeiro
        cliente = Cliente(nome="DanglingClient", cpf="666.666.666-66", endereco="Rua Dangling")
        gen.add_cliente(cliente)

        real_file = os.path.join(self.test_path, "DanglingClient.json")
        self.assertTrue(os.path.exists(real_file))

        # Substitui por symlink dangling
        os.unlink(real_file)
        os.symlink("/nonexistent/path/target.json", real_file)

        # Atualiza mapeamento interno
        gen._nome_para_path["DanglingClient"] = real_file

        # Tenta remover - deve rejeitar (symlink detectado antes de verificar existência)
        gen.remove_cliente("DanglingClient")

        # Verifica que ainda está na memória (remove foi bloqueado)
        self.assertIn("DanglingClient", gen.clientes_dict)

        # Limpa
        os.unlink(real_file)

    # =========================================================================
    # Item 4: update_cliente stub
    # =========================================================================

    def test_update_cliente_stub(self):
        """update_cliente é um stub que não faz nada (pass/return None)."""
        gen = Gerenciador_clientes(path_info=self.test_path)

        # Não deve lançar NotImplementedError
        try:
            result = gen.update_cliente()
            self.assertIsNone(result)
        except NotImplementedError:
            self.fail("update_cliente deve ser um stub, não lançar NotImplementedError")

    # =========================================================================
    # Item 5: str(Cliente(...)) não contém dados sensíveis
    # =========================================================================

    def test_str_cliente_no_sensitive_data(self):
        """str(Cliente(...)) não contém nome/CPF/endereço/path de valores sintéticos."""
        cliente = Cliente(
            nome="NomeSensivel",
            cpf="123.456.789-00",
            endereco="Rua Sensivel, 123",
            path="/some/sensitive/path.json"
        )

        str_output = str(cliente)

        # Verifica que nenhum dado sensível é exposto
        self.assertNotIn("NomeSensivel", str_output)
        self.assertNotIn("123.456.789-00", str_output)
        self.assertNotIn("Rua Sensivel", str_output)
        self.assertNotIn("/some/sensitive/path.json", str_output)

        # Deve ser uma mensagem genérica
        self.assertEqual(str_output, "Cliente(<dados omitidos>)")

    # =========================================================================
    # Additional validation tests
    # =========================================================================

    def test_path_traversal_rejected(self):
        """Tentativas de path traversal são rejeitadas."""
        invalid_names = ["../etc/passwd", "..\\windows\\system32", "./relative", "../parent"]

        for invalid_name in invalid_names:
            with self.assertRaises(ValueError):
                _caminho_seguro(self.test_path, invalid_name)

    def test_valid_unicode_names(self):
        """Nomes Unicode válidos são aceitos."""
        valid_names = ["José", "María", "François", "Müller", "李小明"]

        for name in valid_names:
            self.assertTrue(_validar_nome(name))


if __name__ == '__main__':
    unittest.main(verbosity=2)

