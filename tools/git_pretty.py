"""Git log prettifier — format git log output in colorful, readable layouts."""

import subprocess
import sys
import os


def get_git_log(count: int = 10, format_type: str = "pretty") -> str:
    """Get formatted git log output."""
    try:
        # Check if we're in a git repo
        subprocess.run(['git', 'rev-parse', '--git-dir'],
                      capture_output=True, check=True)
    except (subprocess.CalledProcessError, FileNotFoundError):
        return "❌ Not inside a git repository (or git is not installed)"

    formats = {
        'pretty': _pretty_log,
        'oneline': _oneline_log,
        'graph': _graph_log,
        'stats': _stats_log,
        'authors': _authors_summary,
        'timeline': _timeline_log,
    }

    if format_type not in formats:
        return f"❌ Unknown format: {format_type}\nAvailable: {', '.join(formats.keys())}"

    return formats[format_type](count)


def _run_git(args: list) -> str:
    """Run a git command and return stdout."""
    result = subprocess.run(['git'] + args, capture_output=True, text=True)
    return result.stdout.strip()


def _pretty_log(count: int) -> str:
    """Pretty formatted log with boxes."""
    raw = _run_git([
        'log', f'-{count}',
        '--format=%H|%h|%an|%ae|%ar|%s|%d'
    ])

    if not raw:
        return "No commits found."

    output = ["📋 Git Log (Pretty)\n"]

    for line in raw.split('\n'):
        parts = line.split('|')
        if len(parts) >= 7:
            full_hash, short_hash, author, email, date, subject, refs = parts
            refs = refs.strip()

            output.append(f"  ┌─ {short_hash} {'(' + refs + ') ' if refs else ''}")
            output.append(f"  │  📝 {subject}")
            output.append(f"  │  👤 {author} <{email}>")
            output.append(f"  │  🕐 {date}")
            output.append(f"  └{'─' * 50}")

    return "\n".join(output)


def _oneline_log(count: int) -> str:
    """Compact one-line log."""
    raw = _run_git([
        'log', f'-{count}',
        '--format=%C(yellow)%h%C(reset) %s %C(cyan)(%ar)%C(reset) %C(green)<%an>%C(reset)%C(red)%d%C(reset)',
        '--color=always'
    ])
    return f"📋 Git Log (Oneline)\n\n{raw}" if raw else "No commits found."


def _graph_log(count: int) -> str:
    """Log with ASCII graph."""
    raw = _run_git([
        'log', f'-{count}',
        '--graph',
        '--format=%h %s (%ar) <%an>',
        '--all'
    ])
    return f"📋 Git Log (Graph)\n\n{raw}" if raw else "No commits found."


def _stats_log(count: int) -> str:
    """Log with file change statistics."""
    raw = _run_git([
        'log', f'-{count}',
        '--format=──────────────────────────────────%n%h  %s%n👤 %an  🕐 %ar',
        '--stat'
    ])
    return f"📋 Git Log (Stats)\n\n{raw}" if raw else "No commits found."


def _authors_summary(count: int) -> str:
    """Summary of commits per author."""
    raw = _run_git([
        'shortlog', '-sne', f'--max-count={count * 10}', 'HEAD'
    ])

    if not raw:
        return "No commits found."

    output = ["📊 Author Summary\n"]
    output.append(f"  {'Commits':>8s}  {'Author'}")
    output.append(f"  {'─' * 40}")

    for line in raw.split('\n'):
        line = line.strip()
        if line:
            output.append(f"  {line}")

    # Total
    total = _run_git(['rev-list', '--count', 'HEAD'])
    output.append(f"\n  Total commits: {total}")

    return "\n".join(output)


def _timeline_log(count: int) -> str:
    """Commits grouped by date."""
    raw = _run_git([
        'log', f'-{count}',
        '--format=%ad|%h|%s|%an',
        '--date=short'
    ])

    if not raw:
        return "No commits found."

    output = ["📅 Git Timeline\n"]
    current_date = None

    for line in raw.split('\n'):
        parts = line.split('|')
        if len(parts) >= 4:
            date, hash_short, subject, author = parts[0], parts[1], parts[2], parts[3]

            if date != current_date:
                current_date = date
                output.append(f"\n  📅 {date}")
                output.append(f"  {'─' * 40}")

            output.append(f"    {hash_short}  {subject} ({author})")

    return "\n".join(output)


if __name__ == "__main__":
    count = 10
    fmt = "pretty"

    if len(sys.argv) > 1:
        fmt = sys.argv[1]
    if len(sys.argv) > 2:
        try:
            count = int(sys.argv[2])
        except ValueError:
            pass

    print(get_git_log(count, fmt))
