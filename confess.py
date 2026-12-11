"""commit-confessional - your git history, but it judges you."""
from __future__ import annotations

import argparse
import subprocess
import sys
from collections import Counter
from dataclasses import dataclass
from datetime import datetime

__version__ = "0.1.0"

LAZY = {"fix", "fixes", "fixed", "wip", "update", "updates", "stuff", "asdf", "misc",
        ".", "minor", "changes", "test", "tests", "oops", "typo", "temp", "tmp", "commit"}
DESPERATE = ("ugh", "wtf", "please work", "finally", "why", "pls", "i hate", "again")
SEP = "\x1f"


@dataclass
class Commit:
    author: str
    when: datetime
    subject: str


def read_history(path: str, author: str | None = None, since: str | None = None) -> list[Commit]:
    cmd = ["git", "-C", path, "log", f"--pretty=format:%an{SEP}%aI{SEP}%s"]
    if author:
        cmd.append(f"--author={author}")
    if since:
        cmd.append(f"--since={since}")
    try:
        out = subprocess.run(cmd, capture_output=True, text=True, check=True).stdout
    except FileNotFoundError:
        sys.exit("git is not installed.")
    except subprocess.CalledProcessError as e:
        sys.exit(f"git failed: {e.stderr.strip() or 'is this a git repository?'}")
    commits = []
    for line in out.splitlines():
        parts = line.split(SEP)
        if len(parts) == 3:
            commits.append(Commit(parts[0], datetime.fromisoformat(parts[1]), parts[2]))
    return commits


def plural(n: int, word: str) -> str:
    return f"{n} {word}" + ("" if n == 1 else "s")


def pct(n: int, total: int) -> int:
    return round(100 * n / total) if total else 0


def analyze(commits: list[Commit]) -> dict:
    total = len(commits)
    subjects = [c.subject.strip() for c in commits]
    lazy = [s for s in subjects if s.lower().rstrip(".!") in LAZY]
    common = Counter(s.lower() for s in subjects).most_common(1)
    late = [c for c in commits if 0 <= c.when.hour < 5]
    weekend = [c for c in commits if c.when.weekday() >= 5]
    friday_pm = [c for c in commits if c.when.weekday() == 4 and c.when.hour >= 16]
    reverts = [s for s in subjects if s.lower().startswith("revert")]
    desperate = [s for s in subjects if any(w in s.lower() for w in DESPERATE)]
    shouting = [s for s in subjects if len(s) > 3 and s.isupper()]
    lengths = [len(s) for s in subjects]
    return {
        "total": total,
        "lazy": len(lazy),
        "lazy_pct": pct(len(lazy), total),
        "top_message": common[0] if common else ("", 0),
        "late": len(late),
        "late_pct": pct(len(late), total),
        "weekend": len(weekend),
        "weekend_pct": pct(len(weekend), total),
        "friday_pm": len(friday_pm),
        "reverts": len(reverts),
        "desperate": desperate,
        "shouting": len(shouting),
        "avg_len": round(sum(lengths) / total) if total else 0,
        "longest": max(subjects, key=len) if subjects else "",
    }


def confessions(s: dict, nice: bool) -> list[str]:
    out = []
    word, n = s["top_message"]
    if n >= 3:
        out.append(
            f'Your most common commit message is "{word}" ({n} times). '
            + ("Consistency is a virtue!" if nice else "Poetry.")
        )
    if s["lazy_pct"] >= 10:
        out.append(
            f'{s["lazy"]} commits ({s["lazy_pct"]}%) have messages like "fix" or "wip". '
            + ("Short and sweet, but future-you would love more detail." if nice
               else "Future-you has questions.")
        )
    if s["late_pct"] >= 5:
        out.append(
            f'{s["late"]} commits landed between midnight and 5am. '
            + ("Dedicated! Remember to sleep." if nice else "Nothing good happens at 3am. Your diffs prove it.")
        )
    if s["weekend_pct"] >= 20:
        out.append(
            f'{s["weekend_pct"]}% of your commits are on weekends. '
            + ("Passion project energy." if nice else "Touch grass. Please.")
        )
    if s["friday_pm"]:
        out.append(
            f'{plural(s["friday_pm"], "commit")} after 4pm on a Friday. '
            + ("Brave." if nice else "Bold of you to assume nothing breaks over the weekend.")
        )
    if s["reverts"]:
        out.append(
            f'{plural(s["reverts"], "revert")}. '
            + ("Knowing when to back out is a skill." if nice else "Ctrl+Z, but make it public.")
        )
    if s["desperate"]:
        out.append(
            f'{plural(len(s["desperate"]), "commit")} showing signs of desperation, like "{s["desperate"][0][:50]}". '
            + ("We have all been there." if nice else "We heard you.")
        )
    if s["shouting"]:
        out.append(f'{plural(s["shouting"], "commit message")} written IN ALL CAPS.')
    if not out:
        out.append("Honestly? Clean history. Suspiciously clean. Did you rebase everything?")
    return out


def render(s: dict, nice: bool) -> str:
    if s["total"] == 0:
        return "No commits found. Nothing to confess."
    lines = [
        "=" * 52,
        "  COMMIT CONFESSIONAL" + ("  (nice mode)" if nice else ""),
        "=" * 52,
        f'  {s["total"]} commits examined. Avg message length: {s["avg_len"]} chars.',
        "",
    ]
    for i, c in enumerate(confessions(s, nice), 1):
        lines.append(f"  {i}. {c}")
    lines += ["", "  Go in peace, and write better commit messages."]
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(prog="confess", description=__doc__)
    p.add_argument("path", nargs="?", default=".", help="git repository (default: .)")
    p.add_argument("-a", "--author", help="only judge this author")
    p.add_argument("-s", "--since", help='e.g. "6 months ago"')
    p.add_argument("--nice", action="store_true", help="gentle mode, no roasting")
    p.add_argument("-v", "--version", action="version", version=f"%(prog)s {__version__}")
    args = p.parse_args(argv)
    commits = read_history(args.path, args.author, args.since)
    print(render(analyze(commits), args.nice))
    return 0


if __name__ == "__main__":
    sys.exit(main())
