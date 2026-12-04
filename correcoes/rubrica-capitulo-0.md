# Rubrica de correção — Cap 0 (Revisão)

> Documento **interno**, para o professor e para a IA que transcreve o áudio.
> O aluno lê a [especificação](../especificacoes/capitulo-0-revisao/especificacao.html);
> este arquivo diz como um resumo vira nota.

## 1. O contrato de cobertura — dez observações

Um áudio de correção só fecha nota quando responde a estas dez perguntas. Se
alguma ficar de fora, a ficha fica `cobertura: pendente` e o script **não**
calcula: ele lista o que perguntar.

| #   | Campo              | Pergunta                                                | Valores       |
| :-- | :----------------- | :------------------------------------------------------ | :------------ |
| 1   | `titulo_1`         | Vetores e produtos — o bloco está como?                 | 1–3           |
| 2   | `titulo_2`         | Retas, planos e distâncias — o bloco está como?         | 1–3           |
| 3   | `titulo_3`         | Circunferência e elipse — o bloco está como?            | 1–3           |
| 4   | `titulo_4`         | Curvas de nível — o bloco está como?                    | 1–3           |
| 5   | `titulo_5`         | Derivada parcial — o bloco está como?                   | 1–3           |
| 6   | `titulo_6`         | Gradiente — o bloco está como?                          | 1–3           |
| 7   | `exemplos_globais` | O conjunto dos exemplos é profundo e pertinente?        | 1–3           |
| 8   | `organizacao`      | Os seis títulos aparecem, na ordem do escopo?           | `sim`/`nao`   |
| 9   | `clareza`          | Entende na primeira leitura **e** a letra é legível?    | `sim`/`nao`   |
| 10  | `autonomia`        | Um colega ausente estudaria só por esse resumo?         | 1–3           |

Qualquer campo aceita `nao_observado`, que significa "o áudio não falou disso".
Não use `nao_observado` para "está ruim": isso é nível 1.

`clareza` empacota as duas checagens de forma da especificação ("entende na
primeira leitura" e "letra legível"). As duas têm que valer para dar `sim`.

## 2. Os seis títulos — níveis 1, 2 e 3

Cada título tem seis itens na especificação: definição em palavras, quando
usar, procedimento, símbolos, exemplo resolvido, por que funciona.

Uma falha é **decisiva** quando:

- falta o **quando usar**, ou
- falta a **definição em palavras**, ou
- o **procedimento não chega ao resultado** (executando os passos, um leitor
  não obtém a resposta), ou
- faltam **três ou mais** dos seis itens.

Qualquer outra falha é **de procedimento**: exemplo ausente ou errado, símbolo
não explicado, "por que funciona" vago, dois itens trocados de ordem.

Daí:

| Nível | Condição                               | Pontos |
| :---: | :------------------------------------- | -----: |
|   3   | Nenhuma falha                          |   1,00 |
|   2   | Uma ou duas falhas de procedimento     |   0,50 |
|   1   | Qualquer falha decisiva                |   0,00 |

Duas falhas de procedimento no mesmo título ainda dão nível 2. A terceira
derruba para nível 1, porque já configura "três ou mais itens" faltando.

## 3. Exemplos — o piso e o teste do "bobo"

Exemplo aparece duas vezes na conta, de propósito, e com papéis diferentes:

- **Dentro do título:** o item "um exemplo resolvido" vale presença e
  correção. Um **exemplo bobo ainda ganha o item** — ter exemplo vale mais do
  que não ter.
- **Fora, em `exemplos_globais`:** vale a profundidade do conjunto. Um exemplo
  bobo **não** ganha este ponto.

Teste do exemplo bobo, para aplicar sempre igual: **substituição direta na
definição, sem escolha de valores nem verificação do resultado**. Exemplo:
aplicar o produto escalar em `(1,0)·(0,1)` só para dizer que dá zero.

| Nível | Conjunto dos exemplos                                   |
| :---: | :------------------------------------------------------ |
|   3   | Exemplos escolhidos, com valores que exercitam o método |
|   2   | Mistura: alguns triviais, outros com escolha real       |
|   1   | Todos triviais, ou ausentes                             |

**Contradição proibida:** não é possível ter `titulo_N: 1` por falta de exemplo
e `exemplos_globais: 3` na mesma ficha. Se o conjunto é profundo, os exemplos
existem; se faltam exemplos em vários títulos, o global não passa de 1.

## 4. Forma

| Campo         | `sim` quando                                                       |
| :------------ | :----------------------------------------------------------------- |
| `organizacao` | Os blocos que existem estão na ordem do escopo e dá para localizá-los |
| `clareza`     | Um terceiro entende na primeira leitura **e** a letra é legível     |

**Completude não entra em `organizacao`.** Um título ausente já custa o ponto
inteiro daquele título; cobrar de novo em forma seria contar o mesmo defeito
duas vezes. `organizacao` julga a ordem e a localização do que foi escrito.

Forma vale 2 dos 10 pontos. É mais peso do que a especificação sugere ("a forma
desempata") — divergência assumida. Ajustar o texto da especificação no próximo
semestre.

## 5. Autonomia

O teste é o propósito real do resumo de memória: **um colega que faltou
consegue estudar só por ele?**

| Nível | Condição                                                             |
| :---: | :------------------------------------------------------------------- |
|   3   | Sim: os seis títulos bastam, sem precisar do livro nem das notas      |
|   2   | Quase: dá para seguir, mas um ou dois títulos ficam lacunares         |
|   1   | Não: é um índice ou um formulário, não um material de estudo          |

Autonomia não repete os outros itens: um resumo pode ter os seis títulos
corretos e ainda assim ser inútil como material de estudo (ou o contrário).

## 6. A conta

| Bloco                | Máximo | Como                                              |
| :------------------- | -----: | :------------------------------------------------ |
| Seis títulos         |   6,00 | 1,00 cada — nível 3 → 1,00 · 2 → 0,50 · 1 → 0,00  |
| Exemplos globais     |   1,00 | nível 3 → 1,00 · 2 → 0,50 · 1 → 0,00              |
| Organização          |   1,00 | `sim` → 1,00 · `nao` → 0,00                       |
| Clareza              |   1,00 | `sim` → 1,00 · `nao` → 0,00                       |
| Autonomia            |   1,00 | nível 3 → 1,00 · 2 → 0,50 · 1 → 0,00              |
| **Nota do capítulo** | **10,00** | soma                                           |

O par que a especificação promete também sai daqui, sem contradizer a nota:

- **Conteúdo (1–3)** = média dos seis títulos, arredondada para cima no `.5`.
- **Forma (1–3)** = 3 se `organizacao` e `clareza` valem; 2 se uma falha;
  1 se as duas falham.

`exemplos_globais` e `autonomia` entram só na nota de 0–10, não no par
conteúdo/forma.

## 7. Como ditar o áudio

Não precisa ditar os 36 itens. Dite **um bloco por título**, dizendo se está
completo ou o que falta, e depois as quatro observações globais. Roteiro:

```text
Aluno <matrícula>.
Título 1, vetores e produtos: <completo | o que falta>.
Título 2, retas, planos e distâncias: <...>.
Título 3, circunferência e elipse: <...>.
Título 4, curvas de nível: <...>.
Título 5, derivada parcial: <...>.
Título 6, gradiente: <...>.
Os exemplos, no conjunto: <profundos | triviais | mistos>.
Forma: os seis títulos aparecem na ordem? Dá para entender de primeira? A letra é legível?
Se eu faltasse, estudaria por esse resumo?
```

### Âncoras de fala → nota

Servem para mapear do mesmo jeito todas as vezes. Ampliar conforme os áudios
forem gravados.

| Fala                                                     | Efeito                   |
| :------------------------------------------------------- | :----------------------- |
| "está completo, sem erro"                                | `titulo_N: 3`            |
| "faltou o exemplo" / "o exemplo está errado"             | `titulo_N: 2`            |
| "errou a ordem dos passos"                               | `titulo_N: 2`            |
| "faltou o quando usar"                                   | `titulo_N: 1`            |
| "o procedimento não fecha" / "não chega no resultado"    | `titulo_N: 1`            |
| "ficou em branco" / "não deu nada mais" (seção do escopo ausente) | `titulo_N: 1`    |
| "não tem seção dedicada" / "só cita as equações gerais"   | `titulo_N: 1`            |
| "faltou" + nome do título                                 | `titulo_N: 1`            |
| "os exemplos são todos substituição direta"              | `exemplos_globais: 1`    |
| "não tem numeração nem índice"                           | `organizacao: nao`       |
| "não dá para ler" / "tive que decifrar"                  | `clareza: nao`           |
| "é um formulário, não explica nada"                      | `autonomia: 1`           |
| aponta um erro do resumo, sem dizer que item falta       | `pontos de retorno`, **não** mexe no nível |

A última linha é decisão do professor e vale mais que as demais: erro apontado no
áudio (definição torta, procedimento que ele corrige, exemplo errado) vai para
"pontos de retorno ao aluno" e **não** desconta nota. O nível do título só cai
quando o professor diz que o item faltou ou que o procedimento não fecha.

Falas que **revogam** um nível já dado — entram como correção, e não como nova
falha somada:

| Fala                                                     | Efeito                   |
| :------------------------------------------------------- | :----------------------- |
| "não tem nenhum exemplo em nenhum lugar"                 | `exemplos_globais: 1`    |
| "os exemplos são básicos" / "substituição direta"        | `exemplos_globais: 2`    |
| "aceitável" / "bem básico" / "sem mais"                  | `titulo_N: 2`            |
| descreve só o que está na folha ("falou de", "tem um diagrama", "deu um exemplo") | campo segue `nao_observado` |
| "está tudo lá, cobriu com detalhe"                        | `titulo_N: 3`            |

**Descrição de presença não é nível.** "Ela botou o ponto, definiu a norma, deu
um exemplo, falou de comutatividade" diz que o item existe, não que está
correto. Nível 3 exige os seis itens confirmados, e três deles não se enxergam
numa descrição de percurso — símbolos, "por que funciona" e se o procedimento
fecha. Presença se anota no corpo da ficha; o campo continua `nao_observado`
até uma fala que julgue o bloco.

**Áudio comprimido não é folha errada.** Quando a fala soa imprecisa ("produto
misto é produto vetorial vezes escalar"), a causa provável é a compressão da
fala, não um erro no resumo. Levante a dúvida no corpo da ficha, como
"hipótese a confirmar", e **só** ponha em pontos de retorno depois que o
professor confirmar. Ponto de retorno inventado custa credibilidade no parecer.

## 8. Anti-deriva

Corrigindo aluno por aluno, o mesmo defeito é descrito com palavras diferentes
em dias diferentes, e a nota deriva. Duas proteções:

1. **Corrija por bloco, não por prova.** Todos os títulos 1, depois todos os
   títulos 2, e assim por diante. O `--pendentes` ajuda a manter o foco no que
   falta.
2. **Use as âncoras da seção 7.** Se uma fala nova aparecer, acrescente na
   tabela antes de continuar — vale para o resto da turma.

## 9. Comandos

```bash
# Situação de todas as fichas do capítulo
python3 correcoes/ferramentas/nota-capitulo.py --capitulo 0

# Só quem ainda tem observação em aberto, com a pergunta a fazer
python3 correcoes/ferramentas/nota-capitulo.py --capitulo 0 --pendentes

# Grava notas/2026-2/capitulo-0.md e atualiza os campos derivados nas fichas
python3 correcoes/ferramentas/nota-capitulo.py --capitulo 0 --escrever --atualizar-fichas
```
