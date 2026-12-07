"""Variantes obligatorias: fallos entre rondas y externalidades de vecinos."""

from dataclasses import dataclass
import math
import random
from typing import Sequence

from .selection import (SelectionResult, SetUtility, greedy_budgeted_select,
                        greedy_select, maximum_coverage_utility)


@dataclass(frozen=True)
class RoundResult:
    rounds: tuple[SelectionResult, ...]
    total_utility: float


@dataclass(frozen=True)
class BudgetRound:
    round_number: int
    available_budget: float
    selected: tuple[int, ...]
    utility: float
    spent: float
    failed_nodes: tuple[int, ...] = ()


@dataclass(frozen=True)
class BudgetRoundResult:
    mode: str
    rounds: tuple[BudgetRound, ...]
    total_utility: float
    total_spent: float


@dataclass(frozen=True)
class GraphAllocationResult:
    amounts: tuple[int, ...]
    utility: float


def select_over_rounds(node_count: int, k: int, rounds: int,
                       utility: SetUtility, failure_probability: float,
                       seed: int = 0) -> RoundResult:
    """Selecciona en cada ronda, retirando nodos que fallan entre rondas."""
    if (not isinstance(rounds, int) or isinstance(rounds, bool) or rounds < 0
            or not math.isfinite(failure_probability)
            or not 0 <= failure_probability <= 1):
        raise ValueError("rondas y probabilidad de fallo no son válidas")
    rng = random.Random(seed)
    active = set(range(node_count))
    results: list[SelectionResult] = []
    for _ in range(rounds):
        available = sorted(active)
        local_utility = lambda chosen, available=available: utility(
            frozenset(available[index] for index in chosen)
        )
        local = greedy_select(len(available), min(k, len(available)),
                              local_utility)
        selected = tuple(available[index] for index in local.selected)
        result = SelectionResult(selected, utility(frozenset(selected)))
        results.append(result)
        active.difference_update(
            node for node in tuple(active) if rng.random() < failure_probability
        )
    return RoundResult(tuple(results), sum(item.utility for item in results))


def budgeted_rounds(coverage: Sequence[set[int]], costs: Sequence[float],
                    budget: float, rounds: int,
                    failure_probability: float, seed: int = 0,
                    mode: str = "uniform") -> BudgetRoundResult:
    """Selecciona en T rondas con presupuesto uniforme o concentrado."""
    if (len(coverage) != len(costs) or not math.isfinite(budget)
            or budget < 0 or rounds < 1
            or not isinstance(rounds, int) or isinstance(rounds, bool)
            or not math.isfinite(failure_probability)
            or not 0 <= failure_probability <= 1
            or mode not in {"uniform", "concentrated"}):
        raise ValueError("rondas presupuestadas no válidas")
    if any(not math.isfinite(cost) or cost <= 0 for cost in costs):
        raise ValueError("cada costo debe ser finito y positivo")

    rng = random.Random(seed)
    active = set(range(len(coverage)))
    remaining = float(budget)
    trace: list[BudgetRound] = []
    total_utility = 0.0
    total_spent = 0.0

    for round_number in range(1, rounds + 1):
        remaining_rounds = rounds - round_number + 1
        if mode == "uniform":
            planned = (remaining / remaining_rounds
                       if round_number < rounds else remaining)
        else:
            weights = remaining_rounds * (remaining_rounds + 1) // 2
            planned = remaining * remaining_rounds / weights
        available = sorted(active)
        local_coverage = [coverage[node] for node in available]
        local_costs = [costs[node] for node in available]
        local = greedy_budgeted_select(local_coverage, local_costs, planned)
        selected = tuple(available[index] for index in local.selected)
        utility = maximum_coverage_utility(coverage)(frozenset(selected))
        spent = local.spent
        remaining -= spent
        total_spent += spent
        total_utility += utility
        trace.append(BudgetRound(round_number, float(planned), selected,
                                 utility, spent))
        failed = tuple(node for node in tuple(active)
                       if rng.random() < failure_probability)
        active.difference_update(failed)
        trace[-1] = BudgetRound(round_number, float(planned), selected,
                                utility, spent, failed)

    return BudgetRoundResult(mode, tuple(trace), total_utility, total_spent)


def simulate_rounds_case(case: dict, rule: int) -> dict:
    """Compara gasto uniforme/concentrado o dos grupos en el caso JSON."""
    if rule not in (2, 3):
        raise ValueError("en esta versión están implementadas las reglas 2 y 3")
    p, nodes = case["parametros"], case["nodos"]
    failures = case["fallas"]["por_ronda"]
    by_id = {node["id"]: node for node in nodes}
    ids = [node["id"] for node in nodes]
    rounds, k, budget = (p["numero_rondas"],
                         p["cupo_participantes_por_ronda_k"],
                         p["presupuesto_ruido_B"])

    def cover(chosen):
        return len(set().union(*(set(by_id[i]["cubre"]) for i in chosen))) if chosen else 0

    def run(group, total, mode):
        active, used, rows = set(group), {i: 0 for i in group}, []
        remaining = total
        for t in range(rounds):
            left = rounds - t
            planned = (remaining if left == 1 else
                       (remaining + left - 1) // left if mode == "uniform" else
                       remaining * left // (left * (left + 1) // 2))
            available = [i for i in group if i in active and
                         used[i] < by_id[i]["presupuesto_total_nodo"]]
            sets = [set(by_id[i]["cubre"]) for i in available]
            picked = greedy_select(len(available), min(k, len(available)),
                                   maximum_coverage_utility(sets))
            chosen, allocation, utility, spent = {available[j] for j in picked.selected}, {}, 0, 0
            while spent < planned:
                able = [i for i in chosen if used[i] < by_id[i]["presupuesto_total_nodo"]]
                if not able:
                    break
                i = max(able, key=lambda x: (by_id[x]["utilidad"][used[x]+1] - by_id[x]["utilidad"][used[x]], x))
                gain = by_id[i]["utilidad"][used[i]+1] - by_id[i]["utilidad"][used[i]]
                allocation[i] = allocation.get(i, 0) + 1
                utility += gain; used[i] += 1; spent += 1
            failed = [i for i in failures[t] if i in active]
            rows.append({"ronda": t+1, "participantes": sorted(chosen),
                         "cobertura": cover(chosen), "gasto": spent,
                         "planeado": planned, "utilidad": utility,
                         "fallas": failed})
            active.difference_update(failed); remaining -= spent
        return {"modo": mode, "cobertura": sum(x["cobertura"] for x in rows),
                "utilidad": sum(x["utilidad"] for x in rows),
                "gastado": sum(x["gasto"] for x in rows), "rondas": rows}

    if rule == 2:
        plans = {m: run(ids, budget, m) for m in ("uniform", "concentrated")}
        winner = max(plans, key=lambda m: (plans[m]["cobertura"], plans[m]["utilidad"]))
        return {"regla": 2, "planes": {m: {k:v for k,v in r.items() if k != "rondas"}
                                         for m,r in plans.items()},
                "gana": winner, "resultado": plans[winner]}
    middle = (len(ids)+1)//2
    budgets = ((budget+1)//2, budget//2)
    groups = [run(ids[:middle], budgets[0], "uniform"),
              run(ids[middle:], budgets[1], "uniform")]
    winner = max(range(2), key=lambda j: (groups[j]["cobertura"], groups[j]["utilidad"]))
    return {"regla": 3, "presupuestos_grupo": budgets,
            "grupos": [{k:v for k,v in g.items() if k != "rondas"} for g in groups],
            "gana": winner+1, "resultado": groups[winner]}


def additive_graph_allocate(marginals: Sequence[Sequence[float]],
                            adjacency: Sequence[set[int]],
                            budget: int,
                            gamma: float = 0.0) -> GraphAllocationResult:
    """Asignación aditiva sobre un grafo; conserva el greedy óptimo cóncavo."""
    if len(marginals) != len(adjacency):
        raise ValueError("marginals y adjacency deben tener igual longitud")
    if not isinstance(budget, int) or isinstance(budget, bool) or budget < 0:
        raise ValueError("budget debe ser un entero no negativo")
    if not math.isfinite(gamma) or gamma < 0:
        raise ValueError("gamma debe ser finito y no negativo")
    for node in range(len(adjacency)):
        if any(neighbor < 0 or neighbor >= len(adjacency)
               for neighbor in adjacency[node]):
            raise ValueError("vecindario con índice inexistente")

    degrees = [len(adjacency[node]) for node in range(len(marginals))]
    amounts = [0] * len(marginals)
    heap: list[tuple[float, int, int]] = []
    from heapq import heappush, heappop
    for node, row in enumerate(marginals):
        if row:
            gain = row[0] + gamma * degrees[node]
            heappush(heap, (-gain, node, 0))

    for _ in range(budget):
        if not heap:
            break
        negative_gain, node, position = heappop(heap)
        amounts[node] += 1
        position += 1
        if position < len(marginals[node]):
            gain = marginals[node][position] + gamma * degrees[node]
            heappush(heap, (-gain, node, position))

    utility = sum(sum(row[:amounts[node]])
                  for node, row in enumerate(marginals))
    utility += gamma * sum(degrees[node] * amounts[node]
                           for node in range(len(marginals)))
    return GraphAllocationResult(tuple(amounts), float(utility))


def competitive_graph_allocate(marginals: Sequence[Sequence[float]],
                               adjacency: Sequence[set[int]],
                               budget: int,
                               gamma: float = 1.0) -> GraphAllocationResult:
    """Heurística competitiva: voraz, concentraciones individuales y mejora local."""
    if len(marginals) != len(adjacency):
        raise ValueError("marginals y adjacency deben tener igual longitud")
    if not isinstance(budget, int) or isinstance(budget, bool) or budget < 0:
        raise ValueError("budget debe ser un entero no negativo")
    if not math.isfinite(gamma) or gamma < 0:
        raise ValueError("gamma debe ser finito y no negativo")
    for node in range(len(adjacency)):
        if any(neighbor < 0 or neighbor >= len(adjacency)
               for neighbor in adjacency[node]):
            raise ValueError("vecindario con índice inexistente")

    def evaluate(amounts: tuple[int, ...]) -> float:
        base = sum(row[amounts[node]]
                   for node, row in enumerate(marginals)
                   if amounts[node] < len(row))
        penalty = sum(gamma * amounts[node] * amounts[neighbor]
                      * (amounts[node] + amounts[neighbor])
                      for node in range(len(adjacency))
                      for neighbor in adjacency[node]
                      if node < neighbor)
        return float(base - penalty)

    candidates: list[tuple[int, ...]] = []
    for node in range(len(marginals)):
        candidate = [0] * len(marginals)
        if len(marginals[node]) >= budget:
            candidate[node] = budget
            candidates.append(tuple(candidate))

    from heapq import heappush, heappop
    heap: list[tuple[float, int, int]] = []
    for node, row in enumerate(marginals):
        if len(row) > 1:
            heappush(heap, (-(row[1] - row[0]), node, 0))
    greedy_amounts = [0] * len(marginals)
    for _ in range(budget):
        if not heap:
            break
        negative_gain, node, position = heappop(heap)
        greedy_amounts[node] += 1
        position += 1
        if position + 1 < len(marginals[node]):
            marginal = marginals[node][position + 1] - marginals[node][position]
            heappush(heap, (-marginal, node, position))
    candidates.append(tuple(greedy_amounts))

    best = max(candidates, key=evaluate)
    improved = True
    while improved:
        improved = False
        best_value = evaluate(best)
        for source in range(len(best)):
            if best[source] == 0:
                continue
            for target in range(len(best)):
                if source == target:
                    continue
                neighbor = list(best)
                neighbor[source] -= 1
                neighbor[target] += 1
                neighbor_tuple = tuple(neighbor)
                if evaluate(neighbor_tuple) > best_value:
                    best = neighbor_tuple
                    best_value = evaluate(best)
                    improved = True
                    break
            if improved:
                break

    return GraphAllocationResult(best, evaluate(best))


def neighborhood_utility(base_utility: SetUtility,
                         neighbors: Sequence[set[int]],
                         influence: float) -> SetUtility:
    """Añade una penalización/beneficio por vecinos de los seleccionados."""
    if (len(neighbors) == 0 or any(
            node < 0 or node >= len(neighbors)
            for adjacency in neighbors for node in adjacency
    ) or not math.isfinite(influence) or influence < 0):
        raise ValueError("vecindario e influencia no son válidos")

    def utility(selected: frozenset[int]) -> float:
        value = base_utility(selected)
        affected = {neighbor for node in selected for neighbor in neighbors[node]}
        return value + influence * len(affected)
    return utility
