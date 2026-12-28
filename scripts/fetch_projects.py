import base64
import json
import os
import re
import urllib.request

USERNAME = "ferrangm90"
TOPIC = "portfolio"
URL = f"https://api.github.com/users/{USERNAME}/repos?per_page=100&sort=updated"
HEADERS = {"Accept": "application/vnd.github+json", "User-Agent": "hugo-portfolio-sync"}

token = os.environ.get("GITHUB_TOKEN")
if token:
    HEADERS["Authorization"] = f"Bearer {token}"


def fetch_readme(repo_name, max_chars=260):
    readme_url = f"https://api.github.com/repos/{USERNAME}/{repo_name}/readme"
    try:
        req = urllib.request.Request(readme_url, headers=HEADERS)
        with urllib.request.urlopen(req) as resp:
            data = json.loads(resp.read().decode("utf-8"))
        raw_md = base64.b64decode(data["content"]).decode("utf-8", errors="ignore")
    except Exception:
        return None, ""

    # Resumen corto (3 líneas aprox.) sin Markdown
    text = re.sub(r"```[\s\S]*?```", "", raw_md)
    lines = []
    for line in text.splitlines():
        line = line.strip()
        if not line:
            continue
        if line.startswith(("#", "![", "[![", "---", "***", ">", "|")):
            continue
        line = re.sub(r"\[([^\]]+)\]\([^\)]+\)", r"\1", line)
        line = re.sub(r"[*_`]", "", line)
        if len(line) > 15:
            lines.append(line)
        if len(" ".join(lines)) >= max_chars:
            break

    summary = " ".join(lines) or None
    if summary and len(summary) > max_chars:
        summary = summary[:max_chars].rsplit(" ", 1)[0] + "..."

    return summary, raw_md


req = urllib.request.Request(URL, headers=HEADERS)
with urllib.request.urlopen(req) as resp:
    repos = json.loads(resp.read().decode("utf-8"))

projects = []
for repo in repos:
    if repo.get("fork"):
        continue
    topics = repo.get("topics", [])
    if TOPIC not in topics:
        continue

    visible_tags = [t for t in topics if t != TOPIC]
    if not visible_tags and repo.get("language"):
        visible_tags = [repo["language"]]

    summary, raw_readme = fetch_readme(repo["name"])
    description = summary or repo.get("description") or "Sin descripción."

    projects.append({
        "title": repo["name"],
        "link": repo["html_url"],
        "description": description,
        "readme": raw_readme,
        "tags": visible_tags
    })

with open("data/projects.json", "w", encoding="utf-8") as f:
    json.dump(projects, f, ensure_ascii=False, indent=2)

print(f"Generado data/projects.json con {len(projects)} proyecto(s).")
