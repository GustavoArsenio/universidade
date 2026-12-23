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

Os testes cobrem impressão/soma de Ticket, ordem de impressão VIP e comportamento da hierarquia Animal, inclusive execução de demo por subprocesso. Ruff cobre os dois exemplos nomeados e compileall cobre esses diretórios. `bash -n` valida somente sintaxe do harness Fortran; `gfortran` está ausente, então o programa Fortran ainda não foi compilado/executado. Outros exercícios, arquivos compactados e Prolog seguem sem gates; não há type checker configurado.
