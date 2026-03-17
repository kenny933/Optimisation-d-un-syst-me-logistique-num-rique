import base64
from django.shortcuts import render
from donnees.charge_donnees import Scenario, ValidationError, scenario_scale
from modelisation.optimiseur import resoudre_lp, ResolutionError
from visualisation.graphiques import figure_flux, figure_capacites
from visualisation.export import export_csv
from .forms import ScenarioForm

def _build_scenario_from_form(form):
    centres = ["C1", "C2", "C3"]
    regions = ["R1", "R2", "R3", "R4"]
    demandes = {r: form.cleaned_data[f"demande_{r}"] for r in regions}
    capacites = {c: form.cleaned_data[f"capacite_{c}"] for c in centres}
    couts = {(c, r): form.cleaned_data[f"cout_{c}_{r}"] for c in centres for r in regions}
    return Scenario(regions, centres, demandes, capacites, couts)

def home(request):
    form = ScenarioForm(request.POST or None)
    ctx = {"form": form}
    if request.method == "POST" and form.is_valid():
        try:
            scenario = _build_scenario_from_form(form)
            ratio_max = form.cleaned_data["ratio_max_centre"]
            reserve_pct = form.cleaned_data["reserve_capacite_pct"]

            # Scénario A (base)
            sol_A, cout_A = resoudre_lp(scenario, ratio_max_centre=ratio_max, reserve_capacite_pct=reserve_pct)

            # Scénario B (sensibilité) à partir des facteurs
            scenB = scenario_scale(
                scenario,
                demande_pct=form.cleaned_data["scenarioB_demande_pct"],
                capacite_pct=form.cleaned_data["scenarioB_capacite_pct"],
                cout_pct=form.cleaned_data["scenarioB_cout_pct"],
            )
            sol_B, cout_B = resoudre_lp(scenB, ratio_max_centre=ratio_max, reserve_capacite_pct=reserve_pct)
            csv_B = export_csv(sol_B, cout_B)

            # Analyse de sensibilité rapide (+10% sur un paramètre)
            variations = []
            for label, scen_var in [
                ("Capacités +10%", scenario_scale(scenario, capacite_pct=110)),
                ("Demandes +10%", scenario_scale(scenario, demande_pct=110)),
                ("Coûts +10%", scenario_scale(scenario, cout_pct=110)),
            ]:
                try:
                    _, cout_var = resoudre_lp(scen_var, ratio_max_centre=ratio_max, reserve_capacite_pct=reserve_pct)
                    variations.append((label, cout_var))
                except (ValidationError, ResolutionError) as e:  # feas may fail
                    variations.append((label, str(e)))

            csv_A = export_csv(sol_A, cout_A)
            csv_uri_A = "data:text/csv;base64," + base64.b64encode(csv_A.encode("utf-8")).decode("ascii")
            csv_uri_B = "data:text/csv;base64," + base64.b64encode(csv_B.encode("utf-8")).decode("ascii")

            ctx.update({
                "solution": sol_A,
                "cout_total": cout_A,
                "flux_png": figure_flux(sol_A, scenario.centres, scenario.regions),
                "cap_png": figure_capacites(sol_A, scenario.centres, scenario.regions, scenario.capacites),
                "csv_data": csv_A,
                "csv_uri_A": csv_uri_A,
                "solution_b": sol_B,
                "cout_b": cout_B,
                "flux_png_b": figure_flux(sol_B, scenB.centres, scenB.regions),
                "cap_png_b": figure_capacites(sol_B, scenB.centres, scenB.regions, scenB.capacites),
                "csv_data_b": csv_B,
                "csv_uri_B": csv_uri_B,
                "variations": variations,
                "reserve_capacite_pct": reserve_pct,
                "ratio_max_centre": ratio_max,
            })
        except (ValidationError, ResolutionError) as e:
            ctx["error"] = str(e)
    return render(request, "IHM/home.html", ctx)