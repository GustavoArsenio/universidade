# Universidade — exercícios de programação

Este repositório preserva exercícios e materiais acadêmicos do curso de Engenharia. As pastas e arquivos existentes continuam separados por disciplina; inventário e gates atuais estão registrados em [`PLAN.md`](PLAN.md).

## Exemplos Python com testes

`p1/ticket.py` demonstra herança múltipla cooperativa: `VIP` combina um mixin de categoria com `Ticket`, preservando os métodos em português do exercício. `orientacao_obj/revisao_prova` demonstra hierarquia abstrata de animais, interfaces tipadas, sobrescrita e uso dos módulos como pacote.

```bash
python3 -m unittest discover -s tests -v
ruff check p1/ticket.py tests/test_ticket.py
ruff check orientacao_obj/revisao_prova/animal.py orientacao_obj/revisao_prova/tipos_de_animais.py orientacao_obj/revisao_prova/animais.py tests/test_revisao_prova.py
python3 -m compileall -q p1 tests orientacao_obj/revisao_prova
bash -n paradigmas/fortran/calculadora/test.sh
```

Os testes Python cobrem impressão/soma de Ticket, ordem de impressão VIP e hierarquia Animal, inclusive execução de demo por subprocesso. Ruff cobre os dois exemplos nomeados e compileall cobre esses diretórios. A integração Fortran tem workflow dedicado; localmente `gfortran` continua ausente e a execução Fortran depende do CI. Outros exercícios, arquivos compactados e Prolog seguem sem gates; não há type checker configurado.

## Fortran Calculator — Testes de integração

O harness `paradigmas/fortran/calculadora/test.sh` compila `calculadora_seletiva.f90` em um diretório temporário isolado e invoca o validador Python `test_calculadora.py` com o binário compilado. O validador executa nove casos de integração cobrindo todas as operações válidas do programa:

- **Operações binárias (1–4):** soma, subtração, multiplicação e divisão com operandos `2 3`.
- **Operações unárias (5–9):** elevar ao quadrado, elevar ao cubo, raiz quadrada, raiz cúbica e logaritmo natural com operando `2`.

Cada caso alimenta os operandos necessários seguidos da opção de menu `0` para sair. O validador confirma que o processo termina com código zero, extrai o resultado numérico da linha de equação (após o marcador `=`), verifica que está dentro da tolerância absoluta `1e-5` do valor esperado, e garante que `PROCESSO FINALIZADO` aparece após o resultado.

**Escopo:** apenas as nove operações válidas representativas. Não cobre GUI, divisão por zero, domínio inválido de raiz/log, robustez de parsing ou `calculadora_simples.f90`.

```bash
sh paradigmas/fortran/calculadora/test.sh
```

O CI (`.github/workflows/fortran-calculator.yml`) instala `gfortran` no runner `ubuntu-24.04` e executa o harness completo a cada push, PR para `main` ou disparo manual.
