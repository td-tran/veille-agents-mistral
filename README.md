# veille-agents-mistral

Projet de veille automatisée avec trois agents (Python, zéro dépendance) :

| Agent | Rôle | Sortie |
|---|---|---|
| `agents/veille_ia.py` | Veille IA (releases Mistral AI, Hugging Face, OpenAI, Google Research, MIT Tech Review, arXiv) | `data/veille_ia.json` |
| `agents/veille_cyber.py` | Veille cybersécurité (CERT-FR, CERT-FR Alertes, CISA, BleepingComputer, The Hacker News, Krebs) | `data/veille_cybersecurite.json` |
| `agents/veille_html.py` | Génère la veille HTML dans `veille/` avec `index.html` pointant vers chaque veille | `veille/index.html`, `veille/veille_ia.html`, `veille/veille_cybersecurite.html` |

## Exécution automatique

Le workflow GitHub Actions [`.github/workflows/veille.yml`](.github/workflows/veille.yml) lance les trois agents **tous les lundi à 9h00 UTC** (cron `0 9 * * 1`, soit 10h/11h heure de Paris selon la saison) et commit le résultat dans `data/` et `veille/`. Il peut aussi être déclenché manuellement depuis l'onglet **Actions** (`workflow_dispatch`).

## Exécution manuelle en local

```bash
python -m agents.orchestrateur
```

L'orchestrateur lance la veille IA, la veille cybersécurité, puis ne génère le HTML dans `veille/` que si des fichiers `data/veille_*.json` sont présents. Les agents individuels restent lançables séparément (`python -m agents.veille_ia`, etc.). Ouvrir ensuite `veille/index.html` dans un navigateur.

## Ajouter une source

Éditer la liste `FEEDS` dans `agents/veille_ia.py` ou `agents/veille_cyber.py` (flux RSS 2.0 ou Atom). Les flux en erreur sont ignorés sans faire échouer la veille.

## Structure

```
agents/            # orchestrateur + les trois agents (bibliothèque standard uniquement)
data/              # sorties JSON des veilles
veille/            # pages HTML générées (index.html + une page par veille)
.github/workflows/ # planification lundi 9h
```
