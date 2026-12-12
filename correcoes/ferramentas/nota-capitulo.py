#!/usr/bin/env python3
"""Calcula a nota do resumo de memória de um capítulo.

Lê as fichas de correção em ``correcoes/<semestre>/capitulo-<N>/fichas/*.md``,
valida o contrato de cobertura (dez observações), calcula a nota de 0 a 10 e o
par (conteúdo, forma) da especificação, e gera a tabela consolidada.

A rubrica que este script implementa está em ``correcoes/rubrica-capitulo-0.md``.

Uso::

    python3 correcoes/ferramentas/nota-capitulo.py --capitulo 0
    python3 correcoes/ferramentas/nota-capitulo.py --capitulo 0 --pendentes
    python3 correcoes/ferramentas/nota-capitulo.py --capitulo 0 --escrever --atualizar-fichas
"""

from __future__ import annotations

import argparse
import math
import os
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[2]

# Ficha e tabela detalhada moram no cofre, fora do repositório público.
# O repositório recebe só matrícula e nota, em notas/<semestre>.md.
COFRE = Path(os.environ.get("COFRE_DOCENCIA", "/opt/data/cofre-docencia"))

PENDENTE = "nao_observado"

TITULOS = {
    1: "Vetores e produtos",
    2: "Retas, planos e distâncias",
    3: "Circunferência e elipse",
    4: "Curvas de nível",
    5: "Derivada parcial",
    6: "Gradiente",
}

CAMPOS_NIVEL = [f"titulo_{i}" for i in range(1, 7)] + ["exemplos_globais", "autonomia"]
CAMPOS_SIM_NAO = ["organizacao", "clareza"]
CAMPOS_OBSERVADOS = CAMPOS_NIVEL + CAMPOS_SIM_NAO

PERGUNTAS = {
    **{
        f"titulo_{i}": f"Título {i} ({TITULOS[i]}): o bloco está completo, ou o que falta?"
        for i in TITULOS
    },
    "exemplos_globais": "No conjunto, os exemplos são profundos ou triviais?",
    "organizacao": "Os seis títulos aparecem, na ordem do escopo?",
    "clareza": "Dá para entender na primeira leitura e a letra é legível?",
    "autonomia": "Um colega que faltou estudaria só por esse resumo?",
}

NIVEL_PONTOS = {1: 0.0, 2: 0.5, 3: 1.0}

# Organização e clareza são binárias na rubrica, mas o professor às vezes dá meio
# ponto ("precisa ser trabalhada, mas não é o caso de zerar"). "0.5" registra isso.
PONTOS_SIM_NAO = {"sim": 1.0, "0.5": 0.5, "nao": 0.0}

DERIVADOS = ("cobertura", "conteudo", "forma", "nota", "status")


# --------------------------------------------------------------------------
# leitura da ficha
# --------------------------------------------------------------------------


def ler_ficha(caminho: Path) -> tuple[list[tuple[str, str]], str]:
    """Devolve (cabeçalho como lista de pares, corpo). Cabeçalho preserva a ordem."""
    linhas = caminho.read_text(encoding="utf-8").splitlines()
    if not linhas or linhas[0].strip() != "---":
        raise ValueError("não começa com '---'")

    fim = None
    for i in range(1, len(linhas)):
        if linhas[i].strip() == "---":
            fim = i
            break
    if fim is None:
        raise ValueError("front-matter sem '---' de fechamento")

    cabecalho: list[tuple[str, str]] = []
    for linha in linhas[1:fim]:
        texto = linha.strip()
        if not texto or texto.startswith("#"):
            continue
        if ":" not in linha:
            raise ValueError(f"linha sem ':' no front-matter: {linha!r}")
        chave, valor = linha.split(":", 1)
        cabecalho.append((chave.strip(), _limpar(valor.strip())))

    corpo = "\n".join(linhas[fim + 1 :])
    return cabecalho, corpo


def _limpar(valor: str) -> str:
    if len(valor) >= 2 and valor[0] == valor[-1] and valor[0] in "\"'":
        return valor[1:-1]
    return valor


def _normalizar(campo: str, valor: str) -> str:
    if campo in CAMPOS_SIM_NAO:
        valor = valor.strip().lower()
        if valor == "não":
            valor = "nao"
        valor = valor.replace(",", ".")
    return valor


def validar(dados: dict[str, str]) -> list[str]:
    """Devolve a lista de erros que impedem o cálculo da nota."""
    erros: list[str] = []

    matricula = dados.get("matricula", "")
    if not matricula:
        erros.append("campo 'matricula' ausente")
    elif not matricula.isdigit():
        erros.append(f"matrícula não é numérica: {matricula!r}")

    for campo in CAMPOS_OBSERVADOS:
        if campo not in dados:
            erros.append(f"campo '{campo}' ausente")
            continue
        valor = dados[campo]
        if valor == PENDENTE:
            continue
        if campo in CAMPOS_SIM_NAO:
            if valor not in PONTOS_SIM_NAO:
                erros.append(f"'{campo}' deve ser sim/nao/0.5, veio {valor!r}")
        elif valor not in {"1", "2", "3"}:
            erros.append(f"'{campo}' deve ser 1, 2, 3 ou {PENDENTE}, veio {valor!r}")

    return erros


def pendencias(dados: dict[str, str]) -> list[str]:
    """Observações que o áudio não cobriu."""
    return [c for c in CAMPOS_OBSERVADOS if dados.get(c) == PENDENTE]


# --------------------------------------------------------------------------
# cálculo
# --------------------------------------------------------------------------


def _arredondar(x: float) -> int:
    """Arredonda .5 para cima (não é o round() bancário do Python)."""
    return int(math.floor(x + 0.5))


def calcular(dados: dict[str, str]) -> dict[str, str | float]:
    niveis = [int(dados[f"titulo_{i}"]) for i in range(1, 7)]

    nota = (
        sum(NIVEL_PONTOS[n] for n in niveis)
        + NIVEL_PONTOS[int(dados["exemplos_globais"])]
        + PONTOS_SIM_NAO[dados["organizacao"]]
        + PONTOS_SIM_NAO[dados["clareza"]]
        + NIVEL_PONTOS[int(dados["autonomia"])]
    )

    conteudo = _arredondar(sum(niveis) / len(niveis))

    forma_falhas = (dados["organizacao"] != "sim") + (dados["clareza"] != "sim")
    forma = {0: 3, 1: 2, 2: 1}[forma_falhas]

    revisado = dados.get("revisado", "false").lower() in {"true", "sim", "1"}
    if pendencias(dados):
        status = "pendente"
    elif revisado:
        status = "lancada"
    else:
        status = "proposta"

    return {
        "cobertura": "completa" if not pendencias(dados) else "pendente",
        "conteudo": str(conteudo),
        "forma": str(forma),
        "nota_final": nota,
        "status": status,
    }


def numero(valor: float, casas: int = 2) -> str:
    """Formata com vírgula decimal, que é a convenção da disciplina."""
    return f"{valor:.{casas}f}".replace(".", ",")


# --------------------------------------------------------------------------
# tabela
# --------------------------------------------------------------------------


CABECALHO = [
    "Matrícula",
    "T1",
    "T2",
    "T3",
    "T4",
    "T5",
    "T6",
    "Ex",
    "Org",
    "Cla",
    "Aut",
    "Conteúdo",
    "Forma",
    "Nota",
    "Situação",
]

ALINHAMENTOS = ["esq"] + ["centro"] * 10 + ["dir", "centro", "dir", "esq"]


def _formatar(celula: str, largura: int, alinhamento: str) -> str:
    if alinhamento == "dir":
        return celula.rjust(largura)
    if alinhamento == "centro":
        return celula.center(largura)
    return celula.ljust(largura)


def render_tabela(cabecalho: list[str], linhas: list[list[str]]) -> str:
    larguras = [max(3, len(c)) for c in cabecalho]
    for linha in linhas:
        for i, celula in enumerate(linha):
            larguras[i] = max(larguras[i], len(celula))

    def linha_formatada(celulas: list[str]) -> str:
        partes = [
            _formatar(c, w, a)
            for c, w, a in zip(celulas, larguras, ALINHAMENTOS)
        ]
        return "| " + " | ".join(partes) + " |"

    separador = []
    for w, a in zip(larguras, ALINHAMENTOS):
        if a == "dir":
            separador.append("-" * (w - 1) + ":")
        elif a == "centro":
            separador.append(":" + "-" * (w - 2) + ":")
        else:
            separador.append(":" + "-" * (w - 1))

    saida = [linha_formatada(cabecalho), "| " + " | ".join(separador) + " |"]
    saida.extend(linha_formatada(linha) for linha in linhas)
    return "\n".join(saida)


def linha_aluno(dados: dict[str, str], calc: dict[str, str | float]) -> list[str]:
    # A ordem tem que ser a de CABECALHO: T1..T6, Ex, Org, Cla, Aut.
    campos = [f"titulo_{i}" for i in range(1, 7)]
    campos += ["exemplos_globais", "organizacao", "clareza", "autonomia"]

    celulas = [dados["matricula"]]
    for campo in campos:
        valor = dados[campo]
        celulas.append("—" if valor == PENDENTE else valor)
    celulas.append(str(calc["conteudo"]))
    celulas.append(str(calc["forma"]))
    celulas.append(numero(float(calc["nota_final"])))
    celulas.append(str(calc["status"]).capitalize())
    return celulas


# --------------------------------------------------------------------------
# escrita
# --------------------------------------------------------------------------


def regravar_ficha(
    caminho: Path,
    cabecalho: list[tuple[str, str]],
    corpo: str,
    derivados: dict[str, str],
) -> None:
    """Atualiza só os campos derivados, preservando ordem e o resto do arquivo."""
    novo: list[tuple[str, str]] = []
    vistos: set[str] = set()
    for chave, valor in cabecalho:
        if chave in derivados:
            novo.append((chave, derivados[chave]))
            vistos.add(chave)
        else:
            novo.append((chave, valor))
    for chave in DERIVADOS:
        if chave not in vistos and chave in derivados:
            novo.append((chave, derivados[chave]))

    texto = "---\n" + "\n".join(
        f"{k}: {v}" if v else f"{k}:" for k, v in novo
    ) + "\n---\n" + corpo
    caminho.write_text(texto, encoding="utf-8")


def montar_documento(
    capitulo: int,
    semestre: str,
    linhas: list[list[str]],
    pendencias_por_aluno: list[tuple[str, list[str]]],
    notas: list[float],
) -> str:
    total = len(linhas)
    pendentes = len(pendencias_por_aluno)
    avaliados = total - pendentes
    media = sum(notas) / len(notas) if notas else 0.0
    media_txt = numero(media) if notas else "—"

    bloco = [
        f"# Cálculo Vetorial — {semestre}",
        "",
        f"## Capítulo {capitulo} — Resumo de memória",
        "",
        (
            f"{total} aluno{'s' if total != 1 else ''} · "
            f"{avaliados} com nota · {pendentes} pendente{'s' if pendentes != 1 else ''} · "
            f"média {media_txt}"
        ),
        "",
        render_tabela(CABECALHO, linhas),
        "",
    ]

    if pendencias_por_aluno:
        bloco.append("## Pendentes")
        bloco.append("")
        bloco.append("Observação não coberta pelo áudio — o script não calcula a nota.")
        bloco.append("")
        for matricula, campos in pendencias_por_aluno:
            bloco.append(f"**{matricula}**")
            bloco.append("")
            for campo in campos:
                bloco.append(f"- `{campo}` — {PERGUNTAS[campo]}")
            bloco.append("")

    return "\n".join(bloco).rstrip() + "\n"


# --------------------------------------------------------------------------
# principal
# --------------------------------------------------------------------------


def _resolver(caminho: Path | None, padrao: Path) -> Path:
    if caminho is None:
        return padrao
    return caminho if caminho.is_absolute() else RAIZ / caminho


def _exibir(caminho: Path) -> str:
    try:
        return str(caminho.relative_to(RAIZ))
    except ValueError:
        return str(caminho)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Calcula a nota do resumo de memória de um capítulo."
    )
    parser.add_argument("--capitulo", type=int, required=True)
    parser.add_argument("--semestre", default="2026-2")
    parser.add_argument("--disciplina", default="calculo-vetorial")
    parser.add_argument("--fichas", type=Path, help="pasta das fichas")
    parser.add_argument("--saida", type=Path, help="arquivo da tabela consolidada")
    parser.add_argument(
        "--pendentes",
        action="store_true",
        help="lista só o que o áudio não cobriu",
    )
    parser.add_argument("--escrever", action="store_true", help="grava a tabela")
    parser.add_argument(
        "--atualizar-fichas",
        action="store_true",
        help="grava os campos derivados em cada ficha",
    )
    args = parser.parse_args(argv)

    base_cofre = COFRE / args.semestre / args.disciplina
    pasta_fichas = _resolver(args.fichas, base_cofre / "fichas")
    destino = _resolver(args.saida, base_cofre / "notas" / f"capitulo-{args.capitulo}.md")

    # Pasta inexistente é erro, não ausência de trabalho. O silêncio aqui já
    # fez parecer que não havia ficha pendente quando o caminho estava errado.
    if not pasta_fichas.is_dir():
        print(
            f"erro: pasta de fichas não existe: {pasta_fichas}\n"
            f"      confira --semestre e --disciplina, ou passe --fichas",
            file=sys.stderr,
        )
        return 2

    arquivos = sorted(p for p in pasta_fichas.glob("*.md") if not p.name.startswith("_"))
    if not arquivos:
        print(f"nenhuma ficha em {pasta_fichas}", file=sys.stderr)
        return 0

    linhas: list[list[str]] = []
    pendencias_por_aluno: list[tuple[str, list[str]]] = []
    notas: list[float] = []
    erros_totais = 0
    matriculas: dict[str, Path] = {}

    for arquivo in arquivos:
        try:
            cabecalho, corpo = ler_ficha(arquivo)
        except ValueError as exc:
            print(f"{arquivo.name}: front-matter inválido ({exc})", file=sys.stderr)
            erros_totais += 1
            continue

        dados = {k: _normalizar(k, v) for k, v in cabecalho}
        erros = validar(dados)
        if erros:
            print(f"{arquivo.name}:", file=sys.stderr)
            for erro in erros:
                print(f"  - {erro}", file=sys.stderr)
            erros_totais += len(erros)
            continue

        matricula = dados["matricula"]
        if matricula in matriculas:
            print(
                f"{arquivo.name}: matrícula {matricula} duplicada "
                f"(já em {matriculas[matricula].name})",
                file=sys.stderr,
            )
            erros_totais += 1
            continue
        matriculas[matricula] = arquivo

        capitulo_ficha = dados.get("capitulo")
        if capitulo_ficha and capitulo_ficha != str(args.capitulo):
            print(
                f"{arquivo.name}: capitulo={capitulo_ficha} mas "
                f"--capitulo {args.capitulo}",
                file=sys.stderr,
            )

        pendentes = pendencias(dados)
        if pendentes:
            pendencias_por_aluno.append((matricula, pendentes))
            linhas.append(
                [
                    matricula,
                    *["—"] * len(CAMPOS_NIVEL),
                    *["—"] * len(CAMPOS_SIM_NAO),
                    "—",
                    "—",
                    "—",
                    "Pendente",
                ]
            )
            if args.atualizar_fichas:
                regravar_ficha(
                    arquivo,
                    cabecalho,
                    corpo,
                    {
                        "cobertura": "pendente",
                        "conteudo": "",
                        "forma": "",
                        "nota": "",
                        "status": "pendente",
                    },
                )
            continue

        calc = calcular(dados)
        linhas.append(linha_aluno(dados, calc))
        notas.append(float(calc["nota_final"]))

        if args.atualizar_fichas:
            derivados = {
                "cobertura": str(calc["cobertura"]),
                "conteudo": str(calc["conteudo"]),
                "forma": str(calc["forma"]),
                "nota": numero(float(calc["nota_final"])),
                "status": str(calc["status"]),
            }
            regravar_ficha(arquivo, cabecalho, corpo, derivados)

    linhas.sort(key=lambda linha: linha[0])
    pendencias_por_aluno.sort(key=lambda item: item[0])

    if args.pendentes:
        total = len(linhas)
        if not pendencias_por_aluno:
            rotulo = "ficha" if total == 1 else "fichas"
            print(f"nenhuma pendência ({total} {rotulo})")
            return 1 if erros_totais else 0
        print(f"Pendentes ({len(pendencias_por_aluno)} de {total})")
        print()
        for matricula, campos in pendencias_por_aluno:
            plural = "observações" if len(campos) != 1 else "observação"
            print(f"{matricula} — faltam {len(campos)} {plural}")
            for campo in campos:
                print(f"  - {campo}: {PERGUNTAS[campo]}")
            print()
        return 1 if erros_totais else 0

    documento = montar_documento(
        args.capitulo, args.semestre, linhas, pendencias_por_aluno, notas
    )
    print(documento, end="")

    if args.escrever:
        destino.parent.mkdir(parents=True, exist_ok=True)
        destino.write_text(documento, encoding="utf-8")
        print(f"\ngravado em {_exibir(destino)}", file=sys.stderr)

    return 1 if erros_totais else 0


if __name__ == "__main__":
    sys.exit(main())
