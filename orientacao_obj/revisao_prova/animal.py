from __future__ import annotations

from abc import ABC, abstractmethod


class Animal(ABC):
    def __init__(self, nome: str) -> None:
        super().__init__()
        self.nome = nome

    def imprime(self) -> None:
        print(f' Nome do Animal : {self.getNome()}')

    def getNome(self) -> str:
        return self.nome

    @abstractmethod
    def falar(self) -> None:
        pass


if __name__ == '__main__':
    print("Animal é uma classe abstrata e não pode ser instanciada diretamente.")
