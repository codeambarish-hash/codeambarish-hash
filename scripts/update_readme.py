
import json
import os
import urllib.request
from datetime import datetime, timezone

USERNAME = "codeambarish-hash"
README_FILE = "README.md"

TOKEN = os.environ.get("GITHUB_TOKEN")

def get_repositories():
    url = (
        f"https://api.github.com/users/{USERNAME}"
        "/repos?sort=updated&direction=desc&per_page=100"
    )

    request = urllib.request.Request(
        url,
        headers={
            "Accept": "application/vnd.github+json",
            "Authorization": f"Bearer {TOKEN}",
            "X-GitHub-Api-Version": "2022-11-28"
        }
    )

    with urllib.request.urlopen(request) as response:
        return json.loads(response.read().decode())


def generate_projects(repositories):
    projects = []

    for repo in repositories:
        if repo["fork"] or repo["archived"]:
            continue

        name = repo["name"]
        description = repo["description"] or "No description added yet."
        language = repo["language"] or "Not specified"
        url = repo["html_url"]

        projects.append(
            f"| [{name}]({url}) | {description} | {language} |"
        )

        if len(projects) == 6:
            break

    if not projects:
        return "_No public repositories found yet._"

    return (
        "| Project | Description | Language |\n"
        "|---|---|---|\n"
        + "\n".join(projects)
    )


def update_readme(project_content):
    with open(README_FILE, "r", encoding="utf-8") as file:
        readme = file.read()

    start = "<!-- PROJECTS:START -->"
    end = "<!-- PROJECTS:END -->"

    if start not in readme or end not in readme:
        raise ValueError("Project markers missing in README.md")

    before, remaining = readme.split(start, 1)
    _, after = remaining.split(end, 1)

    updated_date = datetime.now(timezone.utc).strftime(
        "%d %B %Y, %H:%M UTC"
    )

    date_start = "<!-- LAST_UPDATED:START -->"
    date_end = "<!-- LAST_UPDATED:END -->"

    if date_start in after and date_end in after:
        date_before, date_remaining = after.split(date_start, 1)
        _, date_after = date_remaining.split(date_end, 1)

        after = (
            date_before
            + date_start
            + updated_date
            + date_end
            + date_after
        )

    updated_readme = (
        before
        + start
        + "\n"
        + project_content
        + "\n"
        + end
        + after
    )

    with open(README_FILE, "w", encoding="utf-8") as file:
        file.write(updated_readme)

    print("README updated successfully!")


if __name__ == "__main__":
    repositories = get_repositories()
    projects = generate_projects(repositories)
    update_readme(projects)
