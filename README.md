# Proyecto Red: reparto de presupuesto y selección de participantes

Implementación reproducible del proyecto de Análisis y Diseño de Algoritmos.
El código usa la biblioteca estándar de Python para los algoritmos; `matplotlib`
es opcional y solo se necesita para generar las gráficas.

## Requisitos

- Python 3.10 o superior.
- Opcional: `pip install matplotlib`.

## Ejecución

Desde esta carpeta:

```powershell
python -m red_project.cli demo
python -m red_project.cli experiment --output results --repetitions 20
python -m red_project.cli g2-control --output results/g2_control.txt
python -m red_project.cli g2-experiment --output results/g2 --repetitions 20
python -m unittest discover -s tests -v
```

El experimento genera:

- `results/times.csv`: una fila por repetición, con la semilla usada.
- `results/summary.csv`: promedio y desviación estándar por tamaño.
- `results/times.png`: comparación de tiempos de Greedy y exacto.
- `results/approximation.png`: calidad de Greedy respecto al óptimo.

Las instancias se generan con semillas deterministas para que los resultados
sean reproducibles.

## Caso externo docente

El contrato de entrada es JSON y acepta los siguientes campos:

```text
{
  "name": "identificador",
  "allocation": {"budget": entero, "marginals": [[ganancias...], ...]},
  "selection": {"node_count": entero, "k": entero,
                "coverage": [[indices_de_elementos...], ...]}
}
```

Ejecute una instancia externa de quince nodos incluida como plantilla reproducible:

```powershell
python -m red_project.cli case --input data/entrada_G2.json --output results/caso_docente
```

El archivo `data/entrada_G2.json` tiene este nombre por trazabilidad, pero no se
afirma que contenga los datos originales de la profesora; deben sustituirse sus
arrays por la entrada real recibida. El comando genera:

- `results/caso_docente/allocation_trace.csv`: unidad repartida por paso y marginal.
- `results/caso_docente/selection_marginals.csv`: ganancia marginal de la selección.
- `results/caso_docente/selection.csv`: selección Greedy y exacta.
- `results/caso_docente/verification.json`: presupuesto, topes, cardinalidad y recomputación.
- `results/caso_docente/input.json`: copia exacta de la entrada procesada.

## Casos de control G2

`g2-control` verifica los tres puntos específicos:

- Cobertura con costos: imprime la solución del voraz por utilidad/costo y el mejor nodo individual, y conserva el mayor como resultado.
- Rondas: imprime las trazas con gasto uniforme y gasto concentrado, con nodos que fallan según una semilla fija.
- Grafo aditivo: usa aristas y grado para modificar marginales; conserva el reparto cóncavo óptimo y separa esta utilidad de la penalización competitiva.
- Grafo competitivo: reproduce el control `uA=(0,6,7)`, `uB=(0,5,9)`, `γ=1`, `B=2` y debe devolver `(0,2)` con utilidad `9`.

Los resultados se guardan en:

- `results/g2_control.txt`: resultados legibles de las tres piezas G2.
- `results/g2_cost_trace.csv`: densidad Greedy, mejor nodo individual y ganador.
- `results/g2_budget_round_trace.csv`: presupuesto disponible, selección, gasto, utilidad y fallos por ronda.

`g2-experiment` genera `results/g2/g2_times.csv`, `results/g2/g2_summary.csv` y `results/g2/g2_times.png` con cinco tamaños medidos (8, 12, 16, 20 y 24) y semillas deterministas. `g2_times.csv` incluye `total_seconds = budgeted_seconds + rounds_seconds + graph_seconds`; el resumen y la gráfica muestran media y desviación para costos, rondas, grafos y tiempo total.

## Datos de prueba

- `data/entrada_G2.json`: plantilla sintética reproducible de 15 nodos. No representa datos reales hasta sustituir sus arreglos por la entrada entregada por la profesora.
- El control competitivo está fijo en el comando `g2-control`; no se genera desde un archivo externo y reproduce `uA=(0,6,7)`, `uB=(0,5,9)`, `γ=1`, `B=2`.
- Las instancias de medición se generan en `red_project/experiments.py` con semillas `n*10000+repetición`.

## Organización

- [`red_project/allocation.py`](red_project/allocation.py): reparto cóncavo
  óptimo mediante cola de prioridad.
- [`red_project/selection.py`](red_project/selection.py): fuerza bruta,
  Greedy submodular y Greedy con presupuesto.
- [`red_project/variants.py`](red_project/variants.py): fallos por rondas y
  externalidades sobre vecinos.
- [`red_project/experiments.py`](red_project/experiments.py): generación,
  medición repetida, estadística y comparación experimental.
- [`Informe.pdf`](Informe.pdf): informe único con formalización, pruebas,
  complejidad, reducción polinomial y garantías.
- [`Manual Técnico.pdf`](Manual%20T%C3%A9cnico.pdf): estructura del código, contratos,
  formatos de entrada/salida e instrucciones de ejecución.

La fuerza bruta se reserva para tamaños pequeños, porque su complejidad es
`O(C(N,k) * k)` y sirve como referencia óptima para medir la aproximación.

La garantía `1 - 1/e` se afirma únicamente para selección submodular monótona
con restricción de cardinalidad. La variante con costos usa densidad marginal
y mejor elemento individual como heurística para cobertura con presupuesto;
sus garantías son distintas. La variante de vecindarios se reporta por
separado y no recibe automáticamente la cota submodular.
