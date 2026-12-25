# Universidade — exercícios de programação

Este repositório preserva exercícios e materiais acadêmicos do curso de Engenharia. As pastas e arquivos existentes continuam separados por disciplina; inventário e gates atuais estão registrados em [`PLAN.md`](PLAN.md).

## Mapa do repositório

| Diretório | Área | Linguagem e módulo/execução | Execução ou teste | Limite de cobertura |
|---|---|---|---|---|
| `p1/` | Exercício de tickets | Python: `p1/ticket.py` | `python3 -m unittest discover -s tests -v` | Testes cobrem impressão/soma de Ticket e ordem de impressão VIP; não validam todos os comportamentos do exercício. |
| `orientacao_obj/` | Orientação a objetos | Python: `orientacao_obj/revisao_prova/animais.py`; `orientacao_obj/serie.py`; `orientacao_obj/impar_par_GustavoArsenioDeSousa.py` | `python3 -m unittest discover -s tests -v`; demonstração de animais: `python3 -m orientacao_obj.revisao_prova.animais` | `tests/test_revisao_prova.py` cobre a hierarquia Animal; `tests/test_serie.py`, a média da série; `tests/test_paridade.py`, importação, paridade e CLI do exemplo par/ímpar. Demais exercícios não têm gates gerais. |
| `sistemas_distribuidos/` | Calculadora cliente-servidor e sockets | Python: `sistemas_distribuidos/calculadora/cliente.py`, `servidor.py`; `sistemas_distribuidos/Sockets/client/src/main.py`, `server/src/main.py` | Testes sintéticos: `python3 -m unittest discover -s tests -v` | Testes de sockets cobrem protocolo local e manipulação de dados sintéticos; não iniciam serviço nem cobrem a calculadora cliente-servidor. |
| `paradigmas/fortran/calculadora/` | Calculadora | Fortran: `calculadora_seletiva.f90`; harness `test.sh` | `sh paradigmas/fortran/calculadora/test.sh` | Nove operações válidas; não cobre GUI, entradas inválidas ou `calculadora_simples.f90`. `gfortran` está ausente localmente. |
| `paradigmas/prolog/` | Exercícios Prolog | Prolog: exercícios Ex6–Ex8; runner `paradigmas/prolog/tests/test_exercises.py` | `python3 paradigmas/prolog/tests/test_exercises.py` | Nove casos de integração dos três exercícios; `swipl` está ausente localmente. |
| `paradigmas/prolog/lista 1 (David)/` | Exercícios JavaScript e Prolog | JavaScript: `Ex3.js`, `Ex4.js`, `Ex5.js`; Prolog: `Ex2.pl` | Sem comando de teste documentado | Sem gates documentados para estes arquivos. |
| `empreendedorismo/` | Materiais acadêmicos | PDFs | Leitura dos documentos | Materiais, sem gates automatizados. |

Os gates remotos de Fortran e Prolog descritos abaixo não foram repetidos nesta atividade; os comandos acima documentam como executá-los quando as ferramentas estão disponíveis.

## Exemplos Python com testes

`p1/ticket.py` demonstra herança múltipla cooperativa: `VIP` combina um mixin de categoria com `Ticket`, preservando os métodos em português do exercício. `orientacao_obj/revisao_prova` demonstra hierarquia abstrata de animais, interfaces tipadas, sobrescrita e uso dos módulos como pacote.

```bash
python3 -m unittest discover -s tests -v
ruff check p1/ticket.py tests/test_ticket.py
ruff check orientacao_obj/revisao_prova/animal.py orientacao_obj/revisao_prova/tipos_de_animais.py orientacao_obj/revisao_prova/animais.py tests/test_revisao_prova.py
python3 -m compileall -q p1 tests orientacao_obj/revisao_prova
bash -n paradigmas/fortran/calculadora/test.sh
```

Os testes Python cobrem impressão/soma de Ticket e ordem de impressão VIP (`tests/test_ticket.py`), a média da série (`tests/test_serie.py`), importação sem efeitos colaterais, paridade e CLI do exemplo par/ímpar (`tests/test_paridade.py`), além da hierarquia Animal e execução da demo por subprocesso (`tests/test_revisao_prova.py`). Os testes de sockets sintéticos estão descritos na tabela acima. Ruff cobre os dois exemplos nomeados e compileall cobre esses diretórios. A integração Fortran tem workflow dedicado; localmente `gfortran` continua ausente e a execução Fortran depende do CI. Outros exercícios e arquivos compactados seguem sem gates; os três exercícios Prolog cobertos abaixo têm runner e workflow próprios.

## Verificação de tipos com mypy

A checagem estática é executada pelo `mypy` em modo estrito (`strict = true`), alvo Python 3.10, cobrindo somente os quatro módulos de produção listados abaixo. A configuração reside em `mypy.ini` na raiz do repositório.

**Módulos cobertos:**

- `p1/ticket.py`
- `orientacao_obj/revisao_prova/animal.py`
- `orientacao_obj/revisao_prova/tipos_de_animais.py`
- `orientacao_obj/revisao_prova/animais.py`

**Comando local:**

```bash
pip install mypy==2.5.0
python3 -m mypy --config-file mypy.ini
```

**Limite de cobertura:** a checagem abrange apenas os quatro módulos acima. Testes, scripts auxiliares, outros pacotes e o restante do repositório não são verificados pelo mypy. O mypy valida anotações e consistência estática; ele **não** testa comportamento em runtime nem substitui a suíte de testes unitários. O pin `mypy==2.5.0` fixa a versão do verificador mas não controla dependências transitivas instaladas pelo pip.

## Prolog — exercícios testados por integração

O runner `paradigmas/prolog/tests/test_exercises.py` inicia um processo SWI-Prolog separado para cada caso e executa nove integrações: Ex6 (`leia`/`han` verdadeiros; `marcelo`/`juliana` falsos), Ex7 (`marcos` verdadeiro; `juliana` falso) e Ex8 (`juliana` verdadeiro; `marcelo` falso por ausência de viagem; `marcos` falso como controle). Cada caso exige saída do processo com código zero e marcador de sucesso explícito, de modo que erro de carga, sintaxe, predicado desconhecido ou execução não é contado como resultado falso esperado.

```bash
python3 paradigmas/prolog/tests/test_exercises.py
```

O workflow `.github/workflows/prolog-exercises.yml` instala `swi-prolog-nox` em Ubuntu 24.04 e executa esse comando. Localmente, o binário `swipl` não está disponível; a execução dos exercícios Prolog é validada pelo CI.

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

## CI — Testes Python sintéticos

O workflow `.github/workflows/python-tests.yml` executa os testes Python sintéticos em push/PR para `main` e por disparo manual (`workflow_dispatch`). Utiliza checkout sparse não-cone com allowlist explícita, runner `ubuntu-24.04`, matriz Python 3.10/3.12, permissão `contents: read` e `persist-credentials: false`.

```bash
PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s tests -v
```

**Escopo:** este workflow cobre **apenas testes Python sintéticos** (unidade pura, sem dependências externas, sem serviço ou conexão de rede; os testes de protocolo usam `socket.socketpair()` local para o transporte sintético, sem dados de produção). Não executa código Fortran, Prolog, notebooks, nem acessa câmera ou hardware. A cobertura é limitada aos módulos listados na allowlist do checkout sparse.
