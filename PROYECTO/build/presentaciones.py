"""Regenera PPTX editables y PDF con Python y las plantillas incluidas.

Las plantillas conservan las formas y el gráfico nativo de PowerPoint.
zipfile/ElementTree actualizan texto, imagen, caché del gráfico y su Excel.
No requiere PowerPoint, LibreOffice, Node, una cuenta ni servicios externos.
"""
import io
import json
import posixpath
from copy import deepcopy
from pathlib import Path
from xml.etree import ElementTree as E
from xml.sax.saxutils import escape
from zipfile import ZIP_DEFLATED, ZipFile

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from openpyxl import Workbook
from PIL import Image
from reportlab.lib import colors
from reportlab.lib.styles import ParagraphStyle
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen import canvas
from reportlab.lib.utils import ImageReader
from reportlab.platypus import Paragraph

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "presentaciones"
NS = {"p": "http://schemas.openxmlformats.org/presentationml/2006/main",
      "a": "http://schemas.openxmlformats.org/drawingml/2006/main",
      "c": "http://schemas.openxmlformats.org/drawingml/2006/chart",
      "r": "http://schemas.openxmlformats.org/officeDocument/2006/relationships"}
for key, value in NS.items():
    E.register_namespace(key, value)
EMU = 9525
BLUE, ORANGE = "#284f6b", "#bf5a32"


def xml_bytes(root):
    return E.tostring(root, encoding="utf-8", xml_declaration=True)


def replace_text(shape, value):
    """Conserva propiedades de la forma y el primer estilo de párrafo/carácter."""
    body = shape.find("p:txBody", NS)
    if body is None:
        return
    paragraphs = body.findall("a:p", NS)
    paragraph = paragraphs[0] if paragraphs else E.SubElement(body, f"{{{NS['a']}}}p")
    run = paragraph.find("a:r", NS)
    props = run.find("a:rPr", NS) if run is not None else None
    for child in list(paragraph):
        if child.tag != f"{{{NS['a']}}}pPr":
            paragraph.remove(child)
    for extra in paragraphs[1:]:
        body.remove(extra)
    run = E.SubElement(paragraph, f"{{{NS['a']}}}r")
    if props is not None:
        run.append(deepcopy(props))
    E.SubElement(run, f"{{{NS['a']}}}t").text = str(value)


def patch_chart(files, chart):
    path = "ppt/slides/charts/chart1.xml"
    root = E.fromstring(files[path])
    count = len(chart["values"])
    for kind, column, values in [("str", "A", chart["categories"]), ("num", "B", chart["values"])]:
        ref = root.find(f".//c:ser/c:{'cat' if kind == 'str' else 'val'}/c:{kind}Ref", NS)
        ref.find("c:f", NS).text = f"'Datos'!${column}$2:${column}${count + 1}"
        cache = ref.find(f"c:{kind}Cache", NS)
        for child in list(cache):
            cache.remove(child)
        if kind == "num":
            E.SubElement(cache, f"{{{NS['c']}}}formatCode").text = "0.0000"
        E.SubElement(cache, f"{{{NS['c']}}}ptCount", {"val": str(count)})
        for i, value in enumerate(values):
            point = E.SubElement(cache, f"{{{NS['c']}}}pt", {"idx": str(i)})
            E.SubElement(point, f"{{{NS['c']}}}v").text = str(value)
    files[path] = xml_bytes(root)
    book = Workbook()
    sheet = book.active
    sheet.title = "Datos"
    sheet.append(["Modelo y semilla", "F1"])
    for category, value in zip(chart["categories"], chart["values"]):
        sheet.append([category, value])
    stream = io.BytesIO()
    book.save(stream)
    files["ppt/embeddings/chart_data_1.xlsx"] = stream.getvalue()


def patch_image(files, slide, number, image_path):
    relations = E.fromstring(files[f"ppt/slides/_rels/slide{number}.xml.rels"])
    picture = slide.find(".//p:pic", NS)
    relation_id = picture.find("p:blipFill/a:blip", NS).get(f"{{{NS['r']}}}embed")
    target = next(r.get("Target") for r in relations if r.get("Id") == relation_id)
    name = target.lstrip("/") if target.startswith("/") else posixpath.normpath(posixpath.join("ppt/slides", target))
    files[name] = (ROOT / image_path).read_bytes()
    with Image.open(ROOT / image_path) as image:
        width, height = image.size
    scale = min(1152 / width, 390 / height)
    width, height = width * scale, height * scale
    transform = picture.find("p:spPr/a:xfrm", NS)
    transform.find("a:off", NS).attrib.update(x=str(round((64 + (1152 - width) / 2) * EMU)), y=str(round((155 + (390 - height) / 2) * EMU)))
    transform.find("a:ext", NS).attrib.update(cx=str(round(width * EMU)), cy=str(round(height * EMU)))


def make_pptx(key, slides, destination):
    with ZipFile(OUT / "plantillas" / f"{key}.pptx") as archive:
        files = {name: archive.read(name) for name in archive.namelist()}
    for number, data in enumerate(slides, 1):
        path = f"ppt/slides/slide{number}.xml"
        slide = E.fromstring(files[path])
        shapes = [s for s in slide.findall(".//p:sp", NS) if s.findall(".//a:t", NS)]
        if number == 1:
            values = [data["subtitle"], data["title"], *data["items"]]
        elif "chart" in data:
            values = [data["title"], "F1 para clase 1", *data["items"], "UTEM · INFB6052", str(number)]
            patch_chart(files, data["chart"])
        elif "image" in data:
            values = [data["title"], *data["items"], "UTEM · INFB6052", str(number)]
            patch_image(files, slide, number, data["image"])
        else:
            values = [data["title"]]
            for i, item in enumerate(data["items"], 1):
                values.extend([f"{i:02d}", item])
            values.extend(["UTEM · INFB6052", str(number)])
        if len(shapes) != len(values):
            raise ValueError(f"Plantilla incompatible: {key}, diapositiva {number}")
        for shape, value in zip(shapes, values):
            replace_text(shape, value)
        files[path] = xml_bytes(slide)
        notes_path = f"ppt/notesSlides/notesSlide{number}.xml"
        notes = E.fromstring(files[notes_path])
        for shape in notes.findall(".//p:sp", NS):
            placeholder = shape.find("p:nvSpPr/p:nvPr/p:ph", NS)
            if placeholder is not None and placeholder.get("type") == "body":
                replace_text(shape, data["notes"])
        files[notes_path] = xml_bytes(notes)
    with ZipFile(destination, "w", ZIP_DEFLATED) as archive:
        for path, content in files.items():
            archive.writestr(path, content)


def make_pdf(slides, destination):
    fonts = Path(matplotlib.get_data_path()) / "fonts/ttf"
    pdfmetrics.registerFont(TTFont("Deck", str(fonts / "DejaVuSans.ttf")))
    pdfmetrics.registerFont(TTFont("DeckBold", str(fonts / "DejaVuSans-Bold.ttf")))
    pdf = canvas.Canvas(str(destination), pagesize=(960, 540))
    pdf.setTitle(slides[0]["title"])
    pdf.setAuthor("Equipo INFB6052")

    def box(value, x, y, width, height, size, color="#193044", bold=False):
        # Coordenadas de la plantilla 1280x720, origen superior izquierdo.
        for points in range(round(size * .75), 6, -1):
            style = ParagraphStyle("deck", fontName="DeckBold" if bold else "Deck", fontSize=points,
                                   leading=points * 1.18, textColor=colors.HexColor(color))
            paragraph = Paragraph(escape(value), style)
            _, used = paragraph.wrap(width * .75, height * .75)
            if used <= height * .75:
                paragraph.drawOn(pdf, x * .75, 540 - y * .75 - used)
                return
        raise ValueError(f"Texto demasiado largo para la diapositiva: {value[:80]}")

    for number, data in enumerate(slides, 1):
        if number == 1:
            pdf.setFillColor(colors.HexColor(BLUE))
            pdf.rect(0, 0, 960, 540, stroke=0, fill=1)
            box(data["subtitle"], 64, 62, 1152, 70, 25, "#ffffff")
            box(data["title"], 64, 185, 1152, 245, 52, "#ffffff", True)
            for i, item in enumerate(data["items"]):
                box(item, 64, 480 + 52 * i, 1152, 50, 24, "#ffffff")
        else:
            box(data["title"], 64, 46, 1152, 100, 39, bold=True)
            if "image" in data:
                pdf.drawImage(str(ROOT / data["image"]), 48, 131, width=864, height=292.5, preserveAspectRatio=True, anchor="c")
            elif "chart" in data:
                chart = data["chart"]
                fig, ax = plt.subplots(figsize=(11.5, 3.7))
                bars = ax.bar(chart["categories"], chart["values"], color=BLUE, width=.6)
                ax.bar_label(bars, labels=[f"{v:.4f}" for v in chart["values"]], padding=3, fontsize=10)
                ax.set(ylim=(0, 1.12), ylabel="F1 para clase 1")
                ax.tick_params(axis="x", labelsize=10)
                ax.spines[["top", "right"]].set_visible(False)
                fig.tight_layout()
                stream = io.BytesIO()
                fig.savefig(stream, format="png", dpi=160)
                plt.close(fig)
                stream.seek(0)
                pdf.drawImage(ImageReader(stream), 48, 131, width=864, height=292.5, preserveAspectRatio=True, anchor="c")
            if "image" in data or "chart" in data:
                for i, item in enumerate(data["items"]):
                    box(item, 64, 570 + 48 * i, 1152, 47, 25)
            else:
                for i, item in enumerate(data["items"], 1):
                    box(f"{i:02d}", 68, 175 + 110 * (i - 1), 80, 90, 26, ORANGE, True)
                    box(item, 158, 171 + 110 * (i - 1), 1030, 95, 31)
            box("UTEM · INFB6052", 64, 677, 600, 28, 14, "#637586")
            box(str(number), 1170, 677, 60, 28, 14, "#637586")
        pdf.showPage()
    pdf.save()


def main():
    decks = json.loads((OUT / "fuentes/diapositivas.json").read_text(encoding="utf-8"))
    for key, slides in decks.items():
        stem = {"ejercicios": "Presentacion_ejercicios", "anteproyecto": "Presentacion_anteproyecto_botilleria"}[key]
        make_pptx(key, decks[key], OUT / (stem + ".pptx"))
        make_pdf(decks[key], OUT / (stem + ".pdf"))
        print(f"{stem}: {len(decks[key])} diapositivas, PPTX y PDF generados")


if __name__ == "__main__":
    main()
