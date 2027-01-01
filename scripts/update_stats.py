#!/usr/bin/env python3
"""Regenerate the GitHub stats cards from the GitHub API."""
import json
import os
import urllib.request

USER = "mohamedtrabelsi729"
TOKEN = os.environ.get("GITHUB_TOKEN")
API = "https://api.github.com"

THEMES = {
    "light": {"bg1": "#ffffff", "bg2": "#f6f8fa", "border": "#d0d7de", "title": "#1f2328",
              "desc": "#59636e", "accent": "#6a11cb", "grad": "gLight"},
    "dark": {"bg1": "#161b22", "bg2": "#0d1117", "border": "#30363d", "title": "#f0f6fc",
             "desc": "#9da7b3", "accent": "#a78bfa", "grad": "gDark"},
}
FONT = "-apple-system, 'Segoe UI', Helvetica, Arial, sans-serif"


def get(url):
    req = urllib.request.Request(url, headers={
        "Accept": "application/vnd.github+json",
        "User-Agent": "stats-card-updater",
    })
    if TOKEN:
        req.add_header("Authorization", "Bearer " + TOKEN)
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.load(resp)


def fetch_stats():
    user = get(f"{API}/users/{USER}")
    repos = []
    page = 1
    while True:
        batch = get(f"{API}/users/{USER}/repos?per_page=100&type=owner&page={page}")
        repos.extend(batch)
        if len(batch) < 100:
            break
        page += 1
    stars = sum(r.get("stargazers_count", 0) for r in repos)
    count = user.get("public_repos", len(repos))
    return count, stars


def card(theme, count, stars):
    t = THEMES[theme]
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="640" height="170" viewBox="0 0 640 170" role="img" aria-label="GitHub stats: {count} repositories, {stars} stars">
<defs>
<linearGradient id="{t['grad']}" x1="0" y1="0" x2="1" y2="1">
<stop offset="0" stop-color="{t['bg1']}"/><stop offset="1" stop-color="{t['bg2']}"/>
</linearGradient>
</defs>
<rect x="1.5" y="1.5" width="637" height="167" rx="18" fill="url(#{t['grad']})" stroke="{t['border']}" stroke-width="2"/>
<rect x="40" y="28" width="36" height="5" rx="2.5" fill="{t['accent']}"/>
<text x="40" y="58" font-family="{FONT}" font-size="17" font-weight="700" fill="{t['title']}">GitHub Stats</text>
<text x="160" y="112" text-anchor="middle" font-family="{FONT}" font-size="46" font-weight="800" fill="{t['accent']}">{count}</text>
<text x="160" y="140" text-anchor="middle" font-family="{FONT}" font-size="15" fill="{t['desc']}">Repositories</text>
<line x1="320" y1="84" x2="320" y2="146" stroke="{t['border']}" stroke-width="2"/>
<text x="480" y="112" text-anchor="middle" font-family="{FONT}" font-size="46" font-weight="800" fill="{t['accent']}">{stars}</text>
<text x="480" y="140" text-anchor="middle" font-family="{FONT}" font-size="15" fill="{t['desc']}">Stars</text>
</svg>'''


def main():
    count, stars = fetch_stats()
    changed = False
    os.makedirs("assets", exist_ok=True)
    for theme in THEMES:
        path = f"assets/stats-{theme}.svg"
        content = card(theme, count, stars)
        old = open(path, encoding="utf-8").read() if os.path.exists(path) else None
        if old != content:
            open(path, "w", encoding="utf-8").write(content)
            changed = True
    print(f"Stats: {count} repositories, {stars} stars")
    print("Cards updated." if changed else "No change.")


if __name__ == "__main__":
    main()
