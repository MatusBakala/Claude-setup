#!/usr/bin/env python3
"""SessionStart hook: vloží do kontextu preferencie a inštinkty.

Volá sa dvakrát, s argumentom `preferencie` a `instinkty`. Claude Code meria každý výstup hooku
zvlášť a dlhší ako 10 000 znakov nahradí ukážkou prvých 2 000, zvyšok by sa do kontextu nedostal.

Zdroje (v tomto poradí):
  1. <plugin>/context/preferencie.md            - globálne preferencie
  2. <plugin>/instincts/*.md                    - schválené globálne inštinkty
  3. <projekt>/.claude/instincts/*.md           - schválené projektové inštinkty
  4. ecc-homunculus (auto-learned observerom)   - neschválené, len confidence >= prah

Hook nikdy nesmie zablokovať štart session, preto všetky chyby ticho preskočí.
"""

import json
import os
import subprocess
import sys
from pathlib import Path

PLUGIN_ROOT = Path(os.environ.get("CLAUDE_PLUGIN_ROOT") or Path(__file__).resolve().parent.parent)
AUTO_MIN_CONFIDENCE = float(os.environ.get("CORE_AUTO_INSTINCT_MIN_CONFIDENCE", "0.7"))
AUTO_MAX = int(os.environ.get("CORE_AUTO_INSTINCT_MAX", "6"))
INSTINCT_SUFFIXES = {".md", ".yaml", ".yml"}
MAX_CHARS = 9_500  # limit Claude Code je 10 000 znakov na jeden výstup hooku
AUTO_TITLE = "Automaticky naučené (zatiaľ neschválené, ber ako tip, nie pravidlo)"


def read_hook_input():
    try:
        return json.load(sys.stdin)
    except Exception:
        return {}


def project_root(cwd):
    base = os.environ.get("CLAUDE_PROJECT_DIR") or cwd or os.getcwd()
    try:
        out = subprocess.run(
            ["git", "-C", base, "rev-parse", "--show-toplevel"],
            capture_output=True, text=True, timeout=5,
        )
        if out.returncode == 0 and out.stdout.strip():
            return Path(out.stdout.strip())
    except Exception:
        pass
    return Path(base)


def parse_instinct(path):
    """Vráti dict s frontmatter poliami a 'action', alebo None."""
    try:
        text = path.read_text(encoding="utf-8")
    except Exception:
        return None
    lines = text.splitlines()
    if not lines or lines[0].strip() != "---":
        return None
    meta = {}
    i = 1
    while i < len(lines) and lines[i].strip() != "---":
        if ":" in lines[i]:
            key, _, value = lines[i].partition(":")
            meta[key.strip()] = value.strip().strip('"').strip("'")
        i += 1
    action = ""
    in_action = False
    for line in lines[i + 1:]:
        if line.startswith("## "):
            in_action = line.strip().lower() in ("## action", "## akcia")
            continue
        if in_action and line.strip():
            action = line.strip()
            break
    if not meta.get("id") or not action:
        return None
    try:
        meta["confidence"] = float(meta.get("confidence", "0.5"))
    except ValueError:
        meta["confidence"] = 0.5
    meta["action"] = action
    meta["dir"] = str(path.parent)
    return meta


def load_dir(directory):
    if not directory.is_dir():
        return []
    items = []
    for path in sorted(directory.iterdir()):
        if path.suffix in INSTINCT_SUFFIXES and path.name.lower() != "readme.md":
            inst = parse_instinct(path)
            if inst:
                items.append(inst)
    return items


def homunculus_dirs(root):
    """Adresáre s auto-learned inštinktmi (projektový + globálny)."""
    learning = PLUGIN_ROOT / "learning" / "scripts"
    # Cesty idú ako argumenty: názov priečinka vložený do skriptu by sa mohol vykonať ako príkaz.
    script = (
        '. "$1/lib/homunculus-dir.sh"; '
        '_clv2_resolve_homunculus_dir; '
        'CLAUDE_PROJECT_DIR="$2" . "$1/detect-project.sh" >/dev/null 2>&1; '
        'echo "$PROJECT_DIR"'
    )
    try:
        out = subprocess.run(["bash", "-c", script, "bash", str(learning), str(root)], capture_output=True, text=True, timeout=8)
        lines = [l for l in out.stdout.splitlines() if l.strip()]
    except Exception:
        return []
    dirs = []
    if lines:
        dirs.append(Path(lines[0]) / "instincts" / "personal")
    if len(lines) > 1:
        dirs.append(Path(lines[-1]) / "instincts" / "personal")
    return dirs


def fmt(inst):
    if inst.get("short"):
        return f"- **{inst['id']}** — {inst['short']}"
    trigger = inst.get("trigger", "").removeprefix("when ").removeprefix("keď ")
    return f"- **{inst['id']}** — keď {trigger}: {inst['action']}"


def render(groups, full):
    """Prvých `full` inštinktov vypíše celých, zo zvyšku len id a priečinok, kde sa dajú dočítať.

    Automaticky naučené sa v zvyšku vynechajú, aby nevyzerali ako schválené pravidlá.
    """
    lines = ["# Inštinkty (naučené pravidlá)"]
    rest = {}
    for title, instincts in groups:
        shown, full = instincts[:full], max(0, full - len(instincts))
        if shown:
            lines.append(f"\n## {title}")
            lines.extend(fmt(i) for i in shown)
        if title != AUTO_TITLE:
            for inst in instincts[len(shown):]:
                rest.setdefault(inst["dir"], []).append(inst["id"])
    if rest:
        lines.append("\n## Nezmestili sa – keď sa týkajú úlohy, prečítaj si `<priečinok>/<id>.md`")
        lines.extend(f"- {directory}: {', '.join(ids)}" for directory, ids in rest.items())
    return "\n".join(lines)


def preferences():
    prefs = PLUGIN_ROOT / "context" / "preferencie.md"
    return prefs.read_text(encoding="utf-8").strip() if prefs.is_file() else ""


def instincts(root):
    approved = [
        (f"Schválené – {label} (celé znenie: {directory}/<id>.md)", load_dir(directory))
        for label, directory in (
            (f"projekt {root.name}", root / ".claude" / "instincts"),
            ("globálne", PLUGIN_ROOT / "instincts"),
            ("osobné", PLUGIN_ROOT / "instincts" / "osobne"),
        )
    ]

    auto = []
    seen = {i["id"] for _, group in approved for i in group}
    for d in homunculus_dirs(root):
        for inst in load_dir(d):
            if inst["id"] not in seen and inst["confidence"] >= AUTO_MIN_CONFIDENCE:
                auto.append(inst)
                seen.add(inst["id"])
    auto.sort(key=lambda i: -i["confidence"])

    # Od najdôležitejších: keď sa všetko nezmestí, skracuje sa od konca.
    groups = approved + [(AUTO_TITLE, auto[:AUTO_MAX])]
    total = sum(len(group) for _, group in groups)
    if not total:
        return ""
    for full in range(total, -1, -1):
        text = render(groups, full)
        if len(text) <= MAX_CHARS:
            break
    return text


def main():
    data = read_hook_input()
    text = preferences() if sys.argv[1] == "preferencie" else instincts(project_root(data.get("cwd")))
    if not text:
        return
    print(json.dumps({
        "hookSpecificOutput": {"hookEventName": "SessionStart", "additionalContext": text}
    }, ensure_ascii=False))


if __name__ == "__main__":
    try:
        main()
    except Exception:
        pass
