import argparse
import json
import re
import socket
from collections import Counter, defaultdict
from datetime import datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SKILLS_DIR = ROOT / "skills"
USAGE_DIR = ROOT / "usage"


def sanitize_device(name: str) -> str:
    cleaned = re.sub(r"[^A-Za-z0-9._-]+", "-", name.strip()).strip("-")
    return cleaned or "unknown"


def log_usage(skill: str, source: str = "manual", device: str | None = None, note: str = "") -> Path:
    dev = sanitize_device(device or socket.gethostname())
    USAGE_DIR.mkdir(parents=True, exist_ok=True)
    log_file = USAGE_DIR / f"{dev}.jsonl"
    record = {
        "ts": datetime.now(timezone.utc).isoformat(timespec="seconds").replace("+00:00", "Z"),
        "skill": skill.strip(),
        "device": dev,
        "source": source.strip() or "manual",
    }
    if note.strip():
        record["note"] = note.strip()
    with log_file.open("a", encoding="utf-8") as fh:
        fh.write(json.dumps(record, ensure_ascii=False) + "\n")
    return log_file


def load_events(days: int | None = None) -> list[dict]:
    if not USAGE_DIR.exists():
        return []
    cutoff = None
    if days is not None and days > 0:
        cutoff = datetime.now(timezone.utc) - timedelta(days=days)
    events = []
    for path in sorted(USAGE_DIR.glob("*.jsonl")):
        for line in path.read_text(encoding="utf-8").splitlines():
            line = line.strip()
            if not line:
                continue
            try:
                item = json.loads(line)
            except json.JSONDecodeError:
                continue
            if cutoff is not None:
                ts_raw = item.get("ts", "")
                try:
                    ts = datetime.fromisoformat(ts_raw.replace("Z", "+00:00"))
                except ValueError:
                    continue
                if ts < cutoff:
                    continue
            events.append(item)
    return events


def installed_skills() -> list[str]:
    if not SKILLS_DIR.exists():
        return []
    return sorted(p.parent.name for p in SKILLS_DIR.glob("*/SKILL.md"))


def build_report(days: int | None = None) -> dict:
    events = load_events(days=days)
    totals = Counter()
    by_device = defaultdict(Counter)
    by_source = Counter()
    last_used = {}
    for ev in events:
        skill = ev.get("skill", "")
        if not skill:
            continue
        dev = ev.get("device", "unknown")
        src = ev.get("source", "unknown")
        ts = ev.get("ts", "")
        totals[skill] += 1
        by_device[skill][dev] += 1
        by_source[src] += 1
        if ts and ts > last_used.get(skill, ""):
            last_used[skill] = ts
    installed = installed_skills()
    unused = [s for s in installed if totals[s] == 0]
    ranked = [
        {
            "skill": skill,
            "total": count,
            "devices": dict(sorted(by_device[skill].items())),
            "last_used": last_used.get(skill, ""),
        }
        for skill, count in totals.most_common()
    ]
    return {
        "total_events": len(events),
        "window_days": days,
        "by_source": dict(sorted(by_source.items())),
        "skills": ranked,
        "unused_installed_skills": unused,
    }


def print_report(report: dict) -> None:
    window = f"last {report['window_days']} day(s)" if report["window_days"] else "all time"
    print(f"Skill Usage Report ({window}) — Total events: {report['total_events']}")
    if report["skills"]:
        print("")
        print(f"{'Skill':<26} {'Total':>5}  {'Last Used':<20}  Devices")
        print("-" * 78)
        for row in report["skills"]:
            devs = ", ".join(f"{k}:{v}" for k, v in row["devices"].items())
            print(f"{row['skill']:<26} {row['total']:>5}  {row['last_used']:<20}  {devs}")
    if report["unused_installed_skills"]:
        print("")
        print("Unused installed skills (0 logs):")
        print("  " + ", ".join(report["unused_installed_skills"]))


def main() -> int:
    parser = argparse.ArgumentParser(prog="track_skill.py")
    sub = parser.add_subparsers(dest="command", required=True)

    p_log = sub.add_parser("log")
    p_log.add_argument("skill")
    p_log.add_argument("--source", default="manual")
    p_log.add_argument("--device", default=None)
    p_log.add_argument("--note", default="")

    p_rep = sub.add_parser("report")
    p_rep.add_argument("--days", type=int, default=None)
    p_rep.add_argument("--json", action="store_true", dest="as_json")

    args = parser.parse_args()
    if args.command == "log":
        path = log_usage(args.skill, source=args.source, device=args.device, note=args.note)
        print(f"Logged '{args.skill}' -> {path}")
        return 0

    report = build_report(days=args.days)
    if args.as_json:
        print(json.dumps(report, indent=2, ensure_ascii=False))
    else:
        print_report(report)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
