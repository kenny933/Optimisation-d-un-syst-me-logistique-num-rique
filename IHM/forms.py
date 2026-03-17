from django import forms
from donnees.charge_donnees import scenario_defaut

class ScenarioForm(forms.Form):
    def __init__(self, *args, **kwargs):
        s = scenario_defaut()
        super().__init__(*args, **kwargs)
        for r, val in s.demandes.items():
            self.fields[f"demande_{r}"] = forms.FloatField(min_value=0, initial=val, label=f"Demande {r}")
        for c, val in s.capacites.items():
            self.fields[f"capacite_{c}"] = forms.FloatField(min_value=0, initial=val, label=f"Capacité {c}")
        for c in s.centres:
            for r in s.regions:
                self.fields[f"cout_{c}_{r}"] = forms.FloatField(min_value=0, initial=s.couts[(c, r)], label=f"Coût {c}-{r}")

        # Scénario B (analyse de sensibilité) : facteurs en pourcentage
        self.fields["scenarioB_demande_pct"] = forms.FloatField(
            min_value=1, initial=100, label="Scénario B - demandes (%)"
        )
        self.fields["scenarioB_capacite_pct"] = forms.FloatField(
            min_value=1, initial=100, label="Scénario B - capacités (%)"
        )
        self.fields["scenarioB_cout_pct"] = forms.FloatField(
            min_value=1, initial=100, label="Scénario B - coûts (%)"
        )

        # Contraintes supplémentaires (partie F)
        self.fields["ratio_max_centre"] = forms.FloatField(
            min_value=0.01,
            max_value=1.0,
            initial=1.0,
            label="Part max par centre (0-1)",
            help_text="Fraction de la demande totale qu'un centre peut traiter",
        )
        self.fields["reserve_capacite_pct"] = forms.FloatField(
            min_value=0,
            max_value=90,
            initial=0,
            label="Réserve de capacité (%)",
            help_text="Capacité indisponible (réserve).",
        )