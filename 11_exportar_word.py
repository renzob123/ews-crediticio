"""
Tesis EWS Crediticio - v2 (Tesis_v2)
Script 11: Exportar los borradores a Word

Junta los borradores de docs/ en un solo documento Word (docs/word/tesis_borrador.docx):
resumen y abstract, capítulos 1 a 6 y anexo, con índice, figuras de resultados/ y tablas.

Convenciones del Markdown que entiende (las que usan los capítulos):
  - # / ## / ### / ####  -> título de capítulo (en página nueva) / sección / subsección
  - párrafos, listas con "-" (dos niveles) y numeradas "1.", tablas con "|", "---" se ignora
  - **negrita**, *cursiva*, `código`, [texto](url) -> texto
  - ![alt](ruta) -> imagen; un párrafo "**Figura X.** ... (`figN_nombre`)" inserta antes la
    imagen resultados/graficos/figN_nombre.png
  - $$ ... $$ -> fórmula como texto (ver FORMULAS)
  - las marcas [CITA ...] y [verificar ...] quedan resaltadas en amarillo para encontrarlas
  - las notas de borrador (líneas que empiezan con ">") se omiten, salvo con --con-notas
  - lo que sigue a una línea "<!-- fin-word" no se exporta

Formato: A4, márgenes de 2,5 cm, Times New Roman 12, interlineado 1,5. Ajustar FORMATO a las
normas de la facultad. El índice se actualiza al abrir el archivo en Word (o con F9).

Uso:  python 11_exportar_word.py [--con-notas] [--salida RUTA]
Requiere python-docx.
"""
import argparse
import re
from pathlib import Path

from docx import Document
from docx.enum.section import WD_ORIENT, WD_SECTION
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK, WD_COLOR_INDEX
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

RAIZ = Path(__file__).resolve().parent
DOCS = RAIZ / "docs"
GRAFICOS = RAIZ / "resultados" / "graficos"
ARCHIVOS = ["resumen_abstract.md", "capitulo1_introduccion.md", "capitulo2_marco_teorico.md",
            "capitulo3_contexto.md", "capitulo4_metodologia.md", "capitulo5_resultados.md",
            "capitulo6_conclusiones.md", "bibliografia.md", "capitulo5_anexo.md"]
FORMATO = {"fuente": "Times New Roman", "cuerpo": 12, "tabla": 9, "interlineado": 1.5, "margen_cm": 2.5}
FORMULAS = {  # LaTeX -> texto; agregar acá si se suman fórmulas
    r"\log\frac{P(y=1\mid x)}{1-P(y=1\mid x)} = \beta_0 + \beta_1 x_1 + \dots + \beta_k x_k":
        "log [ P(y=1 | x) / (1 − P(y=1 | x)) ] = β₀ + β₁x₁ + … + βₖxₖ",
}
MARCA_CITA = re.compile(r"\[(?:CITA|verificar)[^\]]*\]")
ENLACE = re.compile(r"\[([^\]]+)\]\([^)]+\)")
ANCHA = 9  # tablas con esta cantidad de columnas o más van en página apaisada
FIG_REF = re.compile(r"^\*\*Figura [^*]+\*\*.*\(`(fig\w+)`\)")


def estilos(doc: Document) -> None:
    f = FORMATO
    for s in doc.sections:
        s.page_width, s.page_height = Cm(21), Cm(29.7)
        s.left_margin = s.right_margin = s.top_margin = s.bottom_margin = Cm(f["margen_cm"])
    normal = doc.styles["Normal"]
    normal.font.name, normal.font.size = f["fuente"], Pt(f["cuerpo"])
    normal.element.rPr.rFonts.set(qn("w:eastAsia"), f["fuente"])
    normal.paragraph_format.line_spacing = f["interlineado"]
    normal.paragraph_format.space_after = Pt(6)
    for nivel, tam in [(1, 18), (2, 14), (3, 12), (4, 12)]:
        h = doc.styles[f"Heading {nivel}"]
        h.font.name, h.font.size, h.font.bold = f["fuente"], Pt(tam), True
        h.font.italic = nivel == 4
        h.font.color.rgb = RGBColor(0, 0, 0)
        rfonts = h.element.rPr.find(qn("w:rFonts"))
        for att in ("w:asciiTheme", "w:hAnsiTheme", "w:eastAsiaTheme", "w:cstheme"):
            if rfonts is not None and rfonts.get(qn(att)) is not None:
                del rfonts.attrib[qn(att)]
        h.paragraph_format.space_before = Pt(18 if nivel <= 2 else 12)
        h.paragraph_format.space_after = Pt(6)
        h.paragraph_format.keep_with_next = True


def campo(parrafo, instruccion: str) -> None:
    """Inserta un campo de Word (índice, número de página)."""
    run = parrafo.add_run()
    for tipo, texto in [("begin", None), (None, instruccion), ("separate", None), ("end", None)]:
        if tipo:
            el = OxmlElement("w:fldChar")
            el.set(qn("w:fldCharType"), tipo)
            if tipo == "begin":
                el.set(qn("w:dirty"), "true")
        else:
            el = OxmlElement("w:instrText")
            el.set(qn("xml:space"), "preserve")
            el.text = texto
        run._r.append(el)


def texto_inline(parrafo, texto: str, negrita=False, cursiva=False) -> None:
    """Markdown en línea -> runs de Word. Recorre el texto con marcas de apertura y cierre,
    así admite cursiva dentro de negrita (**... *t* ...**)."""
    b, it, buf, i = negrita, cursiva, [], 0

    def volcar():
        if buf:
            run = parrafo.add_run("".join(buf))
            run.bold, run.italic = b or None, it or None
            buf.clear()

    while i < len(texto):
        resto = texto[i:]
        marca = MARCA_CITA.match(resto)
        enlace = ENLACE.match(resto)
        if marca:
            volcar()
            run = parrafo.add_run(marca.group(0).replace("*", ""))
            run.bold = True
            run.font.highlight_color = WD_COLOR_INDEX.YELLOW
            i += marca.end()
        elif resto.startswith("`") and "`" in resto[1:]:
            volcar()
            fin = resto.index("`", 1)
            run = parrafo.add_run(resto[1:fin])
            run.font.name = "Consolas"
            run.font.size = Pt(FORMATO["cuerpo"] - 2)
            run.bold = b or None
            i += fin + 1
        elif enlace:
            buf.append(enlace.group(1))
            i += enlace.end()
        elif resto.startswith("***"):
            volcar()
            b, it = not b, not it
            i += 3
        elif resto.startswith("**"):
            volcar()
            b = not b
            i += 2
        elif resto.startswith("*") and (
                (not it and len(resto) > 1 and not resto[1].isspace()) or
                (it and i > 0 and not texto[i - 1].isspace())):
            volcar()
            it = not it
            i += 1
        else:
            buf.append(texto[i])
            i += 1
    volcar()


def imagen(doc: Document, ruta: Path) -> None:
    if not ruta.exists():
        p = doc.add_paragraph()
        texto_inline(p, f"[verificar: falta la imagen {ruta.name}]")
        return
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.keep_with_next = True
    p.add_run().add_picture(str(ruta), width=Cm(15.5))


def tabla(doc: Document, filas: list[str], leyenda: str | None = None, sigue_ancha: bool = False) -> None:
    celdas = [[c.strip() for c in f.strip().strip("|").split("|")] for f in filas
              if not re.fullmatch(r"\|?\s*:?-{3,}.*", f.strip())]
    ncol = max(len(c) for c in celdas)
    apaisada = ncol >= ANCHA
    if apaisada and doc.sections[-1].orientation != WD_ORIENT.LANDSCAPE:
        orientacion(doc, WD_ORIENT.LANDSCAPE)
    if leyenda:
        p = doc.add_paragraph()
        p.paragraph_format.keep_with_next = True
        texto_inline(p, leyenda)
    t = doc.add_table(rows=len(celdas), cols=ncol)
    t.style = "Table Grid"
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    for i, fila in enumerate(celdas):
        for j in range(ncol):
            cel = t.cell(i, j)
            p = cel.paragraphs[0]
            p.paragraph_format.line_spacing = 1.0
            p.paragraph_format.space_after = Pt(0)
            texto = fila[j] if j < len(fila) else ""
            for k, trozo in enumerate(texto.split("<br>")):
                if k:
                    p.add_run().add_break()
                texto_inline(p, trozo, negrita=(i == 0))
            for run in p.runs:
                run.font.size = Pt(FORMATO["tabla"])
            if i == 0:
                sombra = OxmlElement("w:shd")
                sombra.set(qn("w:val"), "clear")
                sombra.set(qn("w:fill"), "E7E6E6")
                cel._tc.get_or_add_tcPr().append(sombra)
    if not apaisada:                          # en páginas apaisadas el salto de sección ya separa
        doc.add_paragraph().paragraph_format.space_after = Pt(0)
    if apaisada and not sigue_ancha:          # si la próxima tabla también es ancha, sigue apaisada
        orientacion(doc, WD_ORIENT.PORTRAIT)


def orientacion(doc: Document, orient) -> None:
    """Abre una sección nueva con la orientación pedida (para tablas anchas)."""
    sec = doc.add_section(WD_SECTION.NEW_PAGE)
    sec.orientation = orient
    ancho, alto = (Cm(29.7), Cm(21)) if orient == WD_ORIENT.LANDSCAPE else (Cm(21), Cm(29.7))
    sec.page_width, sec.page_height = ancho, alto


def lista(doc: Document, linea: str) -> None:
    sangria = len(linea) - len(linea.lstrip())
    contenido = linea.strip()
    nivel = 1 if sangria >= 2 else 0
    num = re.match(r"(\d+)\.\s+(.*)", contenido)
    p = doc.add_paragraph()
    pf = p.paragraph_format
    pf.left_indent = Cm(1.0 + 0.8 * nivel)
    pf.first_line_indent = Cm(-0.6)
    pf.space_after = Pt(3)
    if num:
        p.add_run(f"{num.group(1)}.\t")
        texto_inline(p, num.group(2))
    else:
        p.add_run(("•" if nivel == 0 else "–") + "\t")
        texto_inline(p, contenido[2:])
    pf.tab_stops.add_tab_stop(pf.left_indent)


def convertir(doc: Document, md: str, con_notas: bool, primero: bool) -> None:
    lineas = md.split("<!-- fin-word")[0].splitlines()
    i, parrafo, leyenda = 0, [], []

    def soltar_leyenda():
        while leyenda:
            texto_inline(doc.add_paragraph(), leyenda.pop(0))

    def cerrar_parrafo():
        if parrafo:
            texto = " ".join(s.strip() for s in parrafo)
            if texto.startswith("**Tabla"):        # se escribe junto con la tabla que sigue
                leyenda.append(texto)
                parrafo.clear()
                return
            soltar_leyenda()
            m = FIG_REF.match(texto)
            if m:
                imagen(doc, GRAFICOS / f"{m.group(1)}.png")
            p = doc.add_paragraph()
            if texto.startswith("*Figura") or m:
                p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            if m:
                texto = texto.replace(f" (`{m.group(1)}`)", "")
            texto_inline(p, texto)
            parrafo.clear()

    while i < len(lineas):
        linea = lineas[i]
        s = linea.strip()
        if not s or s == "---":
            cerrar_parrafo()
        elif s.startswith(">"):
            cerrar_parrafo()
            if con_notas:
                p = doc.add_paragraph()
                texto_inline(p, s.lstrip("> "), cursiva=True)
        elif s.startswith("#"):
            cerrar_parrafo()
            nivel = len(s) - len(s.lstrip("#"))
            titulo = re.sub(r"\s*\(borrador\)\s*$", "", s[nivel:].strip())
            if nivel == 1 and not primero:
                doc.add_paragraph().add_run().add_break(WD_BREAK.PAGE)
            primero = False
            h = doc.add_heading(level=min(nivel, 4))
            texto_inline(h, titulo)
        elif s.startswith("$$"):
            cerrar_parrafo()
            j = i + 1
            while j < len(lineas) and not lineas[j].strip().startswith("$$"):
                j += 1
            latex = " ".join(l.strip() for l in lineas[i + 1:j])
            p = doc.add_paragraph(FORMULAS.get(latex, latex))
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            i = j
        elif s.startswith("|"):
            cerrar_parrafo()
            j = i
            while j < len(lineas) and lineas[j].strip().startswith("|"):
                j += 1
            k = j                                 # mira el bloque siguiente: ¿otra tabla ancha?
            while k < len(lineas) and (not lineas[k].strip() or lineas[k].startswith("**Tabla")):
                k += 1
            sigue = k < len(lineas) and lineas[k].count("|") - 1 >= ANCHA
            tabla(doc, lineas[i:j], leyenda.pop() if leyenda else None, sigue)
            soltar_leyenda()
            i = j - 1
        elif s.startswith("!["):
            cerrar_parrafo()
            ruta = (DOCS / re.search(r"\(([^)]+)\)", s).group(1)).resolve()
            imagen(doc, ruta)
        elif re.match(r"^\s*(-|\*|\d+\.)\s+", linea) and not s.startswith("**") and not (
                s.startswith("*") and not s.startswith("* ")):
            cerrar_parrafo()
            lista(doc, linea)
        else:
            parrafo.append(linea)
        i += 1
    cerrar_parrafo()
    soltar_leyenda()


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--con-notas", action="store_true", help="incluir las notas de borrador")
    ap.add_argument("--salida", default=str(DOCS / "word" / "tesis_borrador.docx"))
    args = ap.parse_args()
    doc = Document()
    estilos(doc)

    portada = doc.add_paragraph()
    portada.alignment = WD_ALIGN_PARAGRAPH.CENTER
    portada.paragraph_format.space_before = Pt(200)
    r = portada.add_run("[Título de la tesis]")
    r.bold, r.font.size = True, Pt(20)
    sub = doc.add_paragraph()
    sub.alignment = WD_ALIGN_PARAGRAPH.CENTER
    sub.add_run("Borrador generado desde docs/ con 11_exportar_word.py").italic = True
    doc.add_paragraph().add_run().add_break(WD_BREAK.PAGE)
    indice = doc.add_paragraph()
    r = indice.add_run("Índice")
    r.bold, r.font.size = True, Pt(18)
    campo(doc.add_paragraph(), 'TOC \\o "1-2" \\h \\z \\u')
    doc.add_paragraph().add_run().add_break(WD_BREAK.PAGE)

    pie = doc.sections[0].footer.paragraphs[0]
    pie.alignment = WD_ALIGN_PARAGRAPH.CENTER
    campo(pie, "PAGE")

    for k, nombre in enumerate(ARCHIVOS):
        convertir(doc, (DOCS / nombre).read_text(encoding="utf-8"), args.con_notas, primero=(k == 0))

    settings = doc.settings.element
    upd = OxmlElement("w:updateFields")
    upd.set(qn("w:val"), "true")
    settings.append(upd)
    salida = Path(args.salida)
    salida.parent.mkdir(parents=True, exist_ok=True)
    doc.save(salida)
    print(f"Word escrito en {salida}")


if __name__ == "__main__":
    main()
