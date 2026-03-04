from jinja2 import Template

TEMPLATE = Template("""\
<!DOCTYPE html>
<html>
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<style>
  body { margin: 0; padding: 0; background: #1a1a2e; color: #e0e0e0; font-family: 'Courier New', monospace; }
  .container { max-width: 640px; margin: 0 auto; padding: 20px; }
  .header { text-align: center; padding: 30px 0 20px; border-bottom: 2px solid #16213e; }
  .header pre { color: #0f3460; font-size: 10px; line-height: 1.1; margin: 0; }
  .header h1 { color: #00d4aa; font-size: 24px; margin: 10px 0 0; letter-spacing: 2px; }
  .header .date { color: #888; font-size: 12px; margin-top: 5px; }
  .paper { background: #16213e; border-radius: 8px; padding: 16px; margin: 16px 0; border-left: 4px solid #0f3460; }
  .paper-title a { color: #00d4aa; text-decoration: none; font-size: 15px; font-weight: bold; }
  .paper-title a:hover { text-decoration: underline; }
  .score { display: inline-block; background: #0f3460; color: #00d4aa; padding: 2px 8px; border-radius: 4px; font-size: 12px; margin: 6px 0; }
  .score-high { background: #00d4aa; color: #1a1a2e; }
  .summary { color: #ccc; font-size: 13px; line-height: 1.5; margin-top: 8px; }
  .authors { color: #888; font-size: 11px; margin-top: 4px; }
  .weekly { border-left-color: #e94560; }
  .weekly-header { color: #e94560; font-size: 18px; margin: 30px 0 10px; padding-top: 20px; border-top: 1px solid #16213e; }
  .fact-box { background: #16213e; border-radius: 8px; padding: 16px; margin: 30px 0; border: 1px dashed #0f3460; text-align: center; }
  .fact-box .label { color: #e94560; font-size: 12px; letter-spacing: 1px; margin-bottom: 8px; }
  .fact-box .fact { color: #ccc; font-size: 13px; font-style: italic; }
  .footer { text-align: center; padding: 20px 0; color: #555; font-size: 11px; border-top: 1px solid #16213e; margin-top: 20px; }
</style>
</head>
<body>
<div class="container">
  <div class="header">
    <pre>
    ___________
   |  _______  |
   | |       | |
   | | O   O | |
   | |  ___  | |
   | | |___| | |
   | |_______| |
   |___________|
   /           \\
  /  [ PAPER ]  \\
 /_______________\\
    </pre>
    <h1>PAPERPUSHER</h1>
    <div class="date">{{ date }}</div>
  </div>

  {% if papers %}
  {% for paper in papers %}
  <div class="paper">
    <div class="paper-title"><a href="{{ paper.url }}">{{ paper.title }}</a></div>
    <div class="authors">{{ paper.authors[:3] | join(', ') }}{% if paper.authors | length > 3 %} et al.{% endif %}</div>
    <span class="score{% if paper.relevance_score >= 8 %} score-high{% endif %}">{{ paper.relevance_score }}/10</span>
    <div class="summary">{{ paper.summary }}</div>
  </div>
  {% endfor %}
  {% else %}
  <div class="paper">
    <div class="summary">No papers matched your interests today. The robot rests.</div>
  </div>
  {% endif %}

  {% if weekly_top3 %}
  <div class="weekly-header">&#9733; TOP 3 THIS WEEK</div>
  {% for paper in weekly_top3 %}
  <div class="paper weekly">
    <div class="paper-title"><a href="{{ paper.url }}">{{ paper.title }}</a></div>
    <div class="authors">{{ paper.authors[:3] | join(', ') }}{% if paper.authors | length > 3 %} et al.{% endif %}</div>
    <span class="score score-high">{{ paper.relevance_score }}/10</span>
    <div class="summary">{{ paper.summary }}</div>
  </div>
  {% endfor %}
  {% endif %}

  <div class="fact-box">
    <div class="label">&#128062; ANIMAL FACT OF THE DAY</div>
    <div class="fact">{{ animal_fact }}</div>
  </div>

  <div class="footer">
    Built with &#9889; by PaperPusher &mdash; your friendly arxiv robot
  </div>
</div>
</body>
</html>
""")


def build_email(papers: list[dict], animal_fact: str, date: str,
                weekly_top3: list[dict] = None) -> tuple[str, str]:
    """Build HTML + plain-text email. Returns (html, plaintext)."""
    html = TEMPLATE.render(
        papers=papers,
        animal_fact=animal_fact,
        date=date,
        weekly_top3=weekly_top3 or [],
    )

    # Plain text fallback
    lines = [f"PAPERPUSHER — {date}", "=" * 40, ""]
    for p in papers:
        lines.append(f"[{p['relevance_score']}/10] {p['title']}")
        lines.append(f"  {p['url']}")
        lines.append(f"  {p['summary']}")
        lines.append("")

    if weekly_top3:
        lines.append("--- TOP 3 THIS WEEK ---")
        for p in weekly_top3:
            lines.append(f"[{p['relevance_score']}/10] {p['title']}")
            lines.append(f"  {p['summary']}")
            lines.append("")

    lines.append(f"Animal fact: {animal_fact}")
    plaintext = "\n".join(lines)

    return html, plaintext
