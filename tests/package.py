"""Check this distribution's compact metadata and relative Markdown links."""
from pathlib import Path
import re

root = Path(__file__).resolve().parents[1]
skills = root / "skills"
names = {"postgres-" + n for n in ("schema", "query", "transaction", "migration", "review", "routines", "jobs")}


def check(condition, location):
    if not condition:
        raise ValueError(location)


check({p.name for p in skills.iterdir() if p.is_dir()} == names, skills)
entrypoints = set()
for name in sorted(names):
    entry = skills / name / "SKILL.md"
    entrypoints.add(entry)
    front = re.match(r"^---\nname: ([a-z-]+)\ndescription: ([^\n]+)\n---\n", entry.read_text())
    check(front and front[1] == name and len(front[2]) <= 1024 and ": " not in front[2], entry)
    ui = entry.parent / "agents" / "openai.yaml"
    match = re.fullmatch(
        r'interface:\n  display_name: "PostgreSQL ([A-Za-z]+)"\n'
        r'  short_description: "([^"\n]+)"\n  default_prompt: "Use \$([a-z-]+) to [^"\n]+"\n'
        r'policy:\n  allow_implicit_invocation: true\n?', ui.read_text())
    check(match and match[1].lower() == name.split("-")[1] and match[3] == name, ui)

links = {}
count = 0
for doc in [root / "README.md", *skills.rglob("*.md")]:
    body = doc.read_text()
    check("/Users/" not in body and "```sql" not in body.lower(), doc)
    links[doc] = set()
    for dest in re.findall(r"\[[^\]]+\]\(([^)]+)\)", body):
        path = (doc.parent / dest).resolve()
        scope = skills if doc.is_relative_to(skills) else root
        check(path.is_relative_to(scope) and path.exists(), (doc, dest))
        links[doc].add(path)
        count += 1
check(entrypoints <= links[root / "README.md"], "README catalog")
reached = set()
pending = list(entrypoints)
while pending:
    doc = pending.pop()
    if doc not in reached:
        reached.add(doc)
        pending.extend(links.get(doc, ()))
materials = {p for p in skills.rglob("*") if p.suffix in (".md",".sql")}
check(reached == materials, materials ^ reached)
print("PASS",len(names),"skills and UI records,",count,"local links,",len(materials),"reachable files")
