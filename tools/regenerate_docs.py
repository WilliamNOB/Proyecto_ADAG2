from pathlib import Path
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak

ROOT = Path(__file__).resolve().parents[1]


def styles():
    base = getSampleStyleSheet()
    base.add(ParagraphStyle(name='TitleCustom', parent=base['Title'], alignment=TA_CENTER, spaceAfter=16))
    base.add(ParagraphStyle(name='H1Custom', parent=base['Heading1'], spaceBefore=10, spaceAfter=6))
    base.add(ParagraphStyle(name='H2Custom', parent=base['Heading2'], spaceBefore=8, spaceAfter=4))
    base.add(ParagraphStyle(name='CodeCustom', parent=base['Code'], fontName='Courier', fontSize=8, leading=10, leftIndent=10))
    return base


def header_footer(canvas, doc):
    canvas.saveState()
    canvas.setFont('Helvetica', 8)
    canvas.drawString(0.55 * inch, 0.35 * inch, 'Proyecto Red - Entrega reproducible')
    canvas.drawRightString(letter[0] - 0.55 * inch, 0.35 * inch, f'Pagina {doc.page}')
    canvas.restoreState()


def paragraph(text, style):
    return Paragraph(text.replace('\n', '<br/>'), style)


def make_informe():
    path = ROOT / 'Informe.pdf'
    s = styles()
    doc = SimpleDocTemplate(str(path), pagesize=letter, rightMargin=0.65*inch, leftMargin=0.65*inch, topMargin=0.65*inch, bottomMargin=0.65*inch)
    story = [Paragraph('Informe: reparto de presupuesto y selección de participantes en una red', s['TitleCustom'])]

    story += [paragraph('Resumen ejecutivo', s['H1Custom']),
      paragraph('La entrega formaliza dos componentes. El reparto de presupuesto se resuelve exactamente con marginales disponibles en una cola de prioridad. La selección con cobertura se compara entre una referencia exacta por enumeración y una heurística Greedy marginal. Maximum Coverage pertenece a las dos familias de complejidad: su optimización es NP-difícil y su versión de decisión es NP-completa. Las garantías experimentales no sustituyen esas pruebas.', s['BodyText'])]

    story += [paragraph('1. Entrada, salida y tamaño', s['H1Custom']),
      paragraph('Reparto: entrada = N listas de marginales, presupuesto entero B y mi unidades disponibles por nodo i. Se valida 0 &lt;= xi &lt;= mi, sum(xi) &lt;= B y concavidad discreta. Si m = sum_i mi, la representación ocupa O(m) números y el número de operaciones depende de B y log N. El tamaño de bits incluye ademas la codificacion de cada flotante o entero; en la implementacion los valores deben ser finitos y no negativos.', s['BodyText']),
      paragraph('Cobertura: entrada = U, N conjuntos Ci, k y el universo M = union_i Ci. Representacion explicita O(N + sum_i |Ci|). Una evaluacion c_f de f(S) recorre los conjuntos de S en O(sum_i |Ci|), aunque la implementacion construye la union y puede hacerse O(sum_i |Ci|) por evaluacion. El tamano de entrada incluye U, los indices, la cardinalidad k y el umbral q.', s['BodyText'])]

    story += [paragraph('2. Reparto exacto', s['H1Custom']),
      paragraph('La cola conserva (-Delta_i(j), i, j). Cada extraccion asigna la siguiente unidad disponible. Esto respeta presupuesto y topes mi. La concavidad asegura que las marginales posteriores no pueden superar a las ya elegidas. Un argumento de intercambio toma dos soluciones y cambia una marginal menor por una disponible mayor; la utilidad no disminuye. Repetirlo produce exactamente las mayores marginales factibles. Complejidad: inicializacion O(N), hasta B extracciones e inserciones, O(N + B log N); espacio O(N).', s['BodyText'])]

    story += [paragraph('3. Seleccion y aproximacion', s['H1Custom']),
      paragraph('f(S)=|union_i en S Ci| es no negativa, monotona y submodular. La referencia brute_force enumera C(N,k) candidatos y evalua f. Sin optimizaciones, su costo es O(C(N,k) cf) para k &gt; 0. El Greedy agrega en cada ronda el nodo de ganancia marginal maxima. Para cardinalidad exacta k y funciones monótonas submodulares no negativas, cumple f(Sg)&gt;=(1-1/e)f(S*) bajo la hipótesis y no basta trasladar cota sin demostrarlo a costos.', s['BodyText']),
      paragraph('La variante con presupuesto usa densidad marginal y el mejor nodo individual factible, como salvaguarda. Tiene otro problema de optimizacion y no hereda automaticamente 1-1/e. Las externalidades de vecindad pueden romper monotonía o submodularidad; se usan como modelo separado sin garantía.', s['BodyText'])]

    story += [paragraph('4. NP-dureza por reduccion', s['H1Custom']),
      paragraph('Origen: Maximum Coverage decide si existen como máximo k conjuntos que cubren al menos q elementos. Construccion: por cada Ci crear nodo vi y asociar el mismo Ci; conservar k y q; crear f(S)=|union Ci|. La copia toma O(N+sum_i|Ci|) y su tamaño es polinomial. No se confunde esta familia general con la instancia concreta ni con el reparto cóncavo.', s['BodyText']),
      paragraph('Dirección 1: si I cubre al menos q, entonces S={vi:i in I} tiene cardinalidad a lo sumo k y f(S)&gt;=q. Se recupera directamente S desde I. Direccion 2: si S tiene como máximo k y f(S)&gt;=q, I={i:vi in S} cubre al menos q y mantiene el mismo cardinal/umbral. Ambas direcciones son necesarias y prueban equivalencia. Por tanto la decisión se reduce desde Maximum Coverage y pertenece a NP por verificacion polinomial. Se obtiene NP-completitud; el componente específico de cobertura general es NP-duro, no el reparto cóncavo.', s['BodyText'])]

    story += [paragraph('5. Caso docente y trazabilidad', s['H1Custom']),
      paragraph('Existe un flujo externo mediante data/entrada_G2.json. Fue creado como caso reproducible de 15 nodos para demostrar entrada/salida/traza; no se presenta como si fuera la instancia original sin recibirla. El comando python -m red_project.cli case --input data/entrada_G2.json --output results/caso_docente genera input.json, allocation_trace.csv, selection_marginals.csv, selection.csv y verification.json.', s['BodyText']),
      paragraph('La verificacion actual de la plantilla reporta un reparto valido y cardinalidad valida. Los resultados sintéticos no son mediciones de entrada_G2 original. Los tiempos de results/times.csv corresponden a instancias generadas de tamaños 8,10,12,14 y 16.', s['BodyText'])]

    story += [paragraph('5A. Variante G2: costos distintos', s['H1Custom']),
      paragraph('Entrada: cobertura C1,...,CN, costos positivos c1,...,cN y presupuesto monetario B. Salida: selección S factible con sum(ci) &lt;= B que maximiza f(S)=|union Ci|. Tamaño: N, sum|Ci| y los costos en representación binaria. El algoritmo calcula en cada paso Δ(i|S)/ci y agrega un candidato factible de densidad máxima. Luego compara esta solución con el mejor nodo individual factible, a diferencia de una restricción cardinal k.', s['BodyText']),
      paragraph('Complejidad: sea c_f el costo de evaluar f sobre el conjunto actual. El método selecciona a lo sumo N candidatos, evalúa a lo más N candidatos por selección y examina N nodos individuales. Por tanto T(N,c_f)=O(N^2 c_f) sin contar la representación de entradas. En cobertura explícita se puede acotar por O(N^2 sum|Ci|), aunque el control evita garantizar un nivel mejor sin medir el modelo concreto.', s['BodyText']),
      paragraph('Garantía: con el mejor nodo individual como segunda solución y el tratamiento estándar de cobertura con presupuesto, el algoritmo satisface la cota citada de Khuller, Moss y Naor: f(S)>=1/2(1-1/e)f(S*). La cota 1-1/e no se deriva ni se afirma para este presupuesto; solo 1/2(1-1/e) es la garantía declarada.', s['BodyText'])]

    story += [paragraph('5B. Variante G2: fallos en T rondas', s['H1Custom']),
      paragraph('Entrada: cobertura, costos positivos, presupuesto total B, número entero T, probabilidad q de falla y semilla fija. En cada ronda actúan los nodos no fallidos. Gasto uniforme: b_t=min(r_t/(T-t+1), r_t), con r_t el presupuesto no gastado. Gasto concentrado: b_t=r_t(T-t+1)/sum_{j=1}^{T-t+1}j. El presupuesto no gastado pasa a r_(t+1)=r_t-gasto efectivo.', s['BodyText']),
      paragraph('Deducción: si τ es el máximo de unidades/candidatos procesados por una selección local, cada ronda calcula un Greedy presupuestado con a lo sumo N candidatos y evalúa densidades O(N c_f). La cola cuesta O(B log N) solo si se usa reparto del presupuesto local. Por ronda resulta O(Nkτ+N+B log N); las T rondas producen T(Nkτ+N+B log N). Con fallos se añade O(N) por ronda para muestrear y retirar activos, y queda dentro de T(Nkτ+N+B log N) bajo las escalas declaradas.', s['BodyText']),
      paragraph('Trazabilidad: g2_budget_round_trace.csv registra modo, ronda, presupuesto disponible, selección, utilidad, gasto y nodos fallidos. g2_cost_trace.csv separa la solución por densidad, el mejor nodo individual y el ganador.', s['BodyText'])]

    story += [paragraph('5C. Variante G2: nodos unidos por grafos', s['H1Custom']),
      paragraph('Caso aditivo: entrada con marginales discretas u_i(j), presupuesto B y grafo G, con una influencia aditiva separable por grado. Para cada nodo i se añade gamma*d_i a cada marginal disponible y la utilidad acumulada suma gamma*d_i*x_i. Así las aristas sí modifican los valores marginales y el resultado. Como todos los términos externos son constantes por unidad del nodo, la secuencia sigue siendo cóncava separable y el intercambio mayor-marginal conserva la optimalidad de la Parte 1, con tiempo O(N+B log N).', s['BodyText']),
      paragraph('Caso competitivo: entrada uA=(0,6,7), uB=(0,5,9), arista A-B, γ=1 y B=2. El voraz simple por mayor marginal elige (2,0) con utilidad base 7 y no es óptimo. La heurística considera candidatos concentrados, el candidato Greedy marginal y mejoras unitarias de fuente a destino hasta que no mejora. Evalúa exactamente la penalización por pares seleccionados vecinos y retorna (0,2) con utilidad 9 para el control. No se afirma una garantía de aproximación general para esta heurística.', s['BodyText']),
      paragraph('Complejidad competitiva: construir candidatos cuesta O(N+N·B) como máximo para concentración individual; el Greedy inicial usa O(B log N); la mejora local puede recorrer a lo sumo B*N^2 movimientos potenciales y cada evaluación toma O(m), donde m es el número de aristas. Por ello su costo práctico se expresa O(B log N+N B+L m), con L el número de mejoras realizadas. La traza se verifica con el control de dos nodos.', s['BodyText'])]

    story += [paragraph('5D. Evidencia experimental G2', s['H1Custom']),
      paragraph('El comando g2-experiment mide costos, rondas y grafos para los tamaños 8,12,16,20 y 24 con 20 repeticiones. g2_times.csv conserva la semilla por medición, g2_summary.csv presenta medias y desviación estándar y g2_times.png compara las tres curvas con barras de desviación. Estas mediciones contrastan el crecimiento observado con las curvas teóricas O(N^2 cf), O(T(Nkτ+N+B log N)) y O(N+B log N); el tiempo real depende del equipo y no demuestra cotas por sí solo.', s['BodyText'])]

    story += [paragraph('6. Limites y validacion', s['H1Custom']),
      paragraph('La demostracion corta el flujo de un unico ejemplo, pero no reemplaza el intercambio formal ni la reduccion doble. Las mediciones son aproximaciones de tiempo con fluctuaciones de equipo y carga. El ratio observado no es garantia. Las pruebas incluyen concavidad, presupuesto, factibilidad, cardinalidad cero, reproducibilidad y externalidades.', s['BodyText'])]

    story += [paragraph('Referencias', s['H1Custom']),
      paragraph('Nemhauser, G. L.; Wolsey, L. A.; Fisher, M. L. “An analysis of approximations for maximizing submodular set functions-I”, Mathematical Programming 14 (1978), 265-294.', s['BodyText'])]
    doc.build(story, onFirstPage=header_footer, onLaterPages=header_footer)


def make_manual():
    path = ROOT / 'Manual Técnico.pdf'
    s = styles()
    doc = SimpleDocTemplate(str(path), pagesize=letter, rightMargin=0.65*inch, leftMargin=0.65*inch, topMargin=0.65*inch, bottomMargin=0.65*inch)
    story = [Paragraph('Manual técnico de Proyecto Red', s['TitleCustom'])]

    story += [paragraph('1. Entorno', s['H1Custom']),
      paragraph('Python 3.10 o superior. Biblioteca estándar para algoritmo y CLI. matplotlib es opcional, solo para figuras experimentales. Para regenerar PDF se usa reportlab si se necesita ejecutar tools/regenerate_docs.py.', s['BodyText']),
      paragraph('Desde la raiz: python -m unittest discover -s tests -v. No se necesita requirements.txt para ejecutar la lógica central.', s['BodyText'])]

    story += [paragraph('2. Arquitectura y flujo', s['H1Custom'])]
    rows = [['Modulo', 'Responsabilidad', 'Tipos principales'],
      ['allocation.py', 'Marginales cóncavas y cola de prioridad', 'AllocationResult'],
      ['selection.py', 'Exacto, Greedy cardinalidad y cobertura presupuesto', 'SelectionResult, SetUtility'],
      ['variants.py', 'Rondas G2, presupuesto por ronda y grafos', 'BudgetRoundResult, GraphAllocationResult'],
      ['experiments.py', 'Instancias base y G2, tiempos y CSV', 'measure, run_g2_experiment'],
      ['case_runner.py', 'Carga JSON, trazas y bloque de verificacion', 'load_case, run_case'],
      ['cli.py', 'Comandos demo, experiment y case', 'argparse'],
      ['tests/test_project.py', 'Pruebas de limites, correccion y trazabilidad', 'unittest']]
    table = Table(rows, colWidths=[1.25*inch, 3.55*inch, 1.45*inch], repeatRows=1)
    table.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,0),colors.HexColor('#dfe7ef')),('GRID',(0,0),(-1,-1),0.5,colors.grey),('VALIGN',(0,0),(-1,-1),'TOP'),('FONTNAME',(0,0),(-1,0),'Helvetica-Bold'),('FONTSIZE',(0,0),(-1,-1),8),('TOPPADDING',(0,0),(-1,-1),5),('BOTTOMPADDING',(0,0),(-1,-1),5)]))
    story += [table]

    story += [paragraph('3. Contratos de funciones', s['H1Custom']),
      paragraph('greedy_allocate(marginals, budget): marginals[i][j] es la j+1-esima ganancia del nodo i. Rechaza presupuesto booleano/negativo, no finitos o concavidad creciente. Devuelve tuple amounts y utilidad.', s['BodyText']),
      paragraph('brute_force_select(n,k,utility): requiere 0&lt;=k&lt;=n y recibe utility(frozenset). Devuelve indices y utilidad maxima enumerada. greedy_select usa ganancias marginales y termina en k o antes si no hay candidato.', s['BodyText']),
      paragraph('maximum_coverage_utility(coverage): coverage[i] es el conjunto cubierto por el nodo i. Es compatible con ambos metodos. greedy_budgeted_select recibe costos positivos y devuelve la mejor solución entre densidad greedy y mejor nodo individual dentro del presupuesto.', s['BodyText'])]

    story += [paragraph('4. Contrato y flujo docente', s['H1Custom']),
      paragraph('Entrada JSON: {name, allocation:{budget,marginals}, selection:{node_count,k,coverage}}. coverage contiene listas de indices numericos. Deben coincidir node_count y longitud de coverage. El ejecutable copia la entrada a output/input.json y genera trazas y verificacion.', s['BodyText']),
      paragraph('Ejemplos:', s['H2Custom']),
      paragraph('python -m red_project.cli demo<br/>python -m red_project.cli experiment --output results --repetitions 20<br/>python -m red_project.cli case --input data/entrada_G2.json --output results/caso_docente', s['CodeCustom'])]

    story += [paragraph('5A. Comandos y archivos G2', s['H1Custom']),
      paragraph('python -m red_project.cli g2-control --output results/g2_control.txt ejecuta los controles G2 y guarda la salida reproducible. python -m red_project.cli g2-experiment --output results/g2 --repetitions 20 mide presupuesto, rondas y grafos en al menos cinco tamaños.', s['CodeCustom']),
      paragraph('g2_control.txt contiene presupuesto, rondas uniforme/concentrada y controles aditivo/competitivo. g2_cost_trace.csv separa densidad, nodo individual y ganador. g2_budget_round_trace.csv registra presupuesto, selección, gasto, utilidad y fallos por ronda. g2_times.csv registra tiempos por repetición y semilla; g2_summary.csv resume medias, desviaciones y curvas teóricas; g2_times.png muestra las curvas G2.', s['BodyText'])]

    story += [paragraph('5. Archivos generados', s['H1Custom'])]
    files = [['Archivo', 'Contenido'],
      ['allocation_trace.csv', 'Paso, nodo, unidad, ganancia marginal y utilidad acumulada'],
      ['selection_marginals.csv', 'Paso, nodo elegido, ganancia marginal y cobertura acumulada'],
      ['selection.csv', 'Seleccion Greedy y seleccion exacta con utilidad'],
      ['verification.json', 'Resultado, presupuesto, topes, cardinalidad y recomputación'],
      ['input.json', 'Copia reproducible de la entrada procesada'],
      ['g2_control.txt', 'Resultado reproducible de presupuesto, rondas y grafo'],
      ['g2_cost_trace.csv', 'Densidad Greedy, mejor nodo individual y ganador'],
      ['g2_budget_round_trace.csv', 'Presupuesto, selección, gasto, utilidad y fallos por ronda'],
      ['g2_times.csv / g2_summary.csv', 'Mediciones G2 por repetición, tamaño y semilla'],
      ['g2_times.png', 'Gráfica comparativa G2 con media y desviación'],
      ['times.csv / summary.csv', 'Mediciones base por repeticion y estadistica']]
    table2 = Table(files, colWidths=[1.8*inch, 5*inch], repeatRows=1)
    table2.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,0),colors.HexColor('#dfe7ef')),('GRID',(0,0),(-1,-1),0.5,colors.grey),('VALIGN',(0,0),(-1,-1),'TOP'),('FONTSIZE',(0,0),(-1,-1),8),('TOPPADDING',(0,0),(-1,-1),5),('BOTTOMPADDING',(0,0),(-1,-1),5)]))
    story += [table2]

    story += [paragraph('6. Supuestos y garantias', s['H1Custom']),
      paragraph('Reparto: supuesto de marginales discretas no negativas y no crecientes. Garantía exacta para ese modelo. Selección cardinalidad: garantía 1-1/e solo para función no negativa, monótona y submodular y cardinalidad. Variante costos: heurística con comparación de mejor nodo individual; no se afirma garantía cardinal sin demostración del presupuesto específico. Vecindarios: modelo experimental cuya función puede perder propiedades.', s['BodyText']),
      paragraph('Los tiempos de esta entrega dependen del equipo y no forman medición de entrada_G2 real. times.csv, summary.csv y los archivos g2_* describen instancias sintéticas. El archivo entrada_G2.json es una plantilla reproducible de 15 nodos y debe reemplazarse con la entrada original si esta se proporciona.', s['BodyText'])]

    story += [paragraph('7. Diagnostico', s['H1Custom']),
      paragraph('ValueError indica contrato invalido: concavidad rota, presupuesto negativo, k fuera de rango, costo no finito/positivo o vecindario con indices inexistentes. Si falta matplotlib, se omiten graficas y se conservan CSV. Si no aparece una salida del caso, revisar que el directorio de salida exista o proporcionar --output.', s['BodyText'])]
    doc.build(story, onFirstPage=header_footer, onLaterPages=header_footer)


if __name__ == '__main__':
    make_informe()
    make_manual()
