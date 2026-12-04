
import os
import json
import urllib.request
import math
from collections import defaultdict

USERNAME = "NamyaVyas"
TOKEN = os.environ["GITHUB_TOKEN"]

COLORS = {
    "Jupyter Notebook": "#A78BFA",
    "HTML": "#F97316",
    "Python": "#3B82F6",
    "JavaScript": "#FACC15",
    "CSS": "#22C55E",
    "TypeScript": "#06B6D4",
    "Java": "#EF4444",
    "C++": "#EC4899",
    "C": "#8B5CF6",
    "Go": "#14B8A6",
    "Rust": "#F59E0B",
    "Shell": "#84CC16",
}

def api(url):
    request = urllib.request.Request(
        url,
        headers={
            "Authorization": f"Bearer {TOKEN}",
            "Accept": "application/vnd.github+json"
        }
    )
    with urllib.request.urlopen(request) as response:
        return json.loads(response.read())

totals = defaultdict(int)

page = 1
while True:
    repos = api(
        f"https://api.github.com/users/{USERNAME}/repos"
        f"?per_page=100&page={page}&type=owner"
    )

    if not repos:
        break

    for repo in repos:
        if repo["fork"]:
            continue

        languages = api(repo["languages_url"])
        for language, size in languages.items():
            totals[language] += size

    page += 1

items = sorted(totals.items(), key=lambda x: x[1], reverse=True)
total = sum(size for _, size in items)

if not total:
    raise SystemExit("No language data found.")

colors = [
    COLORS.get(language, "#94A3B8")
    for language, _ in items
]

svg = [
    '<svg xmlns="http://www.w3.org/2000/svg" width="650" height="390" viewBox="0 0 650 390">',
    '<rect width="650" height="390" rx="16" fill="#0D1117"/>',
    '<text x="30" y="38" fill="#FFFFFF" font-size="22" font-weight="bold">My Coding Languages</text>'
]

cx, cy, radius = 190, 210, 125
angle = -90

for (language, size), color in zip(items, colors):
    portion = size / total
    sweep = portion * 360
    end_angle = angle + sweep

    if sweep >= 359.99:
        svg.append(
            f'<circle cx="{cx}" cy="{cy}" r="{radius}" fill="{color}"/>'
        )
    else:
        x1 = cx + radius * math.cos(math.radians(angle))
        y1 = cy + radius * math.sin(math.radians(angle))
        x2 = cx + radius * math.cos(math.radians(end_angle))
        y2 = cy + radius * math.sin(math.radians(end_angle))
        large = 1 if sweep > 180 else 0

        svg.append(
            f'<path d="M {cx} {cy} L {x1:.2f} {y1:.2f} '
            f'A {radius} {radius} 0 {large} 1 {x2:.2f} {y2:.2f} Z" '
            f'fill="{color}" stroke="#0D1117" stroke-width="2"/>'
        )

    angle = end_angle

for i, ((language, size), color) in enumerate(zip(items, colors)):
    y = 90 + i * 30
    percentage = size / total * 100

    svg.append(
        f'<circle cx="370" cy="{y}" r="6" fill="{color}"/>'
    )
    svg.append(
        f'<text x="385" y="{y + 5}" fill="#FFFFFF" font-size="14">'
        f'{language}</text>'
    )
    svg.append(
        f'<text x="600" y="{y + 5}" fill="#C9D1D9" '
        f'font-size="14" text-anchor="end">{percentage:.1f}%</text>'
    )

svg.append("</svg>")

with open("languages.svg", "w", encoding="utf-8") as file:
    file.write("\n".join(svg))

print("Language chart generated successfully!")
