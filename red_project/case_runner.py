"""Ejecución reproducible de casos externos con trazas docentes."""

from __future__ import annotations

import csv
import json
import math
from pathlib import Path
from typing import Any

from .allocation import greedy_allocate
from .selection import (brute_force_select, greedy_select,
                        maximum_coverage_utility)


def load_case(path: Path) -> dict[str, Any]:
    with path.open("r", encoding="utf-8") as file:
        data = json.load(file)
    if not isinstance(data, dict):
        raise ValueError("la entrada debe ser un objeto JSON")
    required = {"name", "allocation", "selection"}
    missing = required - data.keys()
    if missing:
        raise ValueError(f"faltan claves: {', '.join(sorted(missing))}")
    return data


def run_case(input_path: Path, output_dir: Path) -> Path:
    data = load_case(input_path)
    allocation_data = data["allocation"]
    selection_data = data["selection"]

    marginals = allocation_data["marginals"]
    budget = allocation_data["budget"]
    allocation = greedy_allocate(marginals, budget)

    node_count = selection_data["node_count"]
    k = selection_data["k"]
    coverage = [set(items) for items in selection_data["coverage"]]
    if len(coverage) != node_count:
        raise ValueError("node_count no coincide con coverage")

    output_dir.mkdir(parents=True, exist_ok=True)

    allocation_trace: list[dict[str, Any]] = []
    amounts = [0] * len(marginals)
    utility = 0.0
    heap: list[tuple[float, int, int]] = []
    import heapq
    for node, row in enumerate(marginals):
        if row:
            heapq.heappush(heap, (-row[0], node, 0))
    for step in range(1, budget + 1):
        if not heap:
            break
        negative_gain, node, position = heapq.heappop(heap)
        gain = -negative_gain
        amounts[node] += 1
        utility += gain
        allocation_trace.append({
            "step": step,
            "node": node,
            "unit": amounts[node],
            "marginal_gain": gain,
            "utility_acumulada": utility,
        })
        next_position = position + 1
        if next_position < len(marginals[node]):
            heapq.heappush(heap, (-marginals[node][next_position], node,
                                 next_position))

    with (output_dir / "allocation_trace.csv").open("w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=["step", "node", "unit", "marginal_gain", "utility_acumulada"])
        writer.writeheader()
        writer.writerows(allocation_trace)

    utility_function = maximum_coverage_utility(coverage)
    greedy = greedy_select(node_count, k, utility_function)
    exact = brute_force_select(node_count, k, utility_function)

    marginal_rows: list[dict[str, Any]] = []
    selected: set[int] = set()
    selected_utility = 0.0
    for step in range(1, k + 1):
        candidates = []
        for node in range(node_count):
            if node in selected:
                continue
            candidate_value = utility_function(frozenset(selected | {node}))
            gain = candidate_value - selected_utility
            candidates.append((node, gain, candidate_value))
        if not candidates:
            break
        node, gain, candidate_value = max(candidates, key=lambda item: (item[1], -item[0]))
        selected.add(node)
        selected_utility = candidate_value
        marginal_rows.append({
            "step": step,
            "node": node,
            "ganancia_marginal": gain,
            "coverage_acumulada": selected_utility,
        })

    with (output_dir / "selection_marginals.csv").open("w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=["step", "node", "ganancia_marginal", "coverage_acumulada"])
        writer.writeheader()
        writer.writerows(marginal_rows)

    budget_topes_ok = sum(allocation.amounts) <= budget
    allocation_topes_ok = all(amount <= len(row) for amount, row in zip(allocation.amounts, marginals))
    selection_cardinality_ok = len(greedy.selected) <= k
    selection_utility_ok = math.isclose(greedy.utility,
                                       utility_function(frozenset(greedy.selected)))
    exact_utility_ok = math.isclose(exact.utility,
                                   utility_function(frozenset(exact.selected)))

    with (output_dir / "selection.csv").open("w", newline="", encoding="utf-8") as file:
        writer = csv.writer(file)
        writer.writerow(["metodo", "nodos", "utilidad"])
        writer.writerow(["greedy", ";".join(map(str, greedy.selected)), greedy.utility])
        writer.writerow(["exacto", ";".join(map(str, exact.selected)), exact.utility])

    verification = {
        "case_name": data["name"],
        "node_count": node_count,
        "allocation": {
            "amounts": allocation.amounts,
            "utility": allocation.utility,
            "budget_limit_ok": budget_topes_ok,
            "node_caps_ok": allocation_topes_ok,
        },
        "selection": {
            "k": k,
            "greedy_selected": greedy.selected,
            "greedy_utility": greedy.utility,
            "exact_selected": exact.selected,
            "exact_utility": exact.utility,
            "cardinality_ok": selection_cardinality_ok,
            "greedy_utility_recomputed_ok": selection_utility_ok,
            "exact_utility_recomputed_ok": exact_utility_ok,
        },
        "all_checks_ok": all((budget_topes_ok, allocation_topes_ok,
                              selection_cardinality_ok,
                              selection_utility_ok, exact_utility_ok)),
    }
    with (output_dir / "verification.json").open("w", encoding="utf-8") as file:
        json.dump(verification, file, indent=2, ensure_ascii=False)

    with (output_dir / "input.json").open("w", encoding="utf-8") as file:
        json.dump(data, file, indent=2, ensure_ascii=False)

    return output_dir
