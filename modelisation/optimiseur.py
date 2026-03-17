import pulp
from donnees.charge_donnees import Scenario, ValidationError, valider_scenario

class ResolutionError(RuntimeError):
    pass


def resoudre_lp(
    scenario: Scenario,
    ratio_max_centre: float | None = None,
    reserve_capacite_pct: float = 0.0,
):
    """Résout le PL d'affectation avec contraintes optionnelles.

    - ratio_max_centre : part max (0-1) de la demande totale qu'un centre peut traiter.
    - reserve_capacite_pct : pourcentage de capacité réservé (réduction des capacités utilisables).
    """

    valider_scenario(scenario)
    if reserve_capacite_pct < 0 or reserve_capacite_pct >= 100:
        raise ValidationError("Le pourcentage de réserve doit être entre 0 et 100.")

    prob = pulp.LpProblem("Affectation", pulp.LpMinimize)
    total_demande = sum(scenario.demandes.values())

    x = pulp.LpVariable.dicts(
        "flux",
        ((c, r) for c in scenario.centres for r in scenario.regions),
        lowBound=0,
        cat=pulp.LpContinuous,
    )

    prob += pulp.lpSum(
        scenario.couts[(c, r)] * x[(c, r)] for c in scenario.centres for r in scenario.regions
    )

    for r in scenario.regions:
        prob += pulp.lpSum(x[(c, r)] for c in scenario.centres) == scenario.demandes[r]

    capacites_reelles = {
        c: scenario.capacites[c] * (1 - reserve_capacite_pct / 100.0)
        for c in scenario.centres
    }
    for c in scenario.centres:
        prob += pulp.lpSum(x[(c, r)] for r in scenario.regions) <= capacites_reelles[c]

    if ratio_max_centre is not None:
        if ratio_max_centre <= 0 or ratio_max_centre > 1:
            raise ValidationError("ratio_max_centre doit être dans ]0,1].")
        limite = total_demande * ratio_max_centre
        for c in scenario.centres:
            prob += pulp.lpSum(x[(c, r)] for r in scenario.regions) <= limite

    status = prob.solve(pulp.PULP_CBC_CMD(msg=False))
    if pulp.LpStatus[status] != "Optimal":
        raise ResolutionError(f"Résolution échouée : {pulp.LpStatus[status]}")

    solution = {(c, r): x[(c, r)].value() for c in scenario.centres for r in scenario.regions}
    cout_total = pulp.value(prob.objective)
    return solution, cout_total