import subprocess
import sys
import unittest
from io import StringIO
from pathlib import Path
from unittest.mock import patch

from orientacao_obj.revisao_prova.animal import Animal
from orientacao_obj.revisao_prova.tipos_de_animais import Ave, Mamifero
from orientacao_obj.revisao_prova.animais import BemTeVi, Papagaio, Vaca, Cachorro


class TestAnimalAbstrato(unittest.TestCase):

    def test_animal_nao_instanciavel(self):
        with self.assertRaises(TypeError):
            Animal('qualquer')

    def test_mamifero_nao_instanciavel_sem_falar(self):
        # Mamifero não implementa falar, deve falhar ao instanciar
        with self.assertRaises(TypeError):
            Mamifero('mam', 10)


class TestAve(unittest.TestCase):

    def test_ave_falar_com_texto(self):
        ave = Ave('Canário')
        buf = StringIO()
        with patch('sys.stdout', buf):
            ave.falar('Piu piu')
        self.assertIn('Canário diz: Piu piu', buf.getvalue())

    def test_ave_falar_sem_texto(self):
        ave = Ave('Pomba')
        buf = StringIO()
        with patch('sys.stdout', buf):
            ave.falar()
        self.assertIn('Pomba diz:', buf.getvalue())


class TestBemTeVi(unittest.TestCase):

    def test_bemtevi_falar(self):
        btv = BemTeVi('Bem-te-vi')
        buf = StringIO()
        with patch('sys.stdout', buf):
            btv.falar()
        self.assertIn('Olá eu sou um bem-te-vi', buf.getvalue())


class TestPapagaio(unittest.TestCase):

    def test_papagaio_herdado_falar(self):
        pap = Papagaio('Zé')
        buf = StringIO()
        with patch('sys.stdout', buf):
            pap.falar('Oi')
        self.assertIn('Zé diz: Oi', buf.getvalue())

    def test_papagaio_vocabulario(self):
        pap = Papagaio('Loro')
        self.assertIsNone(pap.vocabulario)
        pap.setVocabulario('português')
        self.assertEqual(pap.vocabulario, 'português')


class TestMamiferoVelocidade(unittest.TestCase):

    def test_velocidade_armazenada(self):
        # Vaca é concreta e herda de Mamifero; verifica que velocidade é armazenada
        v = Vaca('Mimosa', 42, True)
        self.assertEqual(v.velocidade, 42)


class TestVaca(unittest.TestCase):

    def test_vaca_falar(self):
        v = Vaca('Mimosa', 10, True)
        buf = StringIO()
        with patch('sys.stdout', buf):
            v.falar()
        self.assertIn('Muuu', buf.getvalue())

    def test_ordenhar_permite_true(self):
        v = Vaca('Mimosa', 10, True)
        buf = StringIO()
        with patch('sys.stdout', buf):
            v.ordenhar()
        saida = buf.getvalue()
        self.assertIn('Pode ordenhar', saida)
        self.assertNotIn('Não pode', saida)

    def test_ordenhar_permite_false(self):
        v = Vaca('Mimosa', 10, False)
        buf = StringIO()
        with patch('sys.stdout', buf):
            v.ordenhar()
        saida = buf.getvalue()
        self.assertIn('Não pode ordenhar', saida)

    def test_vaca_velocidade(self):
        v = Vaca('Mimosa', 15, True)
        self.assertEqual(v.velocidade, 15)


class TestCachorro(unittest.TestCase):

    def test_cachorro_falar(self):
        c = Cachorro('Rex', 30, 'Au Au')
        buf = StringIO()
        with patch('sys.stdout', buf):
            c.falar()
        self.assertIn('Diz olá', buf.getvalue())

    def test_cachorro_late_alto(self):
        c = Cachorro('Rex', 30, 'Au Au')
        buf = StringIO()
        with patch('sys.stdout', buf):
            c.setLateAlto()
        self.assertIn('Late Alto', buf.getvalue())

    def test_cachorro_late_baixo(self):
        c = Cachorro('Rex', 30, 'Au Au')
        buf = StringIO()
        with patch('sys.stdout', buf):
            c.setLateBaixo()
        self.assertIn('Late Baixo', buf.getvalue())


class TestImportacaoPacote(unittest.TestCase):

    def test_import_via_pacote(self):
        # Se chegou até aqui, os imports absolutos funcionaram
        self.assertTrue(issubclass(BemTeVi, Ave))
        self.assertTrue(issubclass(Vaca, Mamifero))
        self.assertTrue(issubclass(Cachorro, Mamifero))


class TestDemoSubprocesso(unittest.TestCase):

    def test_demo_mamifero_abstrato_exit_zero(self):
        project_root = Path(__file__).resolve().parents[1]
        result = subprocess.run(
            [sys.executable, '-m', 'orientacao_obj.revisao_prova.tipos_de_animais'],
            capture_output=True,
            text=True,
            cwd=project_root,
            timeout=10
        )
        self.assertEqual(result.returncode, 0, msg=result.stderr)


if __name__ == '__main__':
    unittest.main()
