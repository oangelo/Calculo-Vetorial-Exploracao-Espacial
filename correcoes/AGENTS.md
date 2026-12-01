# Guia para Agentes de IA: Correção de Avaliações

Este diretório é a **bancada de trabalho da correção**. Não é material do aluno:
a especificação que o aluno lê fica em `especificacoes/`, e a nota consolidada
do semestre fica em `notas/`.

## Regra de dados

O repositório é **público**. Da correção, entra nele **apenas** matrícula e nota,
e apenas no arquivo `notas/<semestre>.md`.

Fica **fora** do repositório, no cofre local `/opt/data/cofre-docencia/`:

- nome do aluno;
- ficha de correção;
- transcrição do áudio de correção;
- parecer e comentário sobre o trabalho do aluno, em Markdown ou PDF.

E a nota só entra no repositório depois que o professor **abrir o arquivo e
autorizar explicitamente** o commit. Sem essa autorização, nada de `git add`.

## Estrutura

No repositório:

```
correcoes/
├── AGENTS.md                        # este arquivo
├── rubrica-capitulo-<N>.md          # critérios, roteiro de áudio, âncoras fala→nota
├── modelo-ficha.md                  # modelo de ficha (o script ignora)
└── ferramentas/
    ├── nota-capitulo.py             # valida, calcula e consolida
    └── parecer-pdf.py               # gera o PDF de devolução, lendo o cofre

notas/
└── <semestre>.md                    # matrícula, notas e situação
```

No cofre, fora do repositório:

```
/opt/data/cofre-docencia/
├── LEIA.md
├── guarda-nomes.py                  # hook de pre-commit: bloqueia nome de aluno
└── <semestre>/<disciplina>/
    ├── turma.tsv                    # matricula <TAB> nome <TAB> componente
    ├── fichas/<matricula>.md
    └── pareceres/<matricula>[-capN].{md,pdf}
```

O cofre é a **ponte entre matrícula e nome**. É o único lugar onde os dois
aparecem juntos.

## O fluxo

```
áudio → transcrição → ficha (cofre) → validação → parecer → autorização
                        ↑                                      ↓
              se faltar observação, perguntar        nota no repo
```

1. Transcrever o áudio e guardar a transcrição na própria ficha, no cofre.
2. Preencher a ficha a partir de `modelo-ficha.md`.
3. Rodar `--pendentes`. Se houver observação em aberto, perguntar ao professor.
   **Não** adivinhar, **não** usar `nao_observado` como "está ruim".
4. Escrever o parecer em Markdown no cofre e gerar o PDF com `parecer-pdf.py`.
5. Mostrar o PDF ao professor.
6. Só depois da autorização dele, atualizar `notas/<semestre>.md` e commitar.

## Regras

- **Nunca invente nota.** A IA preenche a nota como proposta (`status:
  proposta`). Ela só vira lançada quando o professor marca `revisado: true`.
- **Nunca omita `nao_observado`.** Se o áudio não cobriu um dos dez campos, o
  campo fica `nao_observado`. O script se recusa a calcular, e é isso que
  impede um áudio curto de fechar nota de um resumo de três folhas.
- **Falha decisiva é só o que a rubrica lista**: falta o "quando usar", falta a
  definição em palavras, o procedimento não chega ao resultado, ou faltam três
  itens. "Ficou confuso" não é falha decisiva.
- **Uma ficha por matrícula**, sem nome.
- **A transcrição é separada da ficha.** A ficha pode ser reescrita; a
  transcrição não. É ela que sustenta a nota em caso de recurso. Fala que cita
  o nome do aluno entra na transcrição como `[nome da aluna]`.
- **Os números não são editados à mão.** `conteudo`, `forma`, `nota` e `status`
  são derivados. Se estiverem errados, o erro está nos dez campos de entrada.
- **Corrija por bloco, não por aluno.** Todos os títulos 1, depois todos os
  títulos 2. Ver `rubrica-capitulo-0.md`, seção 8.

## Formato da ficha

Front-matter com **escalares apenas**: uma chave e um valor por linha, sem
listas nem aninhamento. O corpo é livre, mas mantenha as seções do modelo:
perguntas pendentes, pontos de retorno ao aluno, transcrição, observações do
professor.

| Campo                                              | Valores                                  |
| :------------------------------------------------- | :--------------------------------------- |
| `matricula`                                        | somente dígitos                          |
| `capitulo`                                         | inteiro                                  |
| `titulo_1` até `titulo_6`                          | `1` `2` `3` `nao_observado`              |
| `exemplos_globais`, `autonomia`                    | `1` `2` `3` `nao_observado`              |
| `organizacao`, `clareza`                           | `sim` `nao` `nao_observado`              |
| `cobertura`, `conteudo`, `forma`, `nota`, `status` | derivados, o script escreve              |
| `revisado`                                         | `true` / `false`, só o professor escreve |

## Formato da planilha de notas

Um arquivo por semestre, `notas/<semestre>.md`, como em `notas/2026-1.md`.

No semestre 2026/2 a avaliação é escrita e uma por capítulo, então a planilha tem
**P1 a P10**: P1 é o capítulo 0, e assim por diante, com os capítulos 9 e 10
formando um bloco só.

| Matrícula | P1 | … | P10 | PF | Média Parcial (MP) | Nota Final (NF) | Média pós-PF | Situação |
| :-------- | -: | - | --: | -: | -----------------: | --------------: | -----------: | :------- |

**MP** é a média de P1 a P10. **NF** é (MP + PF) / 2, e só existe quando há PF.
Notas em branco contam como 0.

## Comandos

Os caminhos padrão do script já apontam para o cofre:
`/opt/data/cofre-docencia/<semestre>/<disciplina>/fichas`, com `--disciplina`
valendo `calculo-vetorial` por omissão. A tabela detalhada é gravada em
`<cofre>/<semestre>/<disciplina>/notas/capitulo-<N>.md`, **nunca** no
repositório. Se a pasta de fichas não existir, o script para com erro e mostra
o caminho, em vez de responder "nenhuma ficha".

```bash
# validação; já lê as fichas do cofre e não escreve nada
python3 correcoes/ferramentas/nota-capitulo.py --capitulo 0 --pendentes

# cálculo e gravação da tabela detalhada, no cofre
python3 correcoes/ferramentas/nota-capitulo.py --capitulo 0 --escrever

# PDF de devolução
python3 correcoes/ferramentas/parecer-pdf.py --matricula 202510086711 --capitulo 0 \
    --comentario /opt/data/cofre-docencia/2026-2/calculo-vetorial/pareceres/202510086711.md \
    --saida /opt/data/cofre-docencia/2026-2/calculo-vetorial/pareceres/202510086711-cap0.pdf
```

A rubrica completa, com níveis, teste do exemplo bobo, âncoras de fala e a
conta, está em `rubrica-capitulo-0.md`. Leia antes de preencher qualquer ficha.
