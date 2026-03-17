from dataclasses import dataclass
from typing import Dict, List, Tuple

@dataclass
class Scenario:
    regions: List[str]
    centres: List[str]
    demandes: Dict[str, float]
    capacites: Dict[str, float]
    couts: Dict[Tuple[str, str], float]

class ValidationError(ValueError):
    pass

def valider_scenario(s: Scenario) -> None:
    if not s.regions or not s.centres:
        raise ValidationError("Listes régions/centres vides.")
    for v in list(s.demandes.values()) + list(s.capacites.values()) + list(s.couts.values()):
        if v < 0:
            raise ValidationError("Valeurs négatives interdites.")
    for r in s.regions:
        if r not in s.demandes:
            raise ValidationError(f"Demande manquante pour {r}.")
    for c in s.centres:
        if c not in s.capacites:
            raise ValidationError(f"Capacité manquante pour {c}.")
    for c in s.centres:
        for r in s.regions:
            if (c, r) not in s.couts:
                raise ValidationError(f"Coût manquant pour couple {c}-{r}.")

def scenario_defaut() -> Scenario:
    regions = ["R1", "R2", "R3", "R4"]
    centres = ["C1", "C2", "C3"]
    demandes = {"R1": 1200, "R2": 900, "R3": 700, "R4": 600}
    capacites = {"C1": 1500, "C2": 1200, "C3": 1000}
    couts = {
        ("C1", "R1"): 5, ("C1", "R2"): 6, ("C1", "R3"): 7, ("C1", "R4"): 8,
        ("C2", "R1"): 4, ("C2", "R2"): 5, ("C2", "R3"): 6, ("C2", "R4"): 7,
        ("C3", "R1"): 6, ("C3", "R2"): 4, ("C3", "R3"): 5, ("C3", "R4"): 6,
    }
    s = Scenario(regions, centres, demandes, capacites, couts)
    valider_scenario(s)
    return s


def scenario_scale(s: Scenario, demande_pct: float = 100.0, capacite_pct: float = 100.0, cout_pct: float = 100.0) -> Scenario:
    """Crée une variante de scénario en appliquant des pourcentages (sensibilité/scénario B)."""
    if demande_pct <= 0 or capacite_pct <= 0 or cout_pct <= 0:
        raise ValidationError("Les pourcentages doivent être positifs.")
    demandes = {r: v * demande_pct / 100.0 for r, v in s.demandes.items()}
    capacites = {c: v * capacite_pct / 100.0 for c, v in s.capacites.items()}
    couts = {(c, r): v * cout_pct / 100.0 for (c, r), v in s.couts.items()}
    s2 = Scenario(list(s.regions), list(s.centres), demandes, capacites, couts)
    valider_scenario(s2)
    return s2