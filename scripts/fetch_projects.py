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


def fetch_readme_info(repo_name, max_chars=220):
    readme_url = f"https://api.github.com/repos/{USERNAME}/{repo_name}/readme"
    try:
        req = urllib.request.Request(readme_url, headers=HEADERS)
        with urllib.request.urlopen(req) as resp:
            data = json.loads(resp.read().decode("utf-8"))
        raw_md = base64.b64decode(data["content"]).decode("utf-8", errors="ignore")
    except Exception:
        return None, None

    # Sacar el primer "# Título"
    title = None
    for line in raw_md.splitlines():
        if re.match(r"^#\s+", line.strip()):
            title = re.sub(r"^#\s+", "", line.strip())
            break

    # Limpiar bloques de código, tablas, imágenes, encabezados y fórmulas para un resumen limpio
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

    return title, summary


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

    readme_title, readme_summary = fetch_readme_info(repo["name"])
    title = readme_title or repo["name"]
    description = repo.get("description") or readme_summary or "Sin descripción."

    projects.append({
        "title": title,
        "link": repo["html_url"],
        "description": description,
        "tags": visible_tags
    })

with open("data/projects.json", "w", encoding="utf-8") as f:
    json.dump(projects, f, ensure_ascii=False, indent=2)

print(f"Generado data/projects.json con {len(projects)} proyecto(s).")
