# Guia para Agentes de IA — Correção de Avaliações

Este diretório é a **bancada de trabalho da correção**. Ele não é material do
aluno: a especificação que o aluno lê fica em `especificacoes/`, e o registro
oficial de notas fica em `notas/`.

## Estrutura

```
correcoes/
├── AGENTS.md                     # este arquivo
├── rubrica-capitulo-0.md         # critérios, roteiro de áudio, âncoras fala→nota
├── modelo-ficha.md               # modelo de ficha (não é lida pelo script)
├── ferramentas/
│   └── nota-capitulo.py          # valida, calcula e consolida
└── <semestre>/
    └── capitulo-<N>/
        ├── fichas/<matricula>.md
        └── transcricoes/<matricula>.md
```

O script lê `fichas/*.md` e ignora qualquer arquivo que comece com `_` — é
onde ficam modelos e rascunhos.

## O fluxo

```
áudio → transcrição → ficha → validação → nota
                        ↑
              se faltar observação, perguntar
```

1. Transcrever o áudio em `transcricoes/<matricula>.md`, verbatim.
2. Preencher a ficha em `fichas/<matricula>.md` a partir de `modelo-ficha.md`.
3. Rodar `--pendentes`. Se houver observação em aberto, perguntar ao professor
   — **não** adivinhar, **não** usar `nao_observado` como "está ruim".
4. Rodar `--escrever --atualizar-fichas` para gerar a tabela consolidada.

## Regras

- **Nunca invente nota.** A IA preenche a nota como proposta (`status:
  proposta`). Ela só vira lançada quando o professor marca `revisado: true`.
- **Nunca omita `nao_observado`.** Se o áudio não cobriu um dos dez campos, o
  campo fica `nao_observado`. O script se recusa a calcular, e é isso que
  impede um áudio curto de fechar nota de um resumo de três folhas.
- **Uma ficha por matrícula.** Sem nomes: a convenção de `notas/` é registrar
  só a matrícula (ver `notas/2026-1.md`). Nome fica no programa da disciplina,
  não aqui.
- **A transcrição é separada da ficha.** A ficha pode ser reescrita; a
  transcrição não. É ela que sustenta a nota em caso de recurso.
- **Os números não são editados à mão.** `conteudo`, `forma`, `nota` e `status`
  são derivados. Se estiverem errados, o erro está nos dez campos de entrada.
- **Corrija por bloco, não por aluno.** Todos os títulos 1, depois todos os
  títulos 2. Ver `rubrica-capitulo-0.md`, seção 8.

## Formato da ficha

Front-matter com **escalares apenas** — uma chave e um valor por linha, sem
listas nem aninhamento. O corpo é livre, mas mantenha as seções do modelo:
perguntas pendentes, falhas citadas, transcrição, observações do professor.

| Campo                                  | Valores                                     |
| :------------------------------------- | :------------------------------------------ |
| `matricula`                            | somente dígitos                             |
| `capitulo`                             | inteiro                                     |
| `titulo_1` … `titulo_6`                | `1` `2` `3` `nao_observado`                 |
| `exemplos_globais`, `autonomia`        | `1` `2` `3` `nao_observado`                 |
| `organizacao`, `clareza`               | `sim` `nao` `nao_observado`                 |
| `cobertura`, `conteudo`, `forma`, `nota`, `status` | derivados — o script escreve |
| `revisado`                             | `true` / `false` — só o professor escreve   |

## Comandos

```bash
python3 correcoes/ferramentas/nota-capitulo.py --capitulo 0
python3 correcoes/ferramentas/nota-capitulo.py --capitulo 0 --pendentes
python3 correcoes/ferramentas/nota-capitulo.py --capitulo 0 --escrever --atualizar-fichas
```

A rubrica completa — níveis, teste do exemplo bobo, âncoras de fala, a conta —
está em `rubrica-capitulo-0.md`. Leia antes de preencher qualquer ficha.
