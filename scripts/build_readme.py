#!/usr/bin/env python3
"""Validate data/artifacts.json and regenerate the list section of README.md.

Usage:
    python scripts/build_readme.py          # validate + rewrite README
    python scripts/build_readme.py --check  # validate + fail if README is stale
"""
import json
import re
import sys
from collections import Counter, OrderedDict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data" / "artifacts.json"
README = ROOT / "README.md"
START, END = "<!-- LIST:START -->", "<!-- LIST:END -->"

# Section names follow claude.ai/explore
CATEGORIES = OrderedDict([
    ("featured", "⭐ Featured"),
    ("team-tools", "🤝 Team tools"),
    ("creative-tools", "🎨 Creative tools"),
    ("personal-tools", "🧰 Personal tools"),
    ("learning", "🔭 Learning about the world"),
    ("places", "🏡 Places you can step into"),
    ("play", "🎮 Things to play with"),
    ("business", "💼 Business & marketing"),
    ("other", "✨ Other"),
])
SOURCES = {"explore", "community"}
PUBLISHER_TYPES = {"anthropic", "user"}
URL_RE = re.compile(r"^https://claude\.ai/(artifact|public/artifacts)/[A-Za-z0-9\-]+$")
HANDLE_RE = re.compile(r"^[A-Za-z0-9_.\-]+$")


def fail(msg):
    print(f"❌ {msg}")
    sys.exit(1)


def load():
    items = json.loads(DATA.read_text(encoding="utf-8"))
    if not isinstance(items, list):
        fail("artifacts.json must be a JSON array")
    seen = set()
    for n, it in enumerate(items, 1):
        where = f"entry #{n} ({it.get('title', '?')})"
        for k in ("title", "url", "category", "source"):
            if not str(it.get(k, "")).strip():
                fail(f"{where}: missing '{k}'")
        pub = it.get("publisher") or {}
        if pub.get("handle") is not None and not HANDLE_RE.match(str(pub["handle"])):
            fail(f"{where}: publisher.handle must be the Claude username (claude.ai/u/<handle>)")
        if not pub.get("handle") and not pub.get("x"):
            fail(f"{where}: publisher needs a Claude 'handle' or an 'x' handle")
        if pub.get("type") not in PUBLISHER_TYPES:
            fail(f"{where}: publisher.type must be 'anthropic' or 'user'")
        if it["category"] not in CATEGORIES:
            fail(f"{where}: unknown category '{it['category']}' (use one of: {', '.join(CATEGORIES)})")
        if it["source"] not in SOURCES:
            fail(f"{where}: source must be 'explore' or 'community'")
        if not URL_RE.match(it["url"]):
            fail(f"{where}: url must be a public Claude artifact link (https://claude.ai/artifact/...)")
        if it["url"] in seen:
            fail(f"{where}: duplicate url")
        seen.add(it["url"])
        if len(it.get("description", "")) > 200:
            fail(f"{where}: description longer than 200 characters")
    return items


def esc(s):
    return str(s).replace("|", "\\|").replace("\n", " ").strip()


def anchor(label):
    return re.sub(r"[^a-z0-9 -]", "", label.lower()).replace(" ", "-")


def creator_key(it):
    p = it["publisher"]
    return p["handle"] if p.get("handle") else f"x:{p['x']}"


def publisher_cell(it):
    p = it["publisher"]
    if not p.get("handle"):
        return f"[@{esc(p['x'])} on 𝕏](https://x.com/{p['x']})"
    cell = f"[@{esc(p['handle'])}](https://claude.ai/u/{p['handle']})"
    if p["type"] == "anthropic":
        cell += " · Anthropic"
    if p.get("x"):
        cell += f" · [𝕏](https://x.com/{p['x']})"
    return cell


def source_cell(it):
    if it["source"] == "explore":
        return "[Explore](https://claude.ai/explore)"
    if it.get("shared_in"):
        return f"[Community]({it['shared_in']})"
    return "Community"


def render(items):
    out = []
    n_exp = sum(1 for i in items if i["source"] == "explore")
    creators = Counter(creator_key(i) for i in items)
    out.append(f"**{len(items)} artifacts** from **{len(creators)} creators**: "
               f"{n_exp} listed on Claude Explore, {len(items) - n_exp} shared by the community.\n")
    toc = [f"[{CATEGORIES[c]}](#{anchor(CATEGORIES[c])})"
           for c in CATEGORIES if any(i["category"] == c for i in items)]
    out.append(" · ".join(toc + ["[👥 Creators](#-creators)"]) + "\n")
    for cat, label in CATEGORIES.items():
        group = sorted((i for i in items if i["category"] == cat),
                       key=lambda i: (i["source"] != "explore", i["title"].lower()))
        if not group:
            continue
        out.append(f"\n### {label}\n")
        out.append("| Artifact | Description | Publisher | Source |")
        out.append("|---|---|---|---|")
        for i in group:
            out.append(f"| [{esc(i['title'])}]({i['url']}) | {esc(i.get('description') or '—')} "
                       f"| {publisher_cell(i)} | {source_cell(i)} |")
    out.append("\n### 👥 Creators\n")
    out.append("Creators with a public Claude profile. Artifacts shared on X without a known profile are credited to the X account in the tables above.\n")
    out.append("| Creator | Profile | Artifacts |")
    out.append("|---|---|---|")
    types = {creator_key(i): i["publisher"]["type"] for i in items}
    for h, c in sorted(creators.items(), key=lambda x: (-x[1], x[0].lower())):
        if h.startswith("x:"):
            continue
        who = "Anthropic" if types[h] == "anthropic" else "User"
        out.append(f"| @{h} ({who}) | [claude.ai/u/{h}](https://claude.ai/u/{h}) | {c} |")
    return "\n".join(out) + "\n"


def main():
    items = load()
    readme = README.read_text(encoding="utf-8")
    if START not in readme or END not in readme:
        fail("README.md is missing the LIST markers")
    head, rest = readme.split(START, 1)
    _, tail = rest.split(END, 1)
    new = f"{head}{START}\n{render(items)}{END}{tail}"
    if "--check" in sys.argv:
        if new != readme:
            fail("README.md is out of date. Run: python scripts/build_readme.py")
        print(f"✅ {len(items)} entries valid, README up to date")
        return
    README.write_text(new, encoding="utf-8")
    print(f"✅ {len(items)} entries valid, README regenerated")


if __name__ == "__main__":
    main()
