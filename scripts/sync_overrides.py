import argparse
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SKILLS_DIR = ROOT / "skills"
OVERRIDES_FILE = ROOT / "overrides" / "descriptions.json"
FRONTMATTER_RE = re.compile(r"^---(\r?\n)(.*?)(\r?\n)---(\r?\n|$)", re.DOTALL)
DESC_KEY_RE = re.compile(r"^description\s*:\s*(.*)$")
BLOCK_INDICATORS = {"|", "|-", "|+", ">", ">-", ">+", ""}


def split_frontmatter(text: str):
    match = FRONTMATTER_RE.match(text)
    if not match:
        return None
    newline = match.group(1)
    fm = match.group(2)
    closing_nl = match.group(4)
    body = text[match.end():]
    return newline, fm, closing_nl, body


def find_description_span(lines: list[str]):
    for i, line in enumerate(lines):
        match = DESC_KEY_RE.match(line)
        if not match:
            continue
        raw_val = match.group(1).strip()
        if raw_val in BLOCK_INDICATORS:
            j = i + 1
            while j < len(lines):
                nxt = lines[j]
                if nxt.startswith(" ") or nxt.startswith("\t"):
                    j += 1
                elif nxt.strip() == "":
                    k = j + 1
                    while k < len(lines) and lines[k].strip() == "":
                        k += 1
                    if k < len(lines) and (lines[k].startswith(" ") or lines[k].startswith("\t")):
                        j = k
                    else:
                        break
                else:
                    break
            return i, j, raw_val
        return i, i + 1, raw_val
    return None


def normalize_description(lines: list[str], start: int, end: int, raw_val: str) -> str:
    if end == start + 1 and raw_val not in BLOCK_INDICATORS:
        val = raw_val
        if len(val) >= 2 and val[0] == '"' and val[-1] == '"':
            try:
                val = json.loads(val)
            except json.JSONDecodeError:
                val = val[1:-1]
        elif len(val) >= 2 and val[0] == "'" and val[-1] == "'":
            val = val[1:-1].replace("''", "'")
        return " ".join(str(val).split())
    parts = [line.strip() for line in lines[start + 1:end] if line.strip()]
    return " ".join(" ".join(parts).split())


def read_skill_description(skill_md: Path):
    text = skill_md.read_text(encoding="utf-8")
    parsed = split_frontmatter(text)
    if not parsed:
        return None
    _, fm, _, _ = parsed
    lines = fm.splitlines()
    span = find_description_span(lines)
    if not span:
        return None
    return normalize_description(lines, *span)


def write_skill_description(skill_md: Path, new_desc: str) -> bool:
    text = skill_md.read_text(encoding="utf-8")
    parsed = split_frontmatter(text)
    if not parsed:
        return False
    newline, fm, closing_nl, body = parsed
    lines = fm.splitlines()
    span = find_description_span(lines)
    if not span:
        return False
    start, end, _ = span
    current = normalize_description(lines, *span)
    if current == " ".join(new_desc.split()):
        return False
    replacement = f"description: {json.dumps(new_desc, ensure_ascii=False)}"
    updated_lines = lines[:start] + [replacement] + lines[end:]
    updated_text = f"---{newline}{newline.join(updated_lines)}{newline}---{closing_nl}{body}"
    skill_md.write_text(updated_text, encoding="utf-8")
    return True


def cmd_snapshot() -> int:
    data = {}
    if OVERRIDES_FILE.exists():
        data = json.loads(OVERRIDES_FILE.read_text(encoding="utf-8"))
    for skill_md in sorted(SKILLS_DIR.glob("*/SKILL.md")):
        name = skill_md.parent.name
        desc = read_skill_description(skill_md)
        if desc is not None:
            data[name] = desc
    OVERRIDES_FILE.parent.mkdir(parents=True, exist_ok=True)
    OVERRIDES_FILE.write_text(
        json.dumps(dict(sorted(data.items())), indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )
    print(f"Snapshot saved: {len(data)} entries -> {OVERRIDES_FILE}")
    return 0


def cmd_check() -> int:
    if not OVERRIDES_FILE.exists():
        print(f"Overrides file not found: {OVERRIDES_FILE}", file=sys.stderr)
        return 1
    overrides = json.loads(OVERRIDES_FILE.read_text(encoding="utf-8"))
    drift = 0
    for name, expected in sorted(overrides.items()):
        skill_md = SKILLS_DIR / name / "SKILL.md"
        if not skill_md.exists():
            print(f"[SKIP]  {name} (not installed locally)")
            continue
        actual = read_skill_description(skill_md)
        if actual != " ".join(expected.split()):
            print(f"[DRIFT] {name}")
            drift += 1
        else:
            print(f"[OK]    {name}")
    return 1 if drift else 0


def cmd_apply() -> int:
    if not OVERRIDES_FILE.exists():
        print(f"Overrides file not found: {OVERRIDES_FILE}", file=sys.stderr)
        return 1
    overrides = json.loads(OVERRIDES_FILE.read_text(encoding="utf-8"))
    applied = 0
    for name, expected in sorted(overrides.items()):
        skill_md = SKILLS_DIR / name / "SKILL.md"
        if not skill_md.exists():
            continue
        if write_skill_description(skill_md, expected):
            print(f"[APPLIED] {name}")
            applied += 1
    print(f"Done. {applied} skill description(s) restored.")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(prog="sync_overrides.py")
    parser.add_argument("action", choices=["snapshot", "check", "apply"])
    args = parser.parse_args()
    if args.action == "snapshot":
        return cmd_snapshot()
    if args.action == "check":
        return cmd_check()
    return cmd_apply()


if __name__ == "__main__":
    raise SystemExit(main())
