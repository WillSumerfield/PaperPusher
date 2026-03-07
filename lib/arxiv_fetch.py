import arxiv
import re
from datetime import datetime, timedelta, timezone


def fetch_papers(categories: list[str], keywords: list[str]) -> list[dict]:
    """Fetch arxiv papers from past 24h in given categories, pre-filter by keywords."""
    query = " OR ".join(f"cat:{cat}" for cat in categories)

    client = arxiv.Client()
    search = arxiv.Search(
        query=query,
        max_results=200,
        sort_by=arxiv.SortCriterion.SubmittedDate,
        sort_order=arxiv.SortOrder.Descending,
    )

    cutoff = datetime.now(timezone.utc) - timedelta(hours=36)  # 36h to catch timezone edge cases
    pattern = re.compile("|".join(re.escape(kw) for kw in keywords), re.IGNORECASE)

    papers = []
    for result in client.results(search):
        if result.published.replace(tzinfo=timezone.utc) < cutoff:
            break

        text = f"{result.title} {result.summary}"
        if not pattern.search(text):
            continue

        papers.append({
            "id": result.entry_id,
            "title": " ".join(result.title.split()),
            "authors": [a.name for a in result.authors],
            "abstract": result.summary,
            "url": result.entry_id,
            "published": result.published.isoformat(),
        })

    return papers
