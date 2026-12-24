"""Módulo de tickets com suporte a categoria VIP via herança múltipla."""

from __future__ import annotations

from typing import Protocol, cast


class _ImprimeValorBase(Protocol):
    """Contrato mínimo exigido do método base cooperativo."""

    def imprimeValor(self) -> None: ...


class ImprimivelVIPMixin:
    """Mixin que adiciona prefixo de categoria VIP à impressão.

    Este mixin deve ser usado em conjunto com :class:`Ticket` para
    indicar a categoria do ticket antes de delegar ao método base.
    """

    def imprimeValor(self) -> None:
        """Imprime a categoria VIP e delega ao método base via super()."""
        print('Categoria: VIP')
        cast('_ImprimeValorBase', super()).imprimeValor()


class Ticket:
    """Representa um ticket com valor base e adicional.

    Attributes:
        valor (int | float): Valor base do ticket.
        valorAdicional (int | float): Valor adicional somado ao total.
    """

    def __init__(self, valor: int | float, valorAdicional: int | float) -> None:
        self.valor = valor
        self.valorAdicional = valorAdicional

    def imprimeValor(self) -> None:
        """Imprime o valor base do ticket."""
        print(f'Valor: {self.valor}')


class VIP(ImprimivelVIPMixin, Ticket):
    """Ticket VIP com valor adicional e impressão de categoria.

    Herda de :class:`ImprimivelVIPMixin` para a impressão cooperativa
    e de :class:`Ticket` para funcionalidade base. A ordem das bases
    garante que o mixin execute primeiro (cooperative printing).
    """

    def getValorTicket(self) -> int | float:
        """Retorna a soma do valor base com o valor adicional.

        Returns:
            int | float: Total do ticket (valor + valorAdicional).
        """
        return self.valor + self.valorAdicional

    def setValorAdicional(self, valorAdicional: int | float) -> None:
        """Atualiza o valor adicional do ticket.

        Args:
            valorAdicional (int | float): Novo valor adicional.
        """
        self.valorAdicional = valorAdicional


if __name__ == '__main__':
    teste_vip = VIP(2, 3)
    teste_vip.imprimeValor()
    print(teste_vip.getValorTicket())
