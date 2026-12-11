from agents.common import collect

FEEDS = [
    ("Mistral AI (releases GitHub)", "https://github.com/mistralai/mistral-common/releases.atom"),
    ("Hugging Face", "https://huggingface.co/blog/feed.xml"),
    ("OpenAI", "https://openai.com/blog/rss.xml"),
    ("Google Research", "https://research.google/blog/rss/"),
    ("MIT Technology Review", "https://www.technologyreview.com/feed/"),
    ("arXiv cs.AI", "https://arxiv.org/rss/cs.AI"),
]

if __name__ == "__main__":
    collect(FEEDS, topic="ia")
