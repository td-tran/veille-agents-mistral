import subprocess
import sys
from pathlib import Path

from agents.common import DATA_DIR

COLLECTEURS = ["agents.veille_ia", "agents.veille_cyber"]
GENERATEUR_HTML = "agents.veille_html"


def run_module(module):
    print(f"=== Lancement de {module} ===", flush=True)
    return subprocess.run([sys.executable, "-m", module]).returncode


def main():
    echecs = [m for m in COLLECTEURS if run_module(m) != 0]
    if echecs:
        print(f"Agents en échec: {echecs}")

    jsons = sorted(DATA_DIR.glob("veille_*.json")) if DATA_DIR.is_dir() else []
    if not jsons:
        print("Aucun fichier veille_*.json présent, génération HTML annulée.")
        return 1

    print(f"JSON présents: {[p.name for p in jsons]}")
    if run_module(GENERATEUR_HTML) != 0:
        print("Échec de la génération HTML.")
        return 1

    if echecs:
        print(f"Terminé avec des avertissements: {echecs}")
    else:
        print("Veille terminée avec succès.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
