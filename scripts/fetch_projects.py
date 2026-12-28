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


def fetch_readme(repo_name):
    readme_url = f"https://api.github.com/repos/{USERNAME}/{repo_name}/readme"
    try:
        req = urllib.request.Request(readme_url, headers=HEADERS)
        with urllib.request.urlopen(req) as resp:
            data = json.loads(resp.read().decode("utf-8"))
        raw_md = base64.b64decode(data["content"]).decode("utf-8", errors="ignore")
    except Exception:
        return None, ""

    
    lines = raw_md.splitlines()
    title = None
    body_lines = []
    for line in lines:
        if title is None and re.match(r"^#\s+", line.strip()):
            title = re.sub(r"^#\s+", "", line.strip())
            continue
        body_lines.append(line)

    body_md = "\n".join(body_lines).strip()
    return title, body_md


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

    readme_title, readme_body = fetch_readme(repo["name"])
    title = readme_title or repo["name"]
    readme_content = readme_body or repo.get("description") or "Sin descripción."

    projects.append({
        "title": title,
        "link": repo["html_url"],
        "readme": readme_content,
        "tags": visible_tags
    })

with open("data/projects.json", "w", encoding="utf-8") as f:
    json.dump(projects, f, ensure_ascii=False, indent=2)

print(f"Generado data/projects.json con {len(projects)} proyecto(s).")
