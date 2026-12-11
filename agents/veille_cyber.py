from agents.common import collect

FEEDS = [
    ("CERT-FR", "https://www.cert.ssi.gouv.fr/feed/"),
    ("CERT-FR Alertes", "https://www.cert.ssi.gouv.fr/alerte/feed/"),
    ("CISA Alerts", "https://www.cisa.gov/cybersecurity-advisories/all.xml"),
    ("BleepingComputer", "https://www.bleepingcomputer.com/feed/"),
    ("The Hacker News", "https://thehackernews.com/feeds/posts/default"),
    ("Krebs on Security", "https://krebsonsecurity.com/feed/"),
]

if __name__ == "__main__":
    collect(FEEDS, topic="cybersecurite")
