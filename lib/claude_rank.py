import json
import anthropic


def score_and_summarize(papers: list[dict], research_description: str, threshold: int = 5) -> list[dict]:
    """Score papers for relevance and summarize. Returns papers above threshold."""
    if not papers:
        return []

    client = anthropic.Anthropic()

    papers_text = ""
    for i, p in enumerate(papers):
        papers_text += f"\n---\nPAPER {i}:\nTitle: {p['title']}\nAbstract: {p['abstract']}\n"

    response = client.messages.create(
        model="claude-haiku-4-5",
        max_tokens=4096,
        messages=[{
            "role": "user",
            "content": f"""Rate each paper's relevance (1-10) to this research profile and write a 2-3 sentence summary (content, methods, findings).

RESEARCH PROFILE:
{research_description}

PAPERS:
{papers_text}

Respond as JSON array: [{{"index": 0, "score": 7, "summary": "..."}}, ...]
Only valid JSON, no other text."""
        }],
    )

    raw = response.content[0].text.strip()
    # Handle markdown code blocks
    if raw.startswith("```"):
        raw = raw.split("\n", 1)[1].rsplit("```", 1)[0].strip()

    scores = json.loads(raw)

    results = []
    for s in scores:
        idx = s["index"]
        if s["score"] >= threshold and idx < len(papers):
            paper = papers[idx].copy()
            paper["relevance_score"] = s["score"]
            paper["summary"] = s["summary"]
            results.append(paper)

    results.sort(key=lambda x: x["relevance_score"], reverse=True)
    return results


def rank_weekly_top3(week_papers: list[dict], research_description: str) -> list[dict]:
    """Pick top 3 most interesting papers from the week."""
    if len(week_papers) <= 3:
        return week_papers

    client = anthropic.Anthropic()

    papers_text = ""
    for i, p in enumerate(week_papers):
        papers_text += f"\n{i}. [{p['relevance_score']}] {p['title']}: {p['summary']}\n"

    response = client.messages.create(
        model="claude-haiku-4-5",
        max_tokens=1024,
        messages=[{
            "role": "user",
            "content": f"""Pick the 3 most interesting/impactful papers for this researcher:

RESEARCH PROFILE:
{research_description}

PAPERS:
{papers_text}

Return JSON array of indices: [2, 5, 1]
Only valid JSON, no other text."""
        }],
    )

    raw = response.content[0].text.strip()
    if raw.startswith("```"):
        raw = raw.split("\n", 1)[1].rsplit("```", 1)[0].strip()

    indices = json.loads(raw)
    return [week_papers[i] for i in indices if i < len(week_papers)]
