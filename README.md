# Universidade — exercícios de programação

Este repositório preserva exercícios e materiais acadêmicos do curso de Engenharia. As pastas e arquivos existentes continuam separados por disciplina; inventário e gates atuais estão registrados em [`PLAN.md`](PLAN.md).

## Exemplo Python com testes

`p1/ticket.py` demonstra herança múltipla cooperativa: `VIP` combina um mixin de categoria com `Ticket`, preservando os métodos em português do exercício.

```bash
python3 -m unittest discover -s tests -v
ruff check p1/ticket.py tests/test_ticket.py
python3 -m compileall -q p1 tests
```

Os testes cobrem impressão do valor base, soma/alteração do adicional e ordem da impressão VIP. Esses gates cobrem somente este exemplo Python; não validam os demais exercícios, arquivos compactados, Fortran ou Prolog.
