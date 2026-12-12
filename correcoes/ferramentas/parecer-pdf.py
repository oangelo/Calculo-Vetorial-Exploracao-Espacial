#!/usr/bin/env python3
"""Gera o parecer de correção em PDF para entrega ao aluno.

Lê a ficha do aluno em correcoes/<sem>/capitulo-N/fichas/<matricula>.md,
pega o nome no cofre local (nunca no repositório) e monta um A4 com a tabela
dos dez campos, o comentário e o bloco de manifestação, com espaço para a
aluna aceitar a nota ou pedir revisão e assinar.

Uso:
    python3 correcoes/ferramentas/parecer-pdf.py --matricula 202510086711 \
        --capitulo 0 --comentario correcoes/2026-2/capitulo-0/pareceres/202510086711.md \
        --saida /caminho/parecer.pdf
"""

from __future__ import annotations

import argparse
import csv
import io
import os
import re
import sys
from pathlib import Path

from reportlab.lib import colors
from reportlab.lib.enums import TA_JUSTIFY, TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (
    BaseDocTemplate,
    CondPageBreak,
    Frame,
    KeepTogether,
    PageBreak,
    PageTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle,
)

RAIZ = Path(__file__).resolve().parents[2]
COFRE = Path(os.environ.get("COFRE_DOCENCIA", "/opt/data/cofre-docencia"))

REGULAR = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
MONO = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf"

CINZA = colors.HexColor("#555555")
LINHA = colors.HexColor("#BBBBBB")
FUNDO = colors.HexColor("#F2F2F2")

ROTULOS = [
    ("titulo_1", "1. Vetores e produtos"),
    ("titulo_2", "2. Retas, planos e distâncias"),
    ("titulo_3", "3. Circunferência e elipse"),
    ("titulo_4", "4. Curvas de nível"),
    ("titulo_5", "5. Derivada parcial"),
    ("titulo_6", "6. Gradiente"),
    ("exemplos_globais", "Exemplos resolvidos"),
    ("organizacao", "Organização"),
    ("clareza", "Clareza e legibilidade"),
    ("autonomia", "Autonomia do resumo"),
]

PONTOS = {"1": 0.0, "2": 0.5, "3": 1.0}
SIMNAO = {"sim": 1.0, "nao": 0.0}

LEGENDA = (
    "Níveis: 3 = completo, 1,00 ponto &nbsp;·&nbsp; 2 = uma ou duas falhas, 0,50 "
    "&nbsp;·&nbsp; 1 = falha decisiva ou item ausente, 0,00. "
    "Os dez itens somam 10,00 pontos."
)


def _fonte() -> None:
    pdfmetrics.registerFont(TTFont("DejaVu", REGULAR))
    pdfmetrics.registerFont(TTFont("DejaVu-Bold", BOLD))
    pdfmetrics.registerFont(TTFont("DejaVuMono", MONO))
    pdfmetrics.registerFontFamily(
        "DejaVu", normal="DejaVu", bold="DejaVu-Bold", italic="DejaVu", boldItalic="DejaVu-Bold"
    )


def ler_ficha(caminho: Path) -> dict[str, str]:
    dados: dict[str, str] = {}
    for linha in caminho.read_text(encoding="utf-8").splitlines():
        if linha.strip() == "---":
            if dados:
                break
            continue
        if ":" in linha:
            chave, valor = linha.split(":", 1)
            dados[chave.strip()] = valor.strip()
    return dados


def ler_nome(matricula: str) -> str | None:
    """Nome do aluno vem do cofre local. Ausente, o PDF sai só com matrícula."""
    if not COFRE.is_dir():
        return None
    for arq in sorted(COFRE.glob("**/turma.tsv")):
        with arq.open(encoding="utf-8") as fh:
            for linha in csv.reader(fh, delimiter="\t"):
                if linha and linha[0].strip() == matricula:
                    return linha[1].strip() if len(linha) > 1 else None
    return None


def pontos_de(campo: str, valor: str) -> float | None:
    valor = valor.strip().lower()
    if campo in ("organizacao", "clareza"):
        return SIMNAO.get(valor)
    return PONTOS.get(valor)


def nivel_texto(campo: str, valor: str) -> str:
    valor = valor.strip().lower()
    if valor == "nao_observado":
        return "não observado"
    if campo in ("organizacao", "clareza"):
        return "sim" if valor == "sim" else "não"
    return valor


def brl(x: float) -> str:
    return f"{x:.2f}".replace(".", ",")


def _escapar(texto: str) -> str:
    """reportlab interpreta markup; texto livre precisa dos sinais escapados."""
    return texto.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


NEGRITO = re.compile(r"\*\*(.+?)\*\*")
CODIGO = re.compile(r"`([^`]+)`")


def _md(texto: str) -> str:
    """Converte o markdown inline do comentário no markup do reportlab.

    O comentário é escrito em Markdown — é o mesmo arquivo que o professor lê.
    Sem esta conversão o PDF entregue à aluna sai com `**` e crases à mostra.
    """
    texto = _escapar(texto)
    texto = CODIGO.sub(r'<font name="DejaVuMono">\1</font>', texto)
    texto = NEGRITO.sub(r"<b>\1</b>", texto)
    return texto


def estilos() -> dict[str, ParagraphStyle]:
    return {
        "titulo": ParagraphStyle("titulo", fontName="DejaVu-Bold", fontSize=13.5, leading=17, spaceAfter=1),
        "sub": ParagraphStyle("sub", fontName="DejaVu", fontSize=8.8, leading=11.5, textColor=CINZA),
        "secao": ParagraphStyle(
            "secao", fontName="DejaVu-Bold", fontSize=10.2, leading=13.5, spaceBefore=7, spaceAfter=4
        ),
        "corpo": ParagraphStyle(
            "corpo",
            fontName="DejaVu",
            fontSize=9.2,
            leading=13.2,
            alignment=TA_JUSTIFY,
            spaceAfter=4.5,
            # Sem isto, um parágrafo que cai no fim da página não aceita ser
            # partido e o reportlab aborta com LayoutError "too large".
            allowOrphans=1,
            allowWidows=1,
        ),
        "cel": ParagraphStyle("cel", fontName="DejaVu", fontSize=8.6, leading=11, alignment=TA_LEFT),
        "celB": ParagraphStyle("celB", fontName="DejaVu-Bold", fontSize=8.6, leading=11),
        "nota": ParagraphStyle("nota", fontName="DejaVu-Bold", fontSize=13, leading=16),
        "legenda": ParagraphStyle(
            "legenda", fontName="DejaVu", fontSize=7.6, leading=10.2, textColor=CINZA, spaceBefore=2.5
        ),
    }


def _quadros_tabela(fichas: dict[str, str]) -> tuple[list[list[Paragraph]], float]:
    st = estilos()
    linhas: list[list[Paragraph]] = [[
        Paragraph("Item", st["celB"]),
        Paragraph("Nível", st["celB"]),
        Paragraph("Pontos", st["celB"]),
    ]]
    total = 0.0
    for campo, rotulo in ROTULOS:
        valor = fichas.get(campo, "")
        pts = pontos_de(campo, valor)
        total += pts or 0.0
        linhas.append([
            Paragraph(rotulo, st["cel"]),
            Paragraph(nivel_texto(campo, valor), st["cel"]),
            Paragraph("" if pts is None else brl(pts), st["cel"]),
        ])
    linhas.append([
        Paragraph("<b>Total</b>", st["cel"]),
        Paragraph("", st["cel"]),
        Paragraph(f"<b>{brl(total)}</b>", st["cel"]),
    ])
    return linhas, total


def construir(
    fichas: dict[str, str],
    nome: str | None,
    comentario: list[str],
    titulo_curso: str,
    subtitulo: str,
    componente: str,
) -> list:
    st = estilos()
    fluxo: list = []

    fluxo.append(Paragraph(_escapar(titulo_curso), st["titulo"]))
    fluxo.append(Paragraph(subtitulo, st["sub"]))
    fluxo.append(Spacer(1, 5 * mm))

    ident = [
        [Paragraph("<b>Aluna</b>", st["cel"]), Paragraph(_escapar(nome or "(no cofre local)"), st["cel"])],
        [Paragraph("<b>Matrícula</b>", st["cel"]), Paragraph(fichas.get("matricula", ""), st["cel"])],
        [Paragraph("<b>Componente</b>", st["cel"]), Paragraph(componente, st["cel"])],
    ]
    t_ident = Table(ident, colWidths=[30 * mm, 166 * mm])
    t_ident.setStyle(
        TableStyle(
            [
                ("VALIGN", (0, 0), (-1, -1), "TOP"),
                ("TOPPADDING", (0, 0), (-1, -1), 1.5),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 1.5),
                ("LEFTPADDING", (0, 0), (-1, -1), 0),
            ]
        )
    )
    fluxo.append(t_ident)
    fluxo.append(Spacer(1, 5 * mm))

    fluxo.append(Paragraph("Parecer por item", st["secao"]))

    linhas, total = _quadros_tabela(fichas)
    t = Table(linhas, colWidths=[112 * mm, 42 * mm, 42 * mm], repeatRows=1)
    t.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, 0), FUNDO),
                ("LINEBELOW", (0, 0), (-1, 0), 0.6, colors.black),
                ("LINEBELOW", (0, 1), (-1, -2), 0.3, LINHA),
                ("LINEABOVE", (0, -1), (-1, -1), 0.6, colors.black),
                ("BACKGROUND", (0, -1), (-1, -1), FUNDO),
                ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                ("TOPPADDING", (0, 0), (-1, -1), 2.6),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 2.6),
                ("ALIGN", (1, 1), (-1, -1), "CENTER"),
            ]
        )
    )
    fluxo.append(t)
    fluxo.append(Paragraph(LEGENDA, st["legenda"]))
    fluxo.append(Spacer(1, 3.5 * mm))

    fluxo.append(Paragraph(f"Nota final: {fichas.get('nota', '')}", st["nota"]))
    fluxo.append(Spacer(1, 4 * mm))

    fluxo.append(Paragraph("Comentário", st["secao"]))
    for par in comentario:
        fluxo.append(Paragraph(_md(par), st["corpo"]))

    # Manifestação em página própria: é o que a aluna preenche e assina.
    fluxo.append(PageBreak())
    fluxo.append(Paragraph("Manifestação da aluna", st["secao"]))
    fluxo.append(
        Paragraph(
            "Assinale uma das opções abaixo. Em caso de pedido de revisão, escreva o que "
            "deve ser revisto e a justificativa. A via assinada volta para o professor.",
            st["sub"],
        )
    )
    fluxo.append(Spacer(1, 6 * mm))

    caixa = "\u2610"
    man = Table(
        [
            [Paragraph(f"{caixa} &nbsp; Aceito a nota e o parecer.", st["cel"])],
            [Paragraph(f"{caixa} &nbsp; Solicito revisão.", st["cel"])],
            [Paragraph("<b>Justificativa:</b>", st["cel"])],
        ],
        colWidths=[196 * mm],
        rowHeights=[11 * mm, 11 * mm, 9 * mm],
    )
    man.setStyle(
        TableStyle(
            [
                ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                ("LEFTPADDING", (0, 0), (-1, -1), 0),
                ("BOTTOMPADDING", (0, 2), (-1, 2), 0),
            ]
        )
    )
    fluxo.append(man)
    fluxo.append(Spacer(1, 1 * mm))

    for _ in range(16):
        linha_branco = Table([[""]], colWidths=[196 * mm], rowHeights=[9.5 * mm])
        linha_branco.setStyle(TableStyle([("LINEBELOW", (0, 0), (-1, -1), 0.4, LINHA)]))
        fluxo.append(linha_branco)

    fluxo.append(Spacer(1, 16 * mm))
    assin = Table(
        [
            [Paragraph("_______________________________", st["cel"]),
             Paragraph("_______________________________", st["cel"])],
            [Paragraph("Assinatura da aluna", st["sub"]), Paragraph("Data", st["sub"])],
        ],
        colWidths=[120 * mm, 76 * mm],
    )
    assin.setStyle(
        TableStyle(
            [
                ("TOPPADDING", (0, 0), (-1, -1), 0),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 0),
                ("LEFTPADDING", (0, 0), (-1, -1), 0),
                ("VALIGN", (0, 0), (-1, -1), "BOTTOM"),
            ]
        )
    )
    fluxo.append(KeepTogether(assin))

    return fluxo


def _paginar(fluxo: list, largura: float, altura: float) -> list:
    """Insere PageBreak onde o fluxo não couber na página.

    O paginador do reportlab 5.1 aborta com LayoutError "too large on page N"
    quando um fluxo passa da primeira página deste documento (frame único, com
    desenho no rodapé): depois do FrameBreak gerado ele repete a tentativa no
    mesmo frame. Medir aqui e quebrar explicitamente evita esse caminho, e
    nenhum parágrafo fica partido entre páginas.
    """
    saida: list = []
    usado = 0.0
    for item in fluxo:
        if isinstance(item, (PageBreak, CondPageBreak)):
            saida.append(PageBreak())
            usado = 0.0
            continue
        antes = item.getSpaceBefore() if hasattr(item, "getSpaceBefore") else 0
        depois = item.getSpaceAfter() if hasattr(item, "getSpaceAfter") else 0
        try:
            _, altura_item = item.wrap(largura, altura)
        except Exception:
            altura_item = 0
        if saida and usado + antes + altura_item + depois > altura:
            saida.append(PageBreak())
            usado = 0.0
            antes = 0
        saida.append(item)
        usado += antes + altura_item + depois
    return saida


def _novo_doc(saida, titulo: str, total_paginas: int | None, rodape: str) -> BaseDocTemplate:
    doc = BaseDocTemplate(
        saida,
        pagesize=A4,
        leftMargin=17 * mm,
        rightMargin=17 * mm,
        topMargin=16 * mm,
        bottomMargin=17 * mm,
        title=titulo,
        author="IPRJ/UERJ",
    )
    frame = Frame(doc.leftMargin, doc.bottomMargin, doc.width, doc.height, id="f")

    def pagina(canv, _doc) -> None:
        canv.saveState()
        canv.setFont("DejaVu", 7.6)
        canv.setFillColor(CINZA)
        canv.drawString(17 * mm, 10 * mm, rodape)
        if total_paginas:
            canv.drawRightString(
                A4[0] - 17 * mm, 10 * mm, f"página {canv.getPageNumber()} de {total_paginas}"
            )
        canv.restoreState()

    doc.addPageTemplates([PageTemplate(id="p", frames=[frame], onPage=pagina)])
    return doc


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Parecer de correção em PDF.")
    ap.add_argument("--matricula", required=True)
    ap.add_argument("--capitulo", default="0")
    ap.add_argument("--semestre", default="2026-2")
    ap.add_argument("--comentario", required=True, help="arquivo markdown com o comentário")
    ap.add_argument("--saida", required=True)
    ap.add_argument("--curso", default="Cálculo Vetorial: Exploração Espacial")
    ap.add_argument("--data", default="30/11/2026")
    ap.add_argument("--componente", default="IPRJ01-11870")
    args = ap.parse_args(argv)

    _fonte()

    ficha_path = (
        COFRE / args.semestre / "calculo-vetorial"
        / "fichas" / f"{args.matricula}.md"
    )
    if not ficha_path.is_file():
        sys.exit(f"ficha não encontrada no cofre: {ficha_path}")
    fichas = ler_ficha(ficha_path)

    texto = Path(args.comentario).read_text(encoding="utf-8")
    partes = [p.strip().replace("\n", " ") for p in texto.split("\n\n") if p.strip()]
    partes = [p for p in partes if not p.startswith("#")]

    titulo_curso = f"{args.curso}: avaliação do capítulo {args.capitulo}"
    subtitulo = f"{args.semestre} &nbsp;·&nbsp; {args.data}"
    rodape = f"Cálculo Vetorial, capítulo {args.capitulo} · matrícula {args.matricula}"

    fluxo = construir(fichas, ler_nome(args.matricula), partes, titulo_curso, subtitulo, args.componente)
    largura = A4[0] - 34 * mm
    altura = A4[1] - 33 * mm
    fluxo = _paginar(fluxo, largura, altura)

    # primeira passagem só para descobrir o total de páginas
    doc = _novo_doc(io.BytesIO(), titulo_curso, None, rodape)
    doc.build(list(fluxo))
    total = doc.page

    _novo_doc(args.saida, f"Parecer {args.matricula} capitulo {args.capitulo}", total, rodape).build(
        list(fluxo)
    )
    print(f"gerado: {args.saida} ({total} páginas)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
