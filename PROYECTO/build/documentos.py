"""Contenido editable y generador de informes LaTeX. Los datos se leen de resultados reales."""
import argparse
import json
from pathlib import Path
from latex_report import write_project, compile_project

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/"informes"
REFS=['[1] Miranda Sandoval, M. (2026). Primera Prueba y Anteproyecto. INFB6052 Herramientas para Ciencia de Datos. Universidad Tecnológica Metropolitana. Guía facilitada por el estudiante.', '[2] Lohweg, V. (2012). Banknote Authentication [conjunto de datos]. UCI Machine Learning Repository. DOI: 10.24432/C55P57. https://archive.ics.uci.edu/dataset/267/banknote+authentication. Licencia CC BY 4.0. Consulta: 30 de noviembre de 2026.', '[3] scikit-learn. MLPClassifier y modelos de redes neuronales supervisadas. https://scikit-learn.org/stable/modules/generated/sklearn.neural_network.MLPClassifier.html. Consulta: 30 de noviembre de 2026.', '[4] Python Software Foundation. sqlite3. https://docs.python.org/3/library/sqlite3.html. Consulta: 30 de noviembre de 2026.', '[5] Microsoft. Introduction to Azure Data Factory. https://learn.microsoft.com/en-us/azure/data-factory/introduction. Consulta: 30 de noviembre de 2026.', '[6] Microsoft. Azure SQL Database overview. https://learn.microsoft.com/en-us/azure/azure-sql/database/sql-database-paas-overview. Consulta: 30 de noviembre de 2026.', '[7] Microsoft. Power BI overview y guía de licenciamiento. https://learn.microsoft.com/en-us/power-bi/fundamentals/power-bi-overview y https://learn.microsoft.com/en-us/power-bi/enterprise/service-admin-licensing-organization. Consulta: 30 de noviembre de 2026.', '[8] Chen, D. (2015). Online Retail [conjunto de datos]. UCI Machine Learning Repository. DOI: 10.24432/C5BW33. https://archive.ics.uci.edu/dataset/352/online+retail. Licencia CC BY 4.0. Consulta: 30 de noviembre de 2026.', '[9] Hyndman, R. J., y Athanasopoulos, G. Forecasting Principles and Practice, 3.ª edición. Capítulo 5. https://otexts.com/fpp3/toolbox.html. Consulta: 30 de noviembre de 2026.', '[10] scikit-learn. MLPRegressor. https://scikit-learn.org/stable/modules/generated/sklearn.neural_network.MLPRegressor.html. Consulta: 30 de noviembre de 2026.']

def read(path):return json.loads((ROOT/path).read_text(encoding="utf-8"))


def team():return read("../equipo.json")


def text(value):return {"type":"p","text":value}


def table(head,rows,widths=None):return {"type":"table","headers":head,"rows":rows,"widths":widths}


def picture(path,width=6.8,height=3.4):return {"type":"image","path":path,"width":width,"height":height}


def section(title,*blocks):return {"title":title,"blocks":list(blocks)}


def proposal():
    return [
    section("Problema y contexto de uso",
        text("Proponemos un sistema de gestión de inventario con predicción de ventas para una botillería futura. Partimos sin una empresa asociada ni registros propios. Por eso formulamos una necesidad plausible y un plan de validación, sin afirmar que hemos diagnosticado pérdidas, quiebres o hábitos de un establecimiento real. El destinatario del sistema es el encargado de ventas y reposición de un local."),
        text("La decisión que buscamos apoyar es qué productos revisar para reponer y con qué cobertura, utilizando ventas históricas, existencias y condiciones de abastecimiento. El sistema registrará movimientos y presentará información; una persona decidirá las compras. La utilidad comercial, la reducción de faltantes o el ahorro son resultados esperados que requieren observación posterior."),
        text("Un registro ordenado puede apoyar consultas de existencias, movimiento por producto y seguimiento de compras recibidas. El componente de ciencia de datos estimará unidades vendidas durante los próximos siete días. Esa estimación debe evaluarse con observaciones posteriores a las usadas para aprender y compararse con una regla sencilla."),
        text("El alcance inicial es un solo local, 30 productos ficticios para comprobar las funciones y una aplicación local. El alcance analítico se evaluará inicialmente con un conjunto real abierto de comercio. Los productos del conjunto abierto no se presentarán como ventas de alcohol en Chile. Su dominio distinto limita cualquier inferencia para una botillería."),
        text("El primer prototipo entregado registra compras recibidas y ventas, actualiza existencias y exporta el catálogo. Sus nombres y precios son ficticios. La red de regresión comercial es una etapa de desarrollo propuesta. La red clasificadora entrenada en los ejercicios acredita fundamentos técnicos, pero no demuestra capacidad para pronosticar este negocio."),
        text("La pregunta verificable es: ¿una red neuronal multicapa puede estimar ventas semanales con menor error que una regla basada en ventas recientes, bajo el mismo horizonte y evaluación temporal, y entregar esa información de forma utilizable para revisar la reposición? [1,9]")),
    section("Objetivos y alcance funcional",
        text("Objetivo general: desarrollar y evaluar un prototipo que integre registros de ventas y movimientos de inventario con una red neuronal para estimar ventas de los próximos siete días y apoyar futuras decisiones de reposición de una botillería."),
        text("Objetivos específicos: definir un esquema de datos y documentar su procedencia; construir un ETL con controles de calidad y trazabilidad; implementar el registro de productos y movimientos; entrenar una red de regresión y compararla con líneas base bajo evaluación temporal; presentar existencias, estimaciones y limitaciones en una interfaz local y evaluar tareas de uso."),
        table(["Función","Criterio verificable"],[
            ["Catálogo","Código único, categoría, formato y precio no negativo"],
            ["Compras recibidas","Aumentan existencias una sola vez por movimiento"],
            ["Ventas","Descuentan existencias; rechazan cantidades imposibles"],
            ["Reporte","Conteos y exportación coinciden con la base"],
            ["Pronóstico futuro","Incluye fecha de origen, horizonte, modelo y error observado"],
            ["Reposición futura","Expone supuestos y permite revisión humana"]],[1.8,5.0]),
        text("La versión académica prioriza integridad y trazabilidad. Una compra en tránsito se distinguirá de una compra recibida: las unidades pendientes no incrementan existencias físicas. Los errores de captura se corregirán con movimientos trazables en una evolución del prototipo."),
        text("El alcance de esta etapa no incluye venta por Internet, pagos, emisión tributaria, operación de múltiples sucursales ni integración con hardware comercial. Esas ampliaciones requieren requisitos y validaciones propias. Las tareas seleccionadas permiten concentrar el trabajo de dos integrantes en un flujo demostrable y una evaluación predictiva defendible.")),
    section("Fuentes y estrategia de datos",
        text("Usaremos dos fuentes con funciones separadas. Un catálogo ficticio y movimientos simulados servirán para probar el programa, sus reglas y sus reportes. Para explorar la red de regresión, proponemos Online Retail de UCI: transacciones reales de un comercio británico, disponibles bajo CC BY 4.0. La ficha informa 541.909 registros y variables como código, fecha, cantidad y precio [8]. Su descarga y limpieza corresponden a una etapa futura del anteproyecto."),
        text("Los datos abiertos no contienen un inventario confiable de una botillería local ni permiten reconstruir por sí solos tiempos de proveedor o ventas perdidas. No mezclaremos existencias simuladas con ventas reales para afirmar eficacia comercial. Los experimentos con simulación se identificarán y se reportarán separados de los experimentos con datos observados."),
        table(["Campo","Unidad y función","Disponibilidad prevista"],[
            ["codigo_producto","ID estable por presentación","Fuente abierta o catálogo"],
            ["fecha_venta","Fecha y hora de la transacción","Fuente abierta"],
            ["cantidad","Unidades del producto","Fuente abierta"],
            ["precio_unitario","Moneda de la fuente; CLP en demo","Fuente abierta o demo"],
            ["tipo_movimiento","Venta, devolución, compra, ajuste","Negocio futuro"],
            ["stock_disponible","Unidades físicas por fecha","Negocio futuro"],
            ["promocion","Condición conocida al pronosticar","Negocio futuro"],
            ["fecha_recepcion","Fecha real de recepción","Negocio futuro"],
            ["plazo_proveedor","Días entre pedido y recepción","Negocio futuro"]],[1.5,2.9,2.4]),
        text("Se documentarán fuente, licencia, fecha de obtención, archivo, versión, hash, diccionario y reglas de exclusión. Las cancelaciones, devoluciones y cantidades negativas se separarán de ventas válidas con conteos explícitos. Un precio ausente o una fecha inválida generará una incidencia; no se imputará en silencio."),
        text("Para una futura botillería acordaremos autorización para exportar transacciones y movimientos. El análisis requiere producto, tiempo y cantidad; no necesita nombres, RUT ni contactos de clientes. Comenzaremos con el historial que exista y evaluaremos si permite el horizonte elegido. Un historial corto no acredita estacionalidad anual.")),
    section("Adquisición ETL y arquitectura",
        text("La adquisición conservará los archivos recibidos en un directorio bruto. El ETL validará esquema, codificación, fechas, cantidades, claves, duplicados y monedas. Guardará los incidentes y producirá tablas limpias con IDs trazables al origen. La carga será idempotente mediante claves de fuente y política documentada."),
        text("La tabla analítica tendrá una fila por producto y día abierto con información disponible al cierre de ese día. Un día sin registro no se considerará automáticamente una venta cero: primero se revisará si el local estaba abierto, si faltó una carga o si el producto estaba agotado. Las devoluciones se mantendrán identificadas para evitar confundir ventas brutas y netas."),
        table(["Capa","Responsabilidad","Herramienta propuesta"],[
            ["Captura","Productos y movimientos","Interfaz Python local"],
            ["Operación","Persistencia e integridad","SQLite"],
            ["Preparación","Validación y agregación","Python, Pandas y NumPy"],
            ["Modelado","Red y referencias comparables","MLPRegressor y métodos base"],
            ["Entrega","Existencias, reportes y estimaciones","Interfaz local y CSV"],
            ["Trazabilidad","Versiones, configuración y evidencias","Git, manifiestos y logs"]],[1.35,2.75,2.7]),
        text("Elegimos ETL porque las transformaciones se realizan en Python antes de persistir las tablas analíticas. Para un local y un equipo de dos personas reduce componentes operativos. SQLite permite comenzar con almacenamiento en disco sin un servidor separado [4]. Las conexiones y parámetros se mantendrán configurables para una evolución posterior."),
        text("El esquema futuro distingue productos, proveedores, ventas, detalle de ventas, compras, detalle de compras y movimientos. Las claves foráneas conectan los detalles con sus cabeceras y productos. El inventario deberá reconciliarse con movimientos y conteos físicos; las operaciones que afectan stock deben ser transaccionales."),
        text("Una alternativa comercial puede utilizar almacenamiento de objetos, Data Factory para ingesta, un proceso Python para el modelo, Azure SQL para tablas y Power BI para reportes [5-7]. Se evaluaría cuando los usuarios y la operación justifiquen sus costos. Esta alternativa es un diseño documental, sin contratación de servicios.")),
    section("Diseño de la red neuronal",
        text("La tarea será regresión supervisada. Para cada producto y fecha de origen t, la referencia será la suma de unidades vendidas entre t+1 y t+7. Al pronosticar al cierre de t solo se usarán observaciones anteriores o conocidas en ese momento. La red aprenderá a estimar ventas observadas, que pueden estar limitadas por disponibilidad; no se confundirá esta etiqueta con demanda no atendida."),
        text("Las entradas candidatas son ventas de los últimos 7 y 28 días, ventas del mismo día de semanas previas, variabilidad reciente, calendario y una codificación del producto o categoría. El precio o promoción futura solo se incorporará si está planificado y disponible al emitir el pronóstico. El stock posterior y las ventas del horizonte objetivo quedan excluidos para prevenir fuga."),
        text("Proponemos una MLP compartida entre productos, inicialmente con una capa oculta pequeña de 8 o 16 neuronas. La cantidad de entradas dependerá de la codificación final. La salida tendrá una neurona para la cantidad semanal. MLPRegressor permite este tipo de tarea con datos tabulares [10]. No fijamos como necesaria una arquitectura profunda, una LSTM o una GPU."),
        text("Estandarizaremos las entradas con estadísticas de entrenamiento. Se podrá escalar también la etiqueta, ajustando e invirtiendo la transformación dentro del protocolo. Una configuración inicial comparará tamaños pequeños, regularización y tasas de aprendizaje con un presupuesto acotado. El optimizador y la semilla quedarán registrados. La selección se hará con validación temporal."),
        text("La salida numérica podrá ser fraccional como valor esperado de ventas. Si se impone un límite inferior de cero se declarará y aplicará antes de calcular las métricas de todos los modelos comparables. El redondeo a cajas o unidades de compra se realizará en una etapa posterior y no se confundirá con la evaluación del pronóstico."),
        text("La estimación será una entrada del módulo de reposición. Para calcular una compra harán falta cobertura de revisión, plazo de entrega, stock de seguridad, existencias y pedidos que llegarán dentro del horizonte. No se supondrá que un pronóstico de siete días cubre cualquier plazo de proveedor. Esos parámetros se acordarán con el negocio futuro.")),
    section("Validación y criterios de éxito",
        text("La primera línea base repetirá las unidades de los últimos siete días para el horizonte siguiente. Una segunda usará el promedio de ventanas semanales anteriores disponibles. Ambas se calcularán para los mismos productos, fechas y horizonte que la red. El objetivo es comprobar si la complejidad adicional reduce un error relevante, no presuponer que una red siempre supera una regla sencilla."),
        text("Separaremos entrenamiento, validación y test por fecha de origen, usando aproximadamente 60/20/20 cuando el historial lo permita. Las fechas finales se justificarán según disponibilidad y patrones. Como las etiquetas abarcan siete días futuros, se excluirán orígenes de entrenamiento cuyos días objetivo alcancen validación o test. Se aplicará una separación de al menos siete días en los límites correspondientes."),
        text("Antes de abrir el test final, se realizará validación con ventanas temporales que avanzan. Transformaciones, selección de productos y parámetros se ajustarán solo con información anterior a cada origen. El test permanecerá reservado hasta fijar el método. Este diseño respeta que una decisión real no conoce observaciones futuras [9]."),
        table(["Dimensión","Medición prevista"],[
            ["Error principal","MAE en unidades por producto y horizonte"],
            ["Errores grandes","RMSE como complemento"],
            ["Escala del negocio","Error absoluto agregado y, si hay ventas positivas, WAPE"],
            ["Variabilidad","Resultados por producto, ventana y varias inicializaciones"],
            ["Integridad","Casos de venta, compra, rechazo y persistencia"],
            ["Uso","Éxito y tiempo de tareas acordadas con un usuario futuro"]],[1.75,5.05]),
        text("Criterio predictivo propuesto: MAE inferior a la línea base en las mismas ventanas reservadas, acompañado de revisión por producto y de los errores de mayor impacto. El margen económicamente relevante se definirá antes de una evaluación comercial con los costos del negocio. Si no se supera la referencia, se conservará el método sencillo y se documentará el resultado."),
        text("Los datos simulados solo acreditarán funcionalidad y escenarios bajo sus supuestos. Para demostrar menos quiebres o una mejor política de compras se necesitarán inventario, entregas y una evaluación operativa; las ventas por sí solas no bastan. La generalización al negocio futuro continuará siendo una pregunta abierta.")),
    section("Planificación para dos integrantes",
        text("El cronograma propone ocho semanas desde el inicio autorizado del desarrollo. Es una estimación de trabajo, no una fecha oficial de evaluación. La disponibilidad de datos reales, permisos y tiempo académico puede obligar a ajustar etapas. Ambos integrantes revisarán y explicarán las decisiones de todas las capas."),
        table(["Semanas","Actividad y dependencia","Entregable"],[
            ["1","Requisitos, fuente y diccionario","Alcance, esquema y plan de datos"],
            ["2","ETL después de definir esquema","Tablas limpias y reporte de calidad"],
            ["3","Gestión de catálogo y movimientos","Prototipo operativo y pruebas"],
            ["4","EDA y líneas base con datos limpios","Variables y evaluación inicial"],
            ["5 y 6","Red y selección temporal","Configuraciones y resultados de validación"],
            ["7","Test fijado e integración","Resultados finales y reporte"],
            ["8","Revisión conjunta y documentación","Entrega reproducible y demostración"]],[.85,3.45,2.5]),
        table(["Responsable propuesto","Trabajo principal","Revisión compartida"],[
            ["Integrante 1","Datos, ETL y experimentos","Modelo de datos e interfaz"],
            ["Integrante 2","Persistencia, interfaz y pruebas","Preparación y evaluación del modelo"],
            ["Ambos","Integración, informe y presentación","Reproducibilidad y defensa completa"]],[1.6,2.7,2.5]),
        text("Se requiere un computador capaz de ejecutar Python en CPU, espacio para datos y copias, un editor, Git y acceso a la fuente abierta. No se presupuestan servicios de pago para el prototipo. Las dependencias se fijarán tras verificar compatibilidad. Se conservarán semillas, configuraciones y procedimientos para reconstruir resultados."),
        text("La fase actual entrega diseño, fuentes de código y una base funcional de inventario. Las etapas de obtención de transacciones minoristas, entrenamiento de regresión y prueba en un negocio corresponden al desarrollo futuro. El conjunto Banknote usado en los ejercicios no alimenta el inventario ni se presenta como historial de ventas.")),
    section("Riesgos trazabilidad y resultados esperados",
        table(["Riesgo","Consecuencia","Mitigación prevista"],[
            ["No hay negocio asociado","Sin validación local","Evaluación abierta inicial; buscar colaboración posterior"],
            ["Poco historial","Estimación inestable","Baselines y recopilación progresiva"],
            ["Fuente de otro dominio","Transferencia incierta","Reportar límites y reentrenar con datos locales"],
            ["Agotamientos","Ventas subestiman demanda","Registrar disponibilidad y analizar periodos afectados"],
            ["Fuga temporal","Error artificialmente bajo","Ventanas anteriores y separación de horizontes"],
            ["Simulación demasiado simple","Optimismo engañoso","Separar evidencia simulada y observada"],
            ["Fallo de captura o stock","Sugerencias incorrectas","Validaciones, transacciones y conciliación"]],[1.55,2.0,3.25]),
        text("Esperamos obtener un flujo reproducible de registros a reportes y una comparación entre una red y referencias sencillas. La aceptación comercial requiere posteriormente un usuario, datos propios y una evaluación de errores y costos. No declaramos aumento de ventas, ahorros ni exactitudes que no se hayan medido."),
        table(["Aprendizaje de la prueba","Aplicación al proyecto"],[
            ["E1 Red propia y backprop","Comprender y comprobar el aprendizaje"],
            ["E2 ETL y trazabilidad","Preparar transacciones y variables sin fuga"],
            ["E3 Biblioteca y protocolo","Implementar y comparar regresión de forma controlada"],
            ["E4 Persistencia y reporte","Conectar datos y estimaciones con decisiones"]],[2.35,4.45]),
        text("Se documentarán supuestos, licencias y cambios de versión. La asistencia de ChatGPT comprendió la formulación, programación y redacción inicial. Las pruebas automáticas acreditadas se adjuntan por separado; los estudiantes completarán nombres, aportes reales, revisión humana y correcciones antes de defender. Los resultados futuros no se presentan como hallazgos actuales.")),
    section("Referencias",*[text(REFS[i]) for i in [0,3,4,5,6,7,8,9]])
    ]


def save_sources(stem,sections):
    folder=OUT/"fuentes";folder.mkdir(parents=True,exist_ok=True)
    (folder/(stem+".json")).write_text(json.dumps(sections,ensure_ascii=False,indent=2),encoding="utf-8")
    md=[]
    for sec in sections:
        md.append("# "+sec["title"]+"\n")
        for b in sec["blocks"]:
            if b["type"]=="p":md.append(b["text"]+"\n")
            elif b["type"]=="image":md.append("![Figura](../../"+b["path"]+")\n")
            else:
                md.append("| "+" | ".join(b["headers"])+" |")
                md.append("| "+" | ".join("---" for _ in b["headers"])+" |")
                md += ["| "+" | ".join(map(str,row))+" |" for row in b["rows"]]
                md.append("")
    (folder/(stem+".md")).write_text("\n".join(md),encoding="utf-8")


def slide_data():
    project=[
      {"title":"Gestión de inventario con predicción de ventas","subtitle":"Anteproyecto de botillería · INFB6052 · UTEM","items":[*team()['integrantes'],team()['carrera_seccion']],"notes":"Presentar la idea como anteproyecto. No existe una botillería asociada ni datos propios. No declarar resultados comerciales."},
      {"title":"Problema y decisión","items":["Necesidad plausible de ordenar ventas e inventario","Usuario: encargado del local","Decisión: revisar qué reponer y con qué cobertura","El encargado mantiene la decisión de compra"],"notes":"Distinguir necesidad plausible de diagnóstico realizado en una empresa. Fuente: guía de anteproyecto [1]."},
      {"title":"Objetivo y alcance","items":["Integrar registros, existencias y estimaciones de ventas","Un local y 30 productos ficticios para pruebas","Registrar compras recibidas y ventas","Evaluar un método predictivo frente a reglas sencillas"],"notes":"El sistema inicial registra movimientos. El entrenamiento de regresión corresponde al desarrollo futuro. No confundir con E1 clasificador."},
      {"title":"Datos para comenzar desde cero","items":["Simulados: funcionalidad del inventario","Reales abiertos: primera evaluación analítica","Online Retail de UCI es de otro dominio","Datos propios: etapa posterior con autorización"],"notes":"Fuente: Chen (2015), https://archive.ics.uci.edu/dataset/352/online+retail, CC BY 4.0. No atribuir datos británicos de regalos a una botillería chilena."},
      {"title":"Registros necesarios","items":["Producto, fecha, cantidad y precio","Compras, recepciones y existencias","Promociones conocidas y plazo de entrega","Distinguir ventas cero, falta de carga y agotamiento"],"notes":"Las ventas observadas pueden estar limitadas por stock. Sin inventario no se reconstruye toda la demanda ni las ventas perdidas."},
      {"title":"Arquitectura propuesta","items":["Captura local y SQLite","ETL trazable y tabla producto por día","Red de regresión y líneas base","Reportes de existencias y ventas previstas"],"notes":"Fuentes: Python sqlite3 y MLPRegressor. Comparación comercial por responsabilidades en el informe. No se contrataron servicios de pago."},
      {"title":"La tarea de la red neuronal","items":["Entradas: ventas anteriores, calendario y producto","MLP pequeña compartida entre productos","Salida: unidades vendidas en los próximos siete días","Solo información disponible al emitir la predicción"],"notes":"Fuente: https://scikit-learn.org/stable/modules/generated/sklearn.neural_network.MLPRegressor.html. La salida de regresión es distinta de la clase binaria de E1."},
      {"title":"Evaluación temporal","items":["Entrenar con el pasado y evaluar fechas posteriores","Separar horizontes futuros entre particiones","Referencia: repetir ventas de los últimos siete días","MAE en unidades y revisión por producto"],"notes":"Fuente: Hyndman y Athanasopoulos, https://otexts.com/fpp3/toolbox.html. Excluir orígenes cuyas etiquetas de siete días crucen al siguiente bloque."},
      {"title":"Criterios de aceptación","items":["Movimientos correctos y persistentes","Comparación en los mismos productos y fechas","MAE inferior al baseline para justificar la red","Beneficio comercial exige prueba en un negocio real"],"notes":"No prometer porcentajes de exactitud ni ahorros. Si no mejora la referencia, se conserva el modelo sencillo y se documenta."},
      {"title":"Plan para dos integrantes","items":["Semanas 1 y 2: requisitos y datos","Semanas 3 y 4: gestión, EDA y referencias","Semanas 5 a 7: red, evaluación e integración","Semana 8: revisión y defensa conjunta"],"notes":"Cronograma estimado desde un inicio autorizado, no una fecha oficial. Integrante 1: datos y modelo. Integrante 2: base e interfaz. Ambos revisan y defienden todo."},
      {"title":"Riesgos y mitigaciones","items":["Sin datos locales: validación abierta y posterior adaptación","Historial corto: método base y recopilación progresiva","Fuga temporal: ventanas y separación de horizontes","Errores de inventario: validaciones y transacciones"],"notes":"Separar simulación y observaciones. No usar datos personales de clientes cuando producto, fecha y cantidad bastan. Revisar riesgo de decisiones de compra incorrectas."},
      {"title":"Entregables y desarrollo futuro","items":["Anteproyecto y fuentes editables","Base funcional de ventas e inventario","Plan reproducible para la red de regresión","Validación local pendiente de un negocio y sus datos"],"notes":"Fuentes completas en el anteproyecto. Asistencia de ChatGPT declarada. Completar nombres, aportes reales, URL de GitHub y revisión humana. La propuesta no presenta resultados comerciales como obtenidos."}
    ]
    for deck in (project,):
        deck[0]['notes'] += " Integrantes: "+"; ".join(team()['integrantes'])+". "+team()['carrera_seccion']+". Repositorio: "+team()['repositorio']
    return {"anteproyecto":project}


def save_decks():
    decks=slide_data();folder=ROOT/"presentaciones/fuentes";folder.mkdir(parents=True,exist_ok=True)
    (folder/"diapositivas.json").write_text(json.dumps(decks,ensure_ascii=False,indent=2),encoding="utf-8")
    for key,slides in decks.items():
        md=[]
        for i,s in enumerate(slides,1):
            md.extend([f"# Diapositiva {i} {s['title']}",*['- '+v for v in s['items']],"",s['notes'],""])
        (folder/("Guion_"+key+".md")).write_text("\n".join(md),encoding="utf-8")


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--solo-fuentes",action="store_true",help="Escribe .tex y guiones sin compilar PDF")
    args=parser.parse_args()
    sections=proposal()
    save_sources('anteproyecto_botilleria',sections)
    save_decks()
    project=write_project(ROOT,'Anteproyecto_botilleria_red_neuronal.pdf','Gestión de inventario con predicción de ventas','Anteproyecto con un prototipo inicial',sections,team())
    if not args.solo_fuentes:
        result=compile_project(project,OUT/'Anteproyecto_botilleria_red_neuronal.pdf')
        print(json.dumps(result,ensure_ascii=False,indent=2))
    print("Fuentes LaTeX listas en informes/latex/main.tex")


if __name__=="__main__":main()
