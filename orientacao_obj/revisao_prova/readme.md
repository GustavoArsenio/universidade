# Revisão de Prova — Hierarquia Animal

## Visão geral

Este exercício demonstra herança, abstração e sobrescrita de métodos em Python.

A hierarquia é:

```
Animal (ABC)
├── Ave
│   ├── BemTeVi
│   └── Papagaio
└── Mamifero
    ├── Vaca
    └── Cachorro
```

## Conceitos aplicados

### Classe abstrata

`Animal` é uma classe abstrata (herda de `ABC`) com o método abstrato `falar`.
Não é possível instanciar `Animal` diretamente; toda subclasse concreta deve
implementar `falar`.

### Implementação e sobrescrita de métodos

O método `falar` é implementado ou sobrescrito em diferentes pontos da hierarquia:

- `Ave.falar(texto='')` imprime a mensagem recebida como argumento.
- `BemTeVi.falar(texto='')` imprime uma saudação própria e aceita o texto
  opcional por compatibilidade com a interface de `Ave.falar`.
- `Cachorro.falar()` imprime que o cachorro diz olá.
- `Vaca.falar()` imprime que a vaca faz "Muuu".
- `Papagaio` herda `Ave.falar` sem sobrescrevê-lo.

### Herança simples (sem herança múltipla)

Cada classe herda de exatamente uma superclasse direta. Não há herança múltipla
em nenhum ponto da hierarquia. Por exemplo, `Vaca` herda apenas de `Mamifero`,
que por sua vez herda apenas de `Animal`.

### Propriedade de instância

`Mamifero` armazena a velocidade recebida no construtor em `self.velocidade`,
sem aplicar limites ou conversões.

### Tipagens

Os construtores e métodos públicos anotam nomes/textos como `str`, a velocidade
como `int | float` e a permissão de ordenha como `bool`. As anotações descrevem
o contrato; este exemplo não adiciona validação em runtime nem um type checker.

## Como executar

Os módulos são projetados para funcionar como pacote Python. Execute com:

```bash
# Testes unitários
python3 -m unittest discover -s tests -v

# Execução direta (demonstração)
python3 -m orientacao_obj.revisao_prova.animais
```

## Correções aplicadas

- `Animal` agora usa `ABC` de verdade; antes herdava implicitamente de `object`
  e `ABCMeta` estava importado mas não era aplicado, permitindo instanciação
  indevida.
- Removido o `print('Construtor Aniaml')` (typo e depuração) do construtor de
  `Animal`.
- `Mamifero.__init__` agora armazena `velocidade` em `self.velocidade`.
- `Vaca.ordenhar` corrigido: quando `permiteOrdenhar=True` imprime que **pode**
  ordenhar; quando `False` imprime que **não pode**.
- Imports trocados para importações absolutas de pacote (`orientacao_obj.revisao_prova...`).
