import json
import shutil
import subprocess


CLAUDE_BIN = shutil.which("claude") or "/home/willsumerfield/.local/bin/claude"


def _claude(prompt: str, max_tokens: int = 4096) -> str:
    """Call Claude via CLI, return text output."""
    result = subprocess.run(
        [CLAUDE_BIN, "-p", "--output-format", "text", "--max-turns", "1"],
        input=prompt,
        capture_output=True,
        text=True,
    )
    if result.returncode != 0:
        raise RuntimeError(f"Claude CLI failed: {result.stderr}")
    return result.stdout.strip()


def _parse_json(raw: str):
    """Extract JSON from Claude response, handling markdown fences."""
    if raw.startswith("```"):
        raw = raw.split("\n", 1)[1].rsplit("```", 1)[0].strip()
    return json.loads(raw)


def score_and_summarize(papers: list[dict], research_description: str, threshold: int = 5) -> list[dict]:
    """Score papers for relevance and summarize. Returns papers above threshold."""
    if not papers:
        return []

    papers_text = ""
    for i, p in enumerate(papers):
        papers_text += f"\n---\nPAPER {i}:\nTitle: {p['title']}\nAbstract: {p['abstract']}\n"

    prompt = f"""Rate each paper's relevance (1-10) to this research profile and write a 2-3 sentence summary (content, methods, findings).

RESEARCH PROFILE:
{research_description}

PAPERS:
{papers_text}

Respond as JSON array: [{{"index": 0, "score": 7, "summary": "..."}}, ...]
Only valid JSON, no other text."""

    raw = _claude(prompt)
    scores = _parse_json(raw)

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

    papers_text = ""
    for i, p in enumerate(week_papers):
        papers_text += f"\n{i}. [{p['relevance_score']}] {p['title']}: {p['summary']}\n"

    prompt = f"""Pick the 3 most interesting/impactful papers for this researcher:

RESEARCH PROFILE:
{research_description}

PAPERS:
{papers_text}

Return JSON array of indices: [2, 5, 1]
Only valid JSON, no other text."""

    raw = _claude(prompt)
    indices = _parse_json(raw)
    return [week_papers[i] for i in indices if i < len(week_papers)]
