import io
import base64
import matplotlib.pyplot as plt
import pandas as pd

def figure_flux(solution, centres, regions):
    df = pd.DataFrame(
        {(c, r): solution[(c, r)] for c in centres for r in regions},
        index=[0]
    )
    # df columns are multi-index; rebuild for stacked bars
    data = {r: [solution[(c, r)] for c in centres] for r in regions}
    fig, ax = plt.subplots(figsize=(6, 4))
    bottom = [0] * len(centres)
    for r in regions:
        ax.bar(centres, data[r], bottom=bottom, label=r)
        bottom = [b + v for b, v in zip(bottom, data[r])]
    ax.set_ylabel("Requêtes")
    ax.set_title("Répartition des flux par centre")
    ax.legend()
    return _to_base64(fig)

def figure_capacites(solution, centres, regions, capacites):
    utilisation = []
    for c in centres:
        utilisation.append(sum(solution[(c, r)] for r in regions))
    fig, ax = plt.subplots(figsize=(6, 4))
    ax.bar(centres, capacites.values(), color="lightgray", label="Capacité")
    ax.bar(centres, utilisation, color="steelblue", label="Utilisation")
    ax.set_title("Utilisation des capacités")
    ax.legend()
    return _to_base64(fig)

def _to_base64(fig):
    buf = io.BytesIO()
    fig.tight_layout()
    fig.savefig(buf, format="png")
    plt.close(fig)
    buf.seek(0)
    return base64.b64encode(buf.read()).decode("ascii")