# PaperPusher

Daily arxiv digest emails, scored by relevance using Claude. Fetches papers matching your keywords, ranks them against your research profile, and sends a styled HTML email. On Fridays, includes a "weekly top 3" summary. Each email also features a random animal fact, because why not.

## Usage

```bash
# 1. Fetch, score, and save today's papers
python compile.py

# 2. Send the email
python send.py

# Send a test email (only to yourself)
python send.py --test
```

Run both daily via cron or similar. `compile.py` saves results to `data/daily/{date}.json`, which `send.py` reads to build and send the email. Papers are automatically deduplicated against yesterday's run.

## Setup

### Requirements

- Python 3.10+
- [Claude CLI](https://docs.anthropic.com/en/docs/claude-code) installed and authenticated
- A Gmail account with an [app password](https://support.google.com/accounts/answer/185833)

Install dependencies:

```bash
pip install arxiv requests beautifulsoup4 jinja2 pyyaml
```

### Config

Create a `config.yaml` in the project root:

```yaml
arxiv:
  categories:
    - cs.AI
    - cs.LG
    # arxiv category codes to search
  keywords:
    - sim-to-real
    - dexterous manipulation
    # papers must match at least one keyword in title/abstract

research_description: >
  A short paragraph describing your research interests.
  Claude uses this to score each paper's relevance (1-10).

relevance_threshold: 5
# papers scoring below this are excluded from the email

recipients:
  - alice@example.com
  - bob@example.com

smtp:
  email: yourbot@gmail.com
  app_password: xxxx xxxx xxxx xxxx
  # Gmail app password (not your account password)

animal_fact_urls:
  - https://www.discoverwildlife.com/animal-facts/facts-about-animals
  - https://factanimal.com/animal-facts/
  - https://kids.nationalgeographic.com/animals
  # optional - sources to scrape for animal facts
  # falls back to a built-in list if omitted or scraping fails
```

#### Field reference

| Field | Required | Description |
|---|---|---|
| `arxiv.categories` | yes | List of arxiv category codes (e.g. `cs.AI`, `cs.RO`) |
| `arxiv.keywords` | yes | Papers must match at least one keyword in title or abstract |
| `research_description` | yes | Free-text description of your research — drives Claude's relevance scoring |
| `relevance_threshold` | no | Minimum score (1-10) to include a paper. Default: `5` |
| `recipients` | yes | Email addresses to send the digest to |
| `smtp.email` | yes | Gmail address to send from |
| `smtp.app_password` | yes | Gmail app password (generate at [myaccount.google.com](https://myaccount.google.com/apppasswords)) |
| `animal_fact_urls` | no | URLs to scrape for animal facts. Supported sites: discoverwildlife.com, factanimal.com, kids.nationalgeographic.com |
