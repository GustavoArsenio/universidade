"""Testes para o módulo p1.ticket."""

import io
import unittest
from contextlib import redirect_stdout

from p1.ticket import Ticket, VIP


class TestTicket(unittest.TestCase):
    """Testes para a classe Ticket base."""

    def test_imprime_valor(self) -> None:
        """Verifica se imprimeValor exibe o valor corretamente."""
        t = Ticket(10.0, 5.0)
        buf = io.StringIO()
        with redirect_stdout(buf):
            t.imprimeValor()
        self.assertEqual(buf.getvalue(), 'Valor: 10.0\n')

    def test_get_valor_ticket_soma(self) -> None:
        """Verifica se getValorTicket retorna a soma correta."""
        v = VIP(2.0, 3.0)
        self.assertEqual(v.getValorTicket(), 5.0)

    def test_set_valor_adicional_altera_soma(self) -> None:
        """Verifica se setValorAdicional altera o total retornado."""
        v = VIP(2.0, 3.0)
        v.setValorAdicional(10.0)
        self.assertEqual(v.getValorTicket(), 12.0)


class TestVIP(unittest.TestCase):
    """Testes para a classe VIP e ordem de saída."""

    def test_ordem_saida_imprime_valor(self) -> None:
        """Verifica se imprimeValor exibe 'Categoria: VIP' antes do valor base."""
        v = VIP(2.0, 3.0)
        buf = io.StringIO()
        with redirect_stdout(buf):
            v.imprimeValor()

        linhas = buf.getvalue().splitlines()
        self.assertEqual(len(linhas), 2)
        self.assertEqual(linhas[0], 'Categoria: VIP')
        self.assertEqual(linhas[1], 'Valor: 2.0')


if __name__ == '__main__':
    unittest.main()
