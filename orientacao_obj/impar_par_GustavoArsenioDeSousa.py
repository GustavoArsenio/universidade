def paridade(n: int) -> str:
    """Retorna 'par' se n é divisível por 2, caso contrário retorna 'ímpar'."""
    return "par" if n % 2 == 0 else "ímpar"


def main() -> int:
    try:
        entrada = int(input("Digite um número inteiro: "))
    except ValueError:
        print("Entrada inválida. Digite um número inteiro.")
        return 2
    resultado = paridade(entrada)
    if resultado == "par":
        print(f"O número {entrada} é PAR (divisível por 2).")
    else:
        print(f"O número {entrada} é ÍMPAR (não divisível por 2).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
