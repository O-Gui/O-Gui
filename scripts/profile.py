from collections import Counter
from datetime import date, timedelta
from html import escape
import json
from pathlib import Path
import sys

user = json.load(sys.stdin)["data"]["user"]
repos = user["repositories"]
days = [d for week in user["contributionsCollection"]["contributionCalendar"]["weeks"]
        for d in week["contributionDays"]]
if len(days) < 365 or not repos["nodes"]:
    raise ValueError("Incomplete profile response")
days = days[-365:]
dates = [date.fromisoformat(d["date"]) for d in days]
assert all(b - a == timedelta(days=1) for a, b in zip(dates, dates[1:]))
counts = [d["contributionCount"] for d in days]
run = best = 0
for count in counts:
    run = run + 1 if count else 0
    best = max(best, run)

languages = Counter()
for repo in repos["nodes"]:
    for edge in repo["languages"]["edges"]:
        languages[edge["node"]["name"]] += edge["size"]
stars = sum(r["stargazerCount"] for r in repos["nodes"])
metrics = [repos["totalCount"], stars, sum(counts), best]
labels = {"pt":["Repositórios","Estrelas","Contribuições","Recorde em dias"],
          "en":["Repositories","Stars","Contributions","Longest streak"]}
for lang, titles in labels.items():
    parts = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 800 150">',
             '<rect width="800" height="150" rx="16" fill="#0b1b32"/>',
             '<g text-anchor="middle" font-family="Segoe UI,Arial,sans-serif">']
    for i, (number, title) in enumerate(zip(metrics, titles)):
        x = 100 + i * 200
        parts.append(f'<text x="{x}" y="53" fill="#60deed" font-size="36" font-weight="700">{number}</text>')
        parts.append(f'<text x="{x}" y="81" fill="#edf5ff" font-size="18">{title}</text>')
    parts.append('<path d="M24 98H776" stroke="#29405b"/>')
    top = "     /     ".join(f"{escape(k)} {v/sum(languages.values()):.1%}" for k,v in languages.most_common(4))
    parts.append(f'<text x="400" y="131" fill="#b5d7ff" font-size="17" xml:space="preserve">{top}</text></g></svg>')
    Path(f"assets/stats-{lang}.svg").write_text("\n".join(parts),encoding="utf-8")

# Fit a full year to GitHub's Sunday-first grid. Animate a continuous path.
offset = (dates[0].weekday()+1)%7
grid = dict(enumerate(counts, offset))
parts = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 800 112">',
         '<style>@media(prefers-reduced-motion:reduce){.snake{display:none}}</style>']
path = []
for col in range(53):
    for row in (range(7) if col%2==0 else reversed(range(7))):
        idx = col*7+row
        if idx not in grid:
            continue
        n = grid[idx]
        color = ["#879cb444","#6ca8eb","#3084d6","#0862b5","#004486"][sum(n>=x for x in (1,3,6,10))]
        x,y = 10+col*15,11+row*15
        path.append(f"{x},{y}")
        parts.append(f'<rect x="{x-6}" y="{y-6}" width="12" height="12" rx="3" fill="{color}"><title>{dates[idx-offset]} · {n}</title></rect>')
route = "M"+" L".join(path)
parts.append('<g class="snake">')
for i in reversed(range(8)):
    parts.append(f'<circle r="{6-i*.38}" fill="#21d8b0" stroke="#006552" stroke-width="1" opacity="{1-i*.07:.2f}"><animateMotion path="{route}" dur="32s" begin="{-32+i*.084:.3f}s" repeatCount="indefinite"/></circle>')
parts.append('</g></svg>')
Path("assets/activity.svg").write_text("\n".join(parts),encoding="utf-8")
