"""Interfaz de ejecución para demostraciones y experimentos."""

import argparse
import csv
import json
from pathlib import Path

from .allocation import greedy_allocate
from .case_runner import run_case
from .experiments import run_experiment, run_g2_experiment
from .selection import (brute_force_select, greedy_budgeted_select,
                        greedy_select, maximum_coverage_utility)
from .variants import (additive_graph_allocate, budgeted_rounds,
                       competitive_graph_allocate,
                       simulate_rounds_case)


def main() -> None:
    parser = argparse.ArgumentParser(description="Proyecto Red")
    subparsers = parser.add_subparsers(dest="command", required=True)
    subparsers.add_parser("demo")
    experiment = subparsers.add_parser("experiment")
    experiment.add_argument("--output", type=Path, default=Path("results"))
    experiment.add_argument("--repetitions", type=int, default=20)
    case = subparsers.add_parser("case")
    case.add_argument("--input", type=Path, required=True)
    case.add_argument("--output", type=Path, default=Path("results/caso_docente"))
    g2_control = subparsers.add_parser("g2-control")
    g2_control.add_argument("--output", type=Path,
                            default=Path("results/g2_control.txt"))
    g2_experiment = subparsers.add_parser("g2-experiment")
    g2_experiment.add_argument("--output", type=Path, default=Path("results/g2"))
    g2_experiment.add_argument("--repetitions", type=int, default=20)
    rounds_case = subparsers.add_parser("rounds-case")
    rounds_case.add_argument("--input", type=Path,
                             default=Path("data/variante_2.json"))
    rounds_case.add_argument("--rule", type=int, choices=(2, 3),
                             required=True)
    args = parser.parse_args()
    if args.command == "demo":
        allocation = greedy_allocate(
            [[8, 6, 3], [7, 5, 1], [4, 4, 2]], budget=5
        )
        coverage = [{0, 1, 2}, {2, 3}, {1, 3, 4}, {0, 4}]
        utility = maximum_coverage_utility(coverage)
        print("Asignación:", allocation)
        print("Selección greedy:", greedy_select(4, 2, utility))
        print("Óptimo exacto:", brute_force_select(4, 2, utility))
    elif args.command == "experiment":
        print(f"Resultados escritos en {run_experiment(args.output, repetitions=args.repetitions)}")
    elif args.command == "case":
        print(f"Caso escrito en {run_case(args.input, args.output)}")
    elif args.command == "g2-experiment":
        print(f"Mediciones G2 escritas en {run_g2_experiment(args.output, repetitions=args.repetitions)}")
    elif args.command == "rounds-case":
        with args.input.open("r", encoding="utf-8") as file:
            case = json.load(file)
        result = simulate_rounds_case(case, args.rule)
        if args.rule == 2:
            print("Planes:", result["planes"], "Gana:", result["gana"])
        elif args.rule == 3:
            print("Presupuesto por grupo:", result["presupuestos_grupo"])
            print("Grupos:", result["grupos"], "Gana:", result["gana"])
        plan = result["resultado"]
        print(f"Regla {args.rule}: cobertura={plan['cobertura']}, "
              f"utilidad del presupuesto={plan['utilidad']}, "
              f"gasto={plan['gastado']}")
        for row in plan["rondas"]:
            participants = ",".join(row["participantes"]) or "ninguno"
            print(f"R{row['ronda']}: {participants}; cobertura={row['cobertura']}; "
                  f"gasto={row['gasto']}/{row['planeado']}; utilidad={row['utilidad']}")
            if row["fallas"]:
                print("  Fallaron:", ",".join(row["fallas"]))
    else:
        coverage = [{0, 1, 2}, {1, 3}, {2, 3}]
        costs = [1.0, 2.0, 1.5]
        budgeted = greedy_budgeted_select(coverage, costs, 3.0)
        rounds_uniform = budgeted_rounds(coverage, [1.0, 2.0, 1.5], 6.0,
                                         3, 0.2, seed=2026,
                                         mode="uniform")
        rounds_concentrated = budgeted_rounds(coverage, [1.0, 2.0, 1.5], 6.0,
                                              3, 0.2, seed=2026,
                                              mode="concentrated")
        graph = competitive_graph_allocate([[0, 6, 7], [0, 5, 9]],
                                           [{1}, {0}], 2, 1.0)
        additive = additive_graph_allocate(
            [[8, 6, 3], [7, 5, 1], [4, 4, 2]],
            [{1}, {0, 2}, {1}], 5, 0.5
        )
        text = ("G2 presupuesto=" + str(budgeted) + "\n"
                "G2 rondas uniformes=" + str(rounds_uniform) + "\n"
                "G2 rondas concentradas=" + str(rounds_concentrated) + "\n"
                "G2 grafo control=" + str(graph) + "\n"
                "G2 grafo aditivo=" + str(additive) + "\n")
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(text, encoding="utf-8")

        trace_path = args.output.parent / "g2_budget_round_trace.csv"
        with trace_path.open("w", newline="", encoding="utf-8") as file:
            writer = csv.writer(file)
            writer.writerow(["mode", "round", "available_budget", "selected",
                             "utility", "spent", "failed_nodes"])
            for result in (rounds_uniform, rounds_concentrated):
                for row in result.rounds:
                    writer.writerow([result.mode, row.round_number,
                                     row.available_budget,
                                     ";".join(map(str, row.selected)),
                                     row.utility, row.spent,
                                     ";".join(map(str, row.failed_nodes))])

        cost_trace_path = args.output.parent / "g2_cost_trace.csv"
        with cost_trace_path.open("w", newline="", encoding="utf-8") as file:
            writer = csv.writer(file)
            writer.writerow(["solution", "selected", "utility", "spent"])
            writer.writerow(["density_greedy",
                             ";".join(map(str, budgeted.greedy_selected)),
                             budgeted.greedy_utility,
                             sum(costs[node] for node in budgeted.greedy_selected)])
            writer.writerow(["best_individual",
                             ";".join(map(str, budgeted.single_selected)),
                             budgeted.single_utility,
                             sum(costs[node] for node in budgeted.single_selected)])
            writer.writerow(["winner", ";".join(map(str, budgeted.selected)),
                             budgeted.utility, budgeted.spent])

        print(text, end="")


if __name__ == "__main__":
    main()
