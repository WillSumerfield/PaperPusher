from jinja2 import Template

TEMPLATE = Template("""\
<!DOCTYPE html>
<html>
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<style>
  body { margin: 0; padding: 0; background: #121218; color: #d0d0d0; font-family: 'Courier New', monospace; }
  .container { max-width: 640px; margin: 0 auto; padding: 20px; }
  .border-line { text-align: center; color: #505068; font-size: 11px; letter-spacing: 2px; padding: 6px 0; }
  .header { text-align: center; padding: 20px 0 10px; }
  .header pre { color: #7090b0; font-size: 10px; line-height: 1.1; margin: 0; }
  .header h1 { color: #e8e8f0; font-size: 22px; margin: 10px 0 0; letter-spacing: 6px; }
  .header .date { color: #808098; font-size: 12px; margin-top: 4px; letter-spacing: 3px; }
  .header .status { color: #60a0c0; font-size: 10px; margin-top: 8px; letter-spacing: 1px; }
  .divider { text-align: center; color: #383848; font-size: 11px; margin: 16px 0; }
  .scan-header { color: #60a0c0; font-size: 13px; letter-spacing: 2px; margin: 20px 0 8px; }
  .paper { background: #1a1a24; border: 1px solid #2a2a3a; padding: 20px; margin: 14px 0; }
  .paper-title a { color: #e8e8f0; text-decoration: none; font-size: 15px; font-weight: bold; }
  .paper-title a:hover { text-decoration: underline; color: #60a0c0; }
  .score { display: inline-block; border: 1px solid #60a0c0; color: #60a0c0; padding: 2px 10px; font-size: 12px; margin: 8px 0; letter-spacing: 1px; }
  .score-high { background: #60a0c0; color: #121218; font-weight: bold; }
  .summary { color: #a0a0b8; font-size: 13px; line-height: 1.7; margin-top: 10px; }
  .authors { color: #707088; font-size: 11px; margin-top: 6px; }
  .paper.weekly { border-color: #c0a050; }
  .weekly-header { color: #c0a050; font-size: 14px; margin: 24px 0 8px; letter-spacing: 3px; }
  .paper.weekly .paper-title a { color: #e0d0a0; }
  .paper.weekly .score { border-color: #c0a050; color: #c0a050; }
  .paper.weekly .score-high { background: #c0a050; color: #121218; }
  .fact-box { background: #1a1a24; border: 1px solid #c0a050; padding: 24px; margin: 30px 0; text-align: center; }
  .fact-box .label { color: #c0a050; font-size: 13px; letter-spacing: 3px; margin-bottom: 12px; font-weight: bold; }
  .fact-box .fact { color: #d0d0d0; font-size: 14px; line-height: 1.7; font-style: italic; }
  .footer { text-align: center; padding: 16px 0; color: #505068; font-size: 10px; letter-spacing: 2px; margin-top: 16px; }
  .empty { text-align: center; padding: 30px 0; color: #808098; font-size: 12px; }
  .empty .big { font-size: 14px; color: #a0a0b8; margin-bottom: 8px; }
</style>
</head>
<body>
<div class="container">
  <div class="border-line">+======================================+</div>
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
    <div class="date">// {{ date }} //</div>
    <div class="status">SYSTEMS NOMINAL ... SCANNING ARXIV</div>
  </div>

  <div class="divider">- - - - - - - - - - - - - - - - - -</div>

  {% if papers %}
  <div class="scan-header">&gt; SCAN COMPLETE // {{ papers|length }} MATCH{{ 'ES' if papers|length != 1 else '' }} FOUND</div>
  {% for paper in papers %}
  <div class="paper">
    <div class="paper-title">&gt; <a href="{{ paper.url }}">{{ paper.title }}</a></div>
    <div class="authors">{{ paper.authors[:3] | join(', ') }}{% if paper.authors | length > 3 %} et al.{% endif %}</div>
    <span class="score{% if paper.relevance_score >= 8 %} score-high{% endif %}">{{ paper.relevance_score }}/10</span>
    <div class="summary">{{ paper.summary }}</div>
  </div>
  {% endfor %}
  {% else %}
  <div class="empty">
    <div class="big">&gt; SCAN COMPLETE // 0 MATCHES</div>
    No relevant papers detected. Entering standby until next cycle.
  </div>
  {% endif %}

  {% if weekly_top3 %}
  <div class="divider">- - - - - - - - - - - - - - - - - -</div>
  <div class="weekly-header">&gt;&gt; WEEKLY TOP 3 // PRIORITY TARGETS</div>
  {% for paper in weekly_top3 %}
  <div class="paper weekly">
    <div class="paper-title">&gt; <a href="{{ paper.url }}">{{ paper.title }}</a></div>
    <div class="authors">{{ paper.authors[:3] | join(', ') }}{% if paper.authors | length > 3 %} et al.{% endif %}</div>
    <span class="score score-high">{{ paper.relevance_score }}/10</span>
    <div class="summary">{{ paper.summary }}</div>
  </div>
  {% endfor %}
  {% endif %}

  <div class="divider">- - - - - - - - - - - - - - - - - -</div>

  <div class="fact-box">
    <div class="label">ORGANIC LIFEFORM DATABASE</div>
    <div class="fact">{{ animal_fact }}</div>
  </div>

  <div class="footer">
    END TRANSMISSION<br>
    PAPERPUSHER v1.0<br>
    +======================================+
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
    lines = [
        "+======================================+",
        f"  PAPERPUSHER // {date}",
        "  SYSTEMS NOMINAL ... SCANNING ARXIV",
        "+======================================+",
        "",
    ]
    if not papers:
        lines.append("> SCAN COMPLETE // 0 MATCHES")
        lines.append("  No relevant papers detected. Entering standby until next cycle.")
        lines.append("")
    else:
        lines.append(f"> SCAN COMPLETE // {len(papers)} MATCH{'ES' if len(papers) != 1 else ''} FOUND")
        lines.append("")
        for p in papers:
            lines.append(f"> {p['title']}")
            lines.append(f"  {p['url']}")
            lines.append(f"  [{p['relevance_score']}/10]")
            lines.append(f"  {p['summary']}")
            lines.append("")

    if weekly_top3:
        lines.append(">> WEEKLY TOP 3 // PRIORITY TARGETS")
        lines.append("")
        for p in weekly_top3:
            lines.append(f"> {p['title']}")
            lines.append(f"  [{p['relevance_score']}/10]")
            lines.append(f"  {p['summary']}")
            lines.append("")

    lines.append("- - - - - - - - - - - - - - - - - -")
    lines.append(f"ORGANIC LIFEFORM DATABASE:")
    lines.append(f"  {animal_fact}")
    lines.append("")
    lines.append("END TRANSMISSION")
    lines.append("+======================================+")
    plaintext = "\n".join(lines)

    return html, plaintext
