from __future__ import annotations

from abc import abstractmethod

from orientacao_obj.revisao_prova.animal import Animal


class Ave(Animal):
    def __init__(self, nome: str) -> None:
        super().__init__(nome)

    def falar(self, texto: str = '') -> None:
        print(f"Ave {self.nome} diz: {texto}")


class Mamifero(Animal):
    def __init__(self, nome: str, velocidade: int | float) -> None:
        super().__init__(nome)
        self.velocidade = velocidade

    @abstractmethod
    def falar(self) -> None: ...

    def correr(self) -> None:
        print(f' *** Mamifero {self.nome} está correndo *** ')



if __name__ == '__main__':
    ave = Ave('Animal Ave')
    ave.imprime()
    ave.falar(' Olá mundo ')

    class MeuMamifero(Mamifero):
        def falar(self, texto: str = '') -> None:
            print(f'Meu mamífero fala: {texto}')

    meu_mamifero = MeuMamifero('Meu Mamífero', 20)
    meu_mamifero.imprime()
    meu_mamifero.correr()
