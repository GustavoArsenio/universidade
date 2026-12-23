# PLAN.md — UNI-A01 Inventory Proposal

> **Scope:** Read-only exploration of `/mnt/d/d_projects/universidade`.
> **Date:** 2026-12-23
> **Objective:** Full inventory, classification candidates, and minimum gate matrix per language.
> **Constraint:** No modifications, no binary execution, no installs, no network access, no deletions.

> **State note:** Section 1 records the historical snapshot taken before this inventory plan was committed. Section 11 records a later dated follow-up snapshot; neither section should be read as a live Git query.

---

## 1. Repository State at Inventory Snapshot

| Field | Value |
|-------|-------|
| Branch | `main` |
| HEAD | `cb20ae3d6b712b493498d9fadeb7998d59269b51` ("Trabalhos finais") |
| Remote (origin) | `https://github.com/GustavoArsenio/universidade.git` |
| Worktree at inventory start | Clean; this was the baseline before generating this proposal |
| Worktree after this proposal | `?? PLAN.md` (this untracked deliverable); no other changes observed |

---

## 2. Aggregate Statistics

| Metric | Value |
|--------|-------|
| Baseline files (excl `.git/`, before this proposal) | 61 |
| Directories below root (excl `.git/`) | 28 |
| Total size (excl `.git/`) | ~1.5 MB (1 614 970 bytes) |
| Top-level directories | 5 |

---

## 3. File Counts by Extension

| Extension | Count | Category |
|-----------|-------|----------|
| `.py` | 27 | Python source |
| `.pl` | 7 | Prolog source |
| `.js` | 3 | JavaScript source |
| `.f90` | 3 | Fortran source |
| `.sh` | 1 | Shell script |
| `.pyc` | 6 | Python bytecode (cache) |
| `.md` | 5 | Markdown documentation |
| `.json` | 2 | JSON data |
| `.zip` | 2 | Archives (not opened) |
| `.pdf` | 2 | PDF documents |
| `.gitignore` | 1 | Git config |
| `.arquivo_dummy` | 1 | Placeholder/dummy |
| *(no ext)* `my_program` | 1 | ELF binary |

---

## 4. Directory Breakdown

| Directory | Files | Size | Content Summary |
|-----------|-------|------|-----------------|
| `empreendedorismo/` | 2 | 1.5 MB | PDF documents only (784 KB + 745 KB) |
| `orientacao_obj/` | 22 | 40 KB | Python OOP exercises: classes, inheritance, lists |
| `p1/` | 1 | <1 KB | Single file (`ticket.py`) |
| `paradigmas/` | 17 | 48 KB | Fortran calculator, Prolog family relations, JS scripts |
| `sistemas_distribuidos/` | 17 | 40 KB | Client-server socket project (Python), zip archives |

---

## 5. Source Code Statistics

- **Total source lines** (`.py` + `.pl` + `.js` + `.sh` + `.f90`): **1 299**
- **Source files:** 41 total

### Size Distribution (.py files)

| Range | Count |
|-------|-------|
| < 500 B | 8 |
| 500 B – 2 KB | 13 |
| > 2 KB | 6 |

### Largest Files (top 5 by size, excl `.git`)

| File | Size |
|------|------|
| `empreendedorismo/Aula 3 - Como conhecer o usuário e persona.pdf` | 784 KB |
| `empreendedorismo/mapa-empatia.pdf` | 745 KB |
| `paradigmas/fortran/calculadora/my_program` (ELF binary) | 21 KB |
| `sistemas_distribuidos/Sockets/project.zip` | 11 KB |
| `paradigmas/fortran/calculadora/calculadora_seletiva.f90` | 3.7 KB |

---

## 6. Classification Candidates (by likely purpose)

> **Note:** No artifact is declared disposable. These are groupings for future classification decisions.

### 6.1 Source Code — Python Exercises/Projects
- `orientacao_obj/classe/Pessoa.py`
- `orientacao_obj/heranca/h2/{Aluno,Equipe,main}.py`
- `orientacao_obj/heranca/heranca.py`
- `orientacao_obj/impar_par_GustavoArsenioDeSousa.py`
- `orientacao_obj/lista_poo_engenharia/{1..5}.py`
- `orientacao_obj/revisao_prova/{__init__,animal,animais,tipos_de_animais}.py`
- `orientacao_obj/serie.py`
- `p1/ticket.py`
- `sistemas_distribuidos/Sockets/client/src/{__init__,main,user_interface}.py`
- `sistemas_distribuidos/Sockets/server/src/__init__.py`
- `sistemas_distribuidos/Sockets/server/src/data_manipulation/{__init__,data_manipulator}.py`
- `sistemas_distribuidos/Sockets/server/src/main.py`
- `sistemas_distribuidos/calculadora/{cliente,servidor}.py`
- `paradigmas/fortran/calculadora/calculadora.py`

### 6.2 Source Code — Prolog
- `paradigmas/prolog/grande_familia/data.pl`
- `paradigmas/prolog/lista 1 (David)/{data,Ex2,Ex6,Ex7,Ex8}.pl`
- `paradigmas/prolog/prova/data.pl`

### 6.3 Source Code — JavaScript
- `paradigmas/prolog/lista 1 (David)/{Ex3,Ex4,Ex5}.js`

### 6.4 Source Code — Fortran
- `paradigmas/fortran/calculadora/calculadora_seletiva.f90`
- `paradigmas/fortran/calculadora/modulo_calculadora/calculadora_simples.f90`
- `paradigmas/fortran/calculadora/variables.f90`

### 6.5 Source Code — Shell
- `paradigmas/fortran/calculadora/test.sh`

### 6.6 Documentation / Markdown
- `README.md` (repo root)
- `orientacao_obj/heranca/h2/README.md`
- `orientacao_obj/lista_poo_engenharia/readme.md`
- `orientacao_obj/revisao_prova/readme.md`
- `paradigmas/fortran/calculadora/readme.md`

### 6.7 Data / Config
- `sistemas_distribuidos/Sockets/server/data/T1.json`
- `sistemas_distribuidos/Sockets/server/data/Teste.json`
- `.gitignore`

### 6.8 Archives (not opened per constraint)
- `sistemas_distribuidos/calculadora/calculadora_cliente_servidor.zip` (1.2 KB)
- `sistemas_distribuidos/Sockets/project.zip` (11 KB)

### 6.9 Binary / Compiled Artifacts
- `paradigmas/fortran/calculadora/my_program` — ELF 64-bit x86-64, dynamically linked, not stripped (21 KB)

### 6.10 Cache / Bytecode (`__pycache__`)
- `orientacao_obj/heranca/h2/__pycache__/` — 3 `.pyc` files (cpython-38)
- `sistemas_distribuidos/Sockets/client/src/__pycache__/` — 1 `.pyc` file
- `sistemas_distribuidos/Sockets/server/src/data_manipulation/__pycache__/` — 2 `.pyc` files

### 6.11 PDF Documents (non-code)
- `empreendedorismo/Aula 3 - Como conhecer o usuário e persona.pdf`
- `empreendedorismo/mapa-empatia.pdf`

### 6.12 Placeholder / Dummy
- `sistemas_distribuidos/Sockets/server/data/.arquivo_dummy`

---

## 7. Available Tools (no installation required)

| Tool | Path | Version |
|------|------|---------|
| python3 | `~/.asdf/shims/python3` | 3.10.20 |
| ruff | `~/.asdf/shims/ruff` | 0.15.10 |
| node | `~/.asdf/installs/nodejs/22.13.0/bin/node` | 22.13.0 |
| bash | `/usr/bin/bash` | 5.2.21 |
| git | `/usr/bin/git` | 2.43.0 |
| gcc | `/usr/bin/gcc` | available |
| make | `/usr/bin/make` | available |
| jq | `/usr/bin/jq` | available |
| unzip | `/usr/bin/unzip` | available |
| file | `/usr/bin/file` | available |
| perl | `/usr/bin/perl` | 5.38.x |

### Missing Tools (would require installation)

| Tool | Needed For | Status |
|------|-----------|--------|
| `gfortran` | Fortran compilation/validation | ❌ NOT FOUND |
| `swipl` / `prolog` | Prolog parse/execution | ❌ NOT FOUND |
| `shellcheck` | Shell script linting | ❌ NOT FOUND |

---

## 8. Minimum Gate Matrix per Language

| Language | Gate 1 — Syntax Check | Gate 2 — Lint | Gate 3 — Run/Test | Tool Available? |
|----------|----------------------|---------------|--------------------|:---------------:|
| **Python** (`.py`) | `python3 -m py_compile <file>` | `ruff check <file>` | `python3 <file>` or pytest | ✅ All available |
| **Prolog** (`.pl`) | Parse check via SWI-Prolog | — | `swipl -g halt` | ❌ No swipl installed |
| **Fortran** (`.f90`) | `gfortran -fsyntax-only <file>` | — | `gfortran -o out <file> && ./out` | ❌ No gfortran installed |
| **JavaScript** (`.js`) | `node --check <file>` | eslint (not found) | `node <file>` | ✅ node available; ⚠️ no eslint |
| **Shell** (`.sh`) | `bash -n <file>` | shellcheck (not found) | `bash <file>` | ✅ bash available; ⚠️ no shellcheck |

### Gate Execution Notes

- **Python:** Full 3-gate coverage is achievable today with zero installs.
- **JavaScript:** Syntax gate (`node --check`) and execution gate are available. Lint requires eslint install (optional).
- **Shell:** Syntax gate (`bash -n`) and execution gate are available. `shellcheck` would add depth but is optional.
- **Fortran & Prolog:** Cannot be validated without installing `gfortran` and `swipl` respectively. These gates are **blocked** until tooling is provided.

---

## 9. Observations & Risks

1. **Stale bytecode:** All `.pyc` files are `cpython-38` but the system Python is 3.10.20 — they will be regenerated on next run and are safe to ignore for gate purposes.
2. **Binary in repo:** `my_program` (ELF) is tracked by git; consider `.gitignore` addition if future cleanup is planned.
3. **Archives unopened:** Two `.zip` files were not inspected per constraint; their contents may overlap with existing source or contain additional artifacts.
4. **No test framework detected:** No `pytest.ini`, `setup.py`, `package.json`, or test directories found — Gate 3 would rely on direct execution.
5. **Missing lint for JS/Shell:** `eslint` and `shellcheck` are not installed; gates 2 for these languages cannot run without install.

---

## 10. Commands Used & Exit Codes (Appendix)

| # | Command | Exit Code | Purpose |
|---|---------|-----------|---------|
| 1 | `git branch --show-current` | 0 | Confirm branch |
| 2 | `git rev-parse HEAD` | 0 | Capture HEAD commit |
| 3 | `git remote -v` | 0 | List remotes |
| 4 | `git status --short` | 0 | Verify clean worktree |
| 5 | `find . -not -path './.git/*' -type f \| wc -l` | 0 | Count files |
| 6 | `find . -not -path './.git/*' -type d \| wc -l` | 0 | Count directories |
| 7 | `du -sh . --exclude=.git` | 0 | Total size |
| 8 | `find … -printf '%s %p\n' \| sort -rn \| head -20` | 0 | Largest files |
| 9 | `find … \| sed 's/.*\.//' \| sort \| uniq -c \| sort -rn` | 0 | Extension counts |
| 10 | `which python3 node gcc make git jq unzip file bash perl shellcheck flake8 ruff eslint gfortran swipl` | 1 (partial) | Tool availability |
| 11 | `python3 --version` | 0 | Python version |
| 12 | `node --version` | 0 | Node version |
| 13 | `ruff --version` | 0 | Ruff version |
| 14 | `bash --version \| head -1` | 0 | Bash version |
| 15 | `git --version` | 0 | Git version |
| 16 | `find … -exec wc -l {} +` | 0 | Source line count |
| 17 | `find … -name '*.py' -printf '%s\n' \| awk …` | 0 | Size distribution |
| 18 | `for d in …; do … done` | 0 | Per-directory stats |
| 19 | `file paradigmas/fortran/calculadora/my_program` | 0 | Binary identification |
| 20 | `cat .gitignore` | 0 | Read gitignore rules |
| 21 | `which shellcheck` | 1 | Confirm not available |
| 22 | `which gfortran swipl prolog` | 1 | Confirm not available |
| 23 | `find … -printf '%s\n' \| awk '{s+=$1}…'` | 0 | Total bytes |

---

*At the inventory snapshot, this plan was the only untracked post-inventory worktree change.*

## 11. Repository State at Follow-up Snapshot (2026-12-23)

- At the start of this follow-up, branch was `main`, HEAD was `1c7fbee630fd8570a37303ecd43553ca6f5a3807` (`docs: add university repository inventory plan`), and `git status -sb` reported a clean worktree with `## main...origin/main`.
- `PLAN.md` was already tracked by Git. The tracking-ref comparison is not a fresh network check; a later documentation-only commit updated this snapshot section.
- The original inventory baseline remains `cb20ae3d6b712b493498d9fadeb7998d59269b51`; do not read the historical state fields above as current HEAD.
- At the time of this state snapshot, no language gates had been run. The inventory and gate matrix remain proposals; the later UNI-A02 outcome is recorded below.

## 12. Follow-up Outcomes — Python Sample and Generated Artifacts

- UNI-A02 adds four `unittest` cases for `p1/ticket.py` and preserves its constructor/method names while making the VIP mixin cooperative. Coordinator validation passed 4/4, Ruff 0.15.10 and `compileall`; commit `d7a5aac`.
- UNI-A03 documents those commands in this README and adds `.gitignore` patterns for Python bytecode/cache. `git check-ignore` confirmed new `p1/__pycache__` output is ignored. The six pre-existing tracked `.pyc` files remain tracked and untouched; this change does not remove history or artifacts.
- UNI-A04 corrected `orientacao_obj/revisao_prova`: real ABC contract; package imports; stored mammal speed; coherent milking permission; local concrete mammal in the module demonstration; Python 3.10 annotations; README and 17 focused tests. The coordinator's complete test discovery ran 21 tests, with Ruff default/selective checks, both package demos, compileall and whitespace checks passing. Commit `030bdca` is on remote `main`.
- UNI-A05 makes the Fortran shell harness LF, isolates build/input outputs in a private temporary directory, preserves original cases, propagates errors and leaves the tracked ELF unchanged. `bash -n` passes; runtime remains `NOT VERIFIED` without gfortran. Commit `d643d4a` is on remote `main`.
- These gates cover `p1/ticket.py`, the focused animal hierarchy and Fortran harness shell syntax. Other Python exercises, full Fortran compile/run, Prolog, PDFs, archives and the tracked ELF executable remain unvalidated or out of scope. Missing `gfortran`/SWI-Prolog remain toolchain blockers.
