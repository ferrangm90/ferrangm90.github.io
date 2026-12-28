import json
import urllib.request

USERNAME = "ferrangm90"
TOPIC = "portfolio"
URL = f"https://api.github.com/users/{USERNAME}/repos?per_page=100&sort=updated"

req = urllib.request.Request(
    URL,
    headers={"Accept": "application/vnd.github+json", "User-Agent": "hugo-portfolio-sync"}
)

with urllib.request.urlopen(req) as resp:
    repos = json.loads(resp.read().decode("utf-8"))

projects = []
for repo in repos:
    if repo.get("fork"):
        continue
    topics = repo.get("topics", [])
    if TOPIC not in topics:
        continue

    # Quitar 'portfolio' de las etiquetas visibles en la tarjeta
    visible_tags = [t for t in topics if t != TOPIC]
    if not visible_tags and repo.get("language"):
        visible_tags = [repo["language"]]

    projects.append({
        "title": repo["name"],
        "link": repo["html_url"],
        "description": repo.get("description") or "Sin descripción.",
        "tags": visible_tags
    })

with open("data/projects.json", "w", encoding="utf-8") as f:
    json.dump(projects, f, ensure_ascii=False, indent=2)

print(f"Generado data/projects.json con {len(projects)} proyecto(s).")
