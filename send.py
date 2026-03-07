#!/usr/bin/env python3
"""Load today's compiled JSON and send email digest."""

import argparse
import json
from datetime import datetime
from pathlib import Path

import yaml

from lib.email_builder import build_email
from lib.gmail import send_email

ROOT = Path(__file__).parent
DATA_DIR = ROOT / "data" / "daily"


def load_config():
    with open(ROOT / "config.yaml") as f:
        return yaml.safe_load(f)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--test", action="store_true", help="Send only to willsumerfield@gmail.com")
    args = parser.parse_args()

    cfg = load_config()
    today = datetime.now().strftime("%Y-%m-%d")
    path = DATA_DIR / f"{today}.json"

    if not path.exists():
        print(f"No data for {today}. Run compile.py first.")
        return

    with open(path) as f:
        data = json.load(f)

    papers = data["papers"]
    weekly_top3 = data.get("weekly_top3", [])
    animal_fact = data.get("animal_fact", "No fact today!")
    date_str = datetime.now().strftime("%B %-d, %Y")

    html, plaintext = build_email(papers, animal_fact, date_str, weekly_top3)

    n = len(papers)
    subject = f"PaperPusher: {n} paper{'s' if n != 1 else ''} for {datetime.now().strftime('%b %-d')}"

    recipients = ["willsumerfield@gmail.com"] if args.test else cfg["recipients"]

    print(f"Sending to {recipients}...")
    send_email(
        sender=cfg["smtp"]["email"],
        app_password=cfg["smtp"]["app_password"],
        recipients=recipients,
        subject=subject,
        html=html,
        plaintext=plaintext,
    )
    print("Sent!")


if __name__ == "__main__":
    main()
