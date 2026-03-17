import csv
from io import StringIO

def export_csv(solution, cout_total):
    output = StringIO()
    writer = csv.writer(output)
    writer.writerow(["Centre", "Région", "Flux"])
    for (c, r), v in solution.items():
        writer.writerow([c, r, v])
    writer.writerow([])
    writer.writerow(["Coût total", cout_total])
    return output.getvalue()