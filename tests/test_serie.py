import unittest
from orientacao_obj.serie import Serie


class TestSerie(unittest.TestCase):

    def setUp(self):
        self.serie = Serie('Teste', 'Drama', '01/01/2020', 'Sinopse de teste.')

    def test_media_sem_avaliacoes_retorna_zero(self):
        self.assertEqual(self.serie.get_avaliacao(), 0)

    def test_primeira_avaliacao_8_retorna_8(self):
        self.serie.add_avaliacao(8)
        self.assertEqual(self.serie.get_avaliacao(), 8)

    def test_avaliacoes_8_e_6_retornam_media_7(self):
        self.serie.add_avaliacao(8)
        self.serie.add_avaliacao(6)
        self.assertEqual(self.serie.get_avaliacao(), 7)


if __name__ == '__main__':
    unittest.main()
