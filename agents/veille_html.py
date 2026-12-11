import json
from datetime import datetime, timezone
from html import escape
from pathlib import Path

from agents.common import DATA_DIR, VEILLE_DIR

TOPIC_LABELS = {
    "ia": "Veille IA",
    "cybersecurite": "Veille Cybersécurité",
}

CSS = """
:root { color-scheme: light dark; }
* { box-sizing: border-box; }
body { font-family: system-ui, -apple-system, "Segoe UI", sans-serif; margin: 0;
       background: #f4f5f7; color: #1c1e21; }
.dark body, body { background: #f4f5f7; }
header { background: #2b2f36; color: #fff; padding: 1.5rem 2rem; }
header h1 { margin: 0; font-size: 1.4rem; }
header p { margin: .3rem 0 0; opacity: .8; font-size: .9rem; }
main { max-width: 960px; margin: 2rem auto; padding: 0 1rem; }
.cards { display: grid; grid-template-columns: repeat(auto-fit, minmax(260px, 1fr)); gap: 1rem; }
.card { background: #fff; border-radius: 10px; padding: 1.2rem 1.4rem; text-decoration: none;
        color: inherit; box-shadow: 0 1px 3px rgba(0,0,0,.12); transition: transform .15s ease; }
.card:hover { transform: translateY(-3px); }
.card h2 { margin: 0 0 .4rem; font-size: 1.15rem; color: #4a3aff; }
.card p { margin: 0; font-size: .9rem; opacity: .75; }
article { background: #fff; border-radius: 10px; padding: 1rem 1.4rem; margin-bottom: 1rem;
          box-shadow: 0 1px 3px rgba(0,0,0,.12); }
article h2 { margin: 0 0 .3rem; font-size: 1.05rem; }
article h2 a { color: #1c1e21; text-decoration: none; }
article h2 a:hover { color: #4a3aff; text-decoration: underline; }
.meta { font-size: .8rem; opacity: .65; margin-bottom: .4rem; }
.summary { font-size: .92rem; line-height: 1.45; }
.back { display: inline-block; margin-bottom: 1.2rem; color: #4a3aff; text-decoration: none; font-size: .9rem; }
"""


def fmt_date(iso):
    if not iso:
        return "date inconnue"
    try:
        return datetime.fromisoformat(iso).strftime("%d/%m/%Y %H:%M UTC")
    except ValueError:
        return iso


def page(title, body):
    return (
        "<!DOCTYPE html>\n<html lang=\"fr\">\n<head>\n"
        '<meta charset="utf-8">\n'
        '<meta name="viewport" content="width=device-width, initial-scale=1">\n'
        f"<title>{escape(title)}</title>\n<style>{CSS}</style>\n"
        "</head>\n<body>\n"
        f"<header><h1>{escape(title)}</h1></header>\n"
        f"<main>\n{body}\n</main>\n</body>\n</html>\n"
    )


def load_veilles():
    veilles = []
    for path in sorted(DATA_DIR.glob("veille_*.json")):
        payload = json.loads(path.read_text(encoding="utf-8"))
        veilles.append(payload)
    return veilles


def render_index(veilles, generated_at):
    cards = []
    for v in veilles:
        label = TOPIC_LABELS.get(v["topic"], v["topic"])
        cards.append(
            f'<a class="card" href="veille_{escape(v["topic"])}.html">'
            f"<h2>{escape(label)}</h2>"
            f"<p>{v['count']} articles — généré le {escape(fmt_date(v['generated_at']))}</p>"
            "</a>"
        )
    body = (
        f'<p>Dernière génération : {escape(fmt_date(generated_at))}</p>\n'
        f'<div class="cards">{"".join(cards)}</div>'
    )
    return page("Veille hebdomadaire", body)


def render_topic(payload):
    label = TOPIC_LABELS.get(payload["topic"], payload["topic"])
    articles = []
    for item in payload["items"]:
        articles.append(
            "<article>"
            f'<h2><a href="{escape(item["link"])}" target="_blank" rel="noopener noreferrer">'
            f"{escape(item['title'])}</a></h2>"
            f'<div class="meta">{escape(item["source"])} — {escape(fmt_date(item.get("published")))}</div>'
            f'<div class="summary">{escape(item.get("summary", ""))}</div>'
            "</article>"
        )
    body = (
        '<a class="back" href="index.html">&larr; Retour à l\'index</a>\n'
        f"<p>{payload['count']} articles — généré le {escape(fmt_date(payload['generated_at']))}</p>\n"
        + "\n".join(articles)
    )
    return page(label, body)


def main():
    VEILLE_DIR.mkdir(exist_ok=True)
    veilles = load_veilles()
    if not veilles:
        print("Aucune veille JSON trouvée dans data/, rien à générer.")
        return
    generated_at = datetime.now(timezone.utc).isoformat()
    (VEILLE_DIR / "index.html").write_text(
        render_index(veilles, generated_at), encoding="utf-8"
    )
    for payload in veilles:
        (VEILLE_DIR / f"veille_{payload['topic']}.html").write_text(
            render_topic(payload), encoding="utf-8"
        )
    print(f"HTML généré dans {VEILLE_DIR} pour {len(veilles)} veilles: "
          + ", ".join(v["topic"] for v in veilles))


if __name__ == "__main__":
    main()
