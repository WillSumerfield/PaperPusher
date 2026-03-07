#!/usr/bin/env python3
"""Fetch arxiv papers, score with Claude, save daily JSON."""

import json
import os
from datetime import datetime, timedelta
from pathlib import Path

import yaml

from lib.arxiv_fetch import fetch_papers
from lib.claude_rank import score_and_summarize, rank_weekly_top3
from lib.animal_facts import get_animal_fact

ROOT = Path(__file__).parent
DATA_DIR = ROOT / "data" / "daily"
DATA_DIR.mkdir(parents=True, exist_ok=True)


def load_config():
    with open(ROOT / "config.yaml") as f:
        return yaml.safe_load(f)


def main():
    cfg = load_config()
    today = datetime.now().strftime("%Y-%m-%d")
    is_friday = datetime.now().weekday() == 4

    print(f"[{today}] Fetching arxiv papers...")
    papers = fetch_papers(cfg["arxiv"]["categories"], cfg["arxiv"]["keywords"])
    print(f"  Found {len(papers)} keyword-matched papers")

    # Deduplicate against yesterday
    yesterday = (datetime.now() - timedelta(days=1)).strftime("%Y-%m-%d")
    yesterday_path = DATA_DIR / f"{yesterday}.json"
    if yesterday_path.exists():
        with open(yesterday_path) as f:
            prev_ids = {p["id"] for p in json.load(f).get("papers", [])}
        papers = [p for p in papers if p["id"] not in prev_ids]
        print(f"  {len(papers)} after dedup vs yesterday")

    threshold = cfg.get("relevance_threshold", 5)
    print("  Scoring with Claude...")
    scored = score_and_summarize(papers, cfg["research_description"], threshold)
    print(f"  {len(scored)} papers above threshold {threshold}")

    # Weekly top 3 on Fridays
    weekly_top3 = []
    if is_friday:
        week_papers = []
        for i in range(7):
            day = (datetime.now() - timedelta(days=i)).strftime("%Y-%m-%d")
            path = DATA_DIR / f"{day}.json"
            if path.exists():
                with open(path) as f:
                    data = json.load(f)
                    week_papers.extend(data.get("papers", []))

        # Include today's papers
        week_papers.extend(scored)

        if week_papers:
            print("  Friday: ranking weekly top 3...")
            weekly_top3 = rank_weekly_top3(week_papers, cfg["research_description"])

    print("  Fetching animal fact...")
    animal_fact = get_animal_fact(cfg.get("animal_fact_urls", []))

    output = {
        "date": today,
        "papers": scored,
        "weekly_top3": weekly_top3,
        "animal_fact": animal_fact,
    }

    out_path = DATA_DIR / f"{today}.json"
    with open(out_path, "w") as f:
        json.dump(output, f, indent=2)

    print(f"  Saved to {out_path}")
    print(f"  {len(scored)} papers, {len(weekly_top3)} weekly top")


if __name__ == "__main__":
    main()
