"""Fuentes LaTeX y compilación real de los informes; solo Python estándar."""
import json
import os
import re
import shutil
import subprocess
import tempfile
from pathlib import Path


PREAMBLE = r"""\documentclass[11pt,letterpaper]{article}
\usepackage[T1]{fontenc}
\usepackage[utf8]{inputenc}
\usepackage[spanish,es-nodecimaldot]{babel}
\usepackage{lmodern}
\usepackage[letterpaper,margin=19mm,top=19mm,bottom=18mm]{geometry}
\usepackage{amsmath,amssymb,graphicx,array,tabularx,booktabs}
\usepackage[table]{xcolor}
\usepackage{microtype,fancyhdr}
\usepackage{xurl}
\usepackage[hidelinks]{hyperref}
\definecolor{Ink}{HTML}{284F6B}
\definecolor{Pale}{HTML}{F1F4F7}
\setlength{\parindent}{0pt}
\setlength{\parskip}{5.5pt}
\setlength{\emergencystretch}{2em}
\renewcommand{\arraystretch}{1.14}
\setlength{\tabcolsep}{5pt}
\pagestyle{fancy}
\fancyhf{}
\fancyfoot[L]{\footnotesize UTEM -- Herramientas de Ciencias de Datos}
\fancyfoot[R]{\footnotesize\thepage}
\renewcommand{\headrulewidth}{0pt}
\renewcommand{\footrulewidth}{0.3pt}
\setlength{\headheight}{14pt}
\hypersetup{pageanchor=false}
\begin{document}
\input{portada}
\setcounter{page}{1}
\hypersetup{pageanchor=true}
\input{contenido}
\clearpage
\input{referencias}
\end{document}
"""


def tex_escape(value):
    conversions = {
        "\\": r"\textbackslash{}", "{": r"\{", "}": r"\}",
        "$": r"\$", "&": r"\&", "#": r"\#", "%": r"\%",
        "_": r"\_", "~": r"\textasciitilde{}", "^": r"\textasciicircum{}",
        "<": r"\textless{}", ">": r"\textgreater{}",
        "²": r"\textsuperscript{2}", "≥": r"\(\geq\)", "≤": r"\(\leq\)",
        "−": "-", "–": "-", "—": "-", "\u00a0": " ",
    }
    return "".join(conversions.get(c, c) for c in str(value))


def prose(value):
    """Escapa el texto y permite que las URL se partan entre líneas."""
    result = []
    offset = 0
    for match in re.finditer(r"https?://[^\s]+", str(value)):
        result.append(tex_escape(str(value)[offset:match.start()]))
        url = match.group(0)
        trimmed = url.rstrip(".,;")
        result.append(r"\url{" + trimmed + "}" + tex_escape(url[len(trimmed):]))
        offset = match.end()
    result.append(tex_escape(str(value)[offset:]))
    return "".join(result)


def paragraph(value):
    # La notación del desarrollo matemático se compone como fórmulas LaTeX.
    if value.startswith("La tangente hiperbólica aporta"):
        return r"""La tangente hiperbólica aporta no linealidad y entradas centradas;
su derivada es \(1-a_j^2\). La función sigmoide
\(\sigma(z)=1/(1+\exp(-z))\) transforma el logit en un valor entre 0 y 1,
sin demostrar calibración probabilística. La decisión se fija en
\(p\geq 0.5\) para ambos modelos.
"""
    if value.startswith("Calculamos media y desviación estándar poblacional"):
        return r"""Calculamos la media y la desviación estándar poblacional únicamente
en entrenamiento. Aplicamos a las tres particiones la transformación
\[
\widetilde{x}_k=\frac{x_k-\mu_{k,\mathrm{train}}}{s_{k,\mathrm{train}}}.
\]
Validación y test no reajustan esos parámetros. Una variable constante usaría
escala 1 y quedaría registrada; en esta ejecución no fue necesario.
Se verifican IDs disjuntos y cobertura de todas las filas.
"""
    if value.startswith("La red seleccionada tiene arquitectura"):
        return r"""La red seleccionada tiene arquitectura \(4\!-\!8\!-\!1\): 32 pesos y
8 sesgos en la capa oculta, más 8 pesos y un sesgo de salida; en total,
49 parámetros. Para una entrada \(x\in\mathbb{R}^{4}\), se calcula:
\[
\begin{aligned}
z_j^{(1)}&=\sum_{k=1}^{4}w_{jk}^{(1)}x_k+b_j^{(1)},
& a_j&=\tanh(z_j^{(1)}),\\
z^{(2)}&=\sum_{j=1}^{8}v_j a_j+b^{(2)},
& p&=\sigma(z^{(2)}).
\end{aligned}
\]
"""
    if value.startswith("Utilizamos BCE desde el logit:"):
        return r"""La entropía cruzada binaria se evalúa de manera estable a partir
del logit \(z\):
\[
\ell(z,y)=\max(z,0)-yz+\log\!\left(1+\exp(-|z|)\right).
\]
Esta forma evita \(\log(0)\) y exponenciales de magnitud positiva extrema.
La sigmoide también utiliza dos ramas para evitar desbordamiento. La pérdida
media del lote no es la proporción de aciertos.
"""
    if value.startswith("En salida, delta2=p-y."):
        return r"""Aplicando la regla de la cadena, los errores de salida y
de la capa oculta son:
\[
\delta^{(2)}=p-y,\qquad
\delta_j^{(1)}=\delta^{(2)}v_j(1-a_j^2).
\]
Los gradientes para una observación son:
\[
\begin{aligned}
\frac{\partial\ell}{\partial v_j}&=\delta^{(2)}a_j,
&\frac{\partial\ell}{\partial b^{(2)}}&=\delta^{(2)},\\
\frac{\partial\ell}{\partial w_{jk}^{(1)}}&=\delta_j^{(1)}x_k,
&\frac{\partial\ell}{\partial b_j^{(1)}}&=\delta_j^{(1)}.
\end{aligned}
\]
Se promedian por el tamaño real del mini-lote. Primero se calculan todos los
gradientes con los pesos anteriores y después se actualizan simultáneamente:
\[
\theta\leftarrow\theta-\eta\nabla_\theta L.
\]
"""
    if value.startswith("La matriz usa filas reales y columnas predichas"):
        return r"""La matriz usa filas reales y columnas predichas, en orden 0/1.
Las métricas se definen como:
\[
\begin{aligned}
\mathrm{Accuracy}&=\frac{TP+TN}{N},
&\mathrm{Precision}&=\frac{TP}{TP+FP},\\
\mathrm{Recall}&=\frac{TP}{TP+FN},
&F_1&=\frac{2TP}{2TP+FP+FN}.
\end{aligned}
\]
Si un denominador es cero se informa 0 y se registra una advertencia.
La línea base mayoritaria tiene \(F_1=0\) para la clase positiva 1.
"""
    return prose(value) + "\n\n"


def table_tex(block):
    count = len(block["headers"])
    weights = block.get("widths") or [1] * count
    factors = [value / sum(weights) * count for value in weights]
    columns = "".join(
        r">{\hsize=" + f"{factor:.6f}" + r"\hsize\linewidth=\hsize\raggedright\arraybackslash}X"
        for factor in factors)
    lines = [r"\begingroup\fontsize{9.1}{11.2}\selectfont",
             r"\begin{tabularx}{\linewidth}{@{}" + columns + r"@{}}",
             r"\rowcolor{Ink}"]
    lines.append(" & ".join(r"\textcolor{white}{\textbf{" + prose(v) + "}}" for v in block["headers"]) + r" \\")
    for i, row in enumerate(block["rows"]):
        if i % 2 == 0:
            lines.append(r"\rowcolor{Pale}")
        lines.append(" & ".join(prose(v) for v in row) + r" \\")
    lines.extend([r"\end{tabularx}", r"\endgroup\par\medskip"])
    return "\n".join(lines) + "\n"


def write_project(root, filename, title, subtitle, sections, team):
    root = Path(root)
    project = root / "informes/latex"
    project.mkdir(parents=True, exist_ok=True)
    authors = team["integrantes"]
    subject = team.get("asignatura", "Herramientas de Ciencias de Datos 491")
    cover = [
        r"\begin{titlepage}\thispagestyle{empty}\raggedright",
        r"{\large UNIVERSIDAD TECNOLÓGICA METROPOLITANA\par}",
        r"\vspace{0.4cm}{\large " + tex_escape(subject) + r"\par}",
        r"\vspace{2.1cm}{\Huge\bfseries " + tex_escape(title) + r"\par}",
        r"\vspace{0.7cm}{\Large " + tex_escape(subtitle) + r"\par}",
        r"\vspace{1.8cm}\textbf{Integrantes}\par",
        *(tex_escape(author) + r"\par" for author in authors),
        r"\vspace{0.8cm}\textbf{Profesor}\par Dr. Ing. Michael Miranda Sandoval\par",
        r"\vfill 30 de noviembre de 2026\par",
        r"\medskip Repositorio: \url{" + team["repositorio"] + r"}\par",
        r"\medskip Fuentes editables en \LaTeX{} y evidencias incluidas.\par",
        r"\end{titlepage}",
    ]
    body, bibliography = [], []
    image_dir = project / "images"
    for index, section in enumerate(sections):
        target = bibliography if section["title"] == "Referencias" else body
        if target and target is body:
            target.append(r"\clearpage")
        target.append(r"\section*{" + tex_escape(section["title"]) + "}\n")
        for block in section["blocks"]:
            if block["type"] == "p":
                target.append(paragraph(block["text"]))
            elif block["type"] == "table":
                target.append(table_tex(block))
            elif block["type"] == "image":
                image_dir.mkdir(exist_ok=True)
                image_name = Path(block["path"]).name
                shutil.copy2(root / block["path"], image_dir / image_name)
                width = min(float(block["width"]) * 2.54, 17.2)
                height = float(block["height"]) * 2.54
                target.append(
                    r"\begin{center}\includegraphics[width=" + f"{width:.2f}" +
                    r"cm,height=" + f"{height:.2f}" + r"cm,keepaspectratio]{images/" +
                    image_name + r"}\end{center}" + "\n")
    metadata = (r"\hypersetup{pdftitle={" + tex_escape(title) + r"},pdfauthor={" +
                tex_escape(" y ".join(authors)) + r"},pdfsubject={" + tex_escape(subject) + "}}\n")
    main = PREAMBLE.replace(r"\begin{document}", metadata + r"\begin{document}")
    for name, content in [("main.tex", main), ("portada.tex", "\n".join(cover)),
                          ("contenido.tex", "\n".join(body)), ("referencias.tex", "\n".join(bibliography))]:
        (project / name).write_text(content + "\n", encoding="utf-8", newline="\n")
    guide = (
        "# Informe en LaTeX\n\n"
        "Archivo principal: main.tex. Portada: portada.tex. Texto y tablas: contenido.tex. "
        "Referencias: referencias.tex. Las imágenes necesarias se incluyen en images/ cuando corresponda.\n\n"
        "Puedes abrir esta carpeta en el editor LaTeX de Codex o subir solo su contenido a Overleaf "
        "y seleccionar main.tex como documento principal.\n\n"
        "Para compilar localmente, desde esta carpeta: tectonic main.tex. "
        "También admite pdflatex (dos ejecuciones). El primer uso de Tectonic puede necesitar "
        "Internet para obtener paquetes. No necesita Python para editar o compilar estos .tex.\n\n"
        "Para regenerar desde los datos del trabajo, ejecuta build/documentos.py en la carpeta "
        "de esta parte. Esto reemplaza los .tex; los cambios permanentes de contenido se hacen "
        "en ese generador. Si editas los .tex a mano, compila main.tex directamente.\n\n"
        "El PDF final de la entrega se encuentra un nivel arriba: " + filename + ".\n"
    )
    (project / "README.md").write_text(guide, encoding="utf-8")
    return project


def compile_project(project, destination, offline=False):
    project, destination = Path(project), Path(destination)
    engine = next((shutil.which(name) for name in ("tectonic", "pdflatex", "xelatex") if shutil.which(name)), None)
    if not engine:
        raise RuntimeError(
            "Se generaron las fuentes LaTeX, pero falta un compilador en PATH. "
            "Abre informes/latex/main.tex en el editor LaTeX de Codex, "
            "usa Overleaf o instala Tectonic/MiKTeX para regenerar el PDF localmente.")
    logs = []
    started_command = []
    evidence = project.parents[1] / "evidencias"
    evidence.mkdir(exist_ok=True)
    environment = os.environ.copy()
    cache = project.parents[1] / "build/qa/tectonic-cache"
    cache.mkdir(parents=True, exist_ok=True)
    environment.setdefault("TECTONIC_CACHE_DIR", str(cache))
    with tempfile.TemporaryDirectory(prefix="latex_", dir=project.parent) as temporary:
        if "tectonic" in Path(engine).name.lower():
            commands = [[engine, "--untrusted", "--keep-logs", "--outdir", temporary, "main.tex"]]
            if offline:
                commands[0].insert(1, "--only-cached")
        else:
            commands = [[engine, "-interaction=nonstopmode", "-halt-on-error", "-file-line-error",
                         "-output-directory=" + temporary, "main.tex"]] * 2
        for command in commands:
            started_command = command
            run = subprocess.run(command, cwd=project, capture_output=True, text=True,
                                 encoding="utf-8", errors="replace", env=environment, timeout=180)
            logs.append(run.stdout + run.stderr)
            (evidence / "latex_terminal.txt").write_text("\n".join(logs), encoding="utf-8")
            if run.returncode:
                raise RuntimeError("La compilación LaTeX falló. Revisa evidencias/latex_terminal.txt.\n" + logs[-1])
        pdf = Path(temporary) / "main.pdf"
        if not pdf.is_file() or not pdf.read_bytes().startswith(b"%PDF"):
            raise RuntimeError("El compilador no produjo un PDF válido")
        shutil.copy2(pdf, destination)
    result = {"passed": True, "engine": Path(engine).name, "source": "informes/latex/main.tex",
              "pdf": destination.name, "method": "Compilación real desde fuentes LaTeX"}
    (evidence / "latex_compilacion.json").write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    (evidence / "latex_estado.json").write_text(json.dumps({
        **result, "sources_ready": True, "pdf_compiled_from_latex": True, "status": "compilado"
    }, ensure_ascii=False, indent=2), encoding="utf-8")
    return result
