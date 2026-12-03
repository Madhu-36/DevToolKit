"""Dotenv (.env) file parser, validator, comparator, and template generator."""

import os
import re
import sys


KEY_PATTERN = re.compile(r'^(?:export\s+)?([A-Za-z_][A-Za-z0-9_]*)\s*=\s*(.*)$')


def parse_env_lines(lines: list[str]) -> tuple[dict[str, str], list[str]]:
    """Parse .env lines into (entries, warnings) without raising on malformed lines."""
    entries: dict[str, str] = {}
    warnings: list[str] = []

    for lineno, raw_line in enumerate(lines, start=1):
        stripped = raw_line.strip()
        if not stripped or stripped.startswith('#'):
            continue

        match = KEY_PATTERN.match(stripped)
        if not match:
            warnings.append(f"Line {lineno}: invalid syntax -> {stripped}")
            continue

        key, value = match.group(1), match.group(2)
        if key in entries:
            warnings.append(f"Line {lineno}: duplicate key '{key}' (overwrites earlier value)")

        if (value.startswith('"') and not value.endswith('"')) or (
            value.startswith("'") and not value.endswith("'")
        ):
            warnings.append(f"Line {lineno}: unclosed quote for '{key}'")

        # Strip matching surrounding quotes when well-formed
        if len(value) >= 2 and value[0] == value[-1] and value[0] in ('"', "'"):
            value = value[1:-1]
        elif value == '':
            warnings.append(f"Line {lineno}: '{key}' has an empty value")

        entries[key] = value

    return entries, warnings


def _load_env_file(path: str) -> tuple[dict[str, str], list[str]]:
    """Read and parse a .env file from disk."""
    if not os.path.isfile(path):
        raise FileNotFoundError(f"File not found: {path}")
    with open(path, 'r', encoding='utf-8') as f:
        return parse_env_lines(f.read().splitlines())


def check_env(path: str) -> str:
    """Validate a .env file for syntax issues, duplicates, and empty values."""
    try:
        entries, warnings = _load_env_file(path)
    except FileNotFoundError as e:
        return f"❌ {e}"

    output = [f"🔍 Checking {path} ({len(entries)} keys)", "─" * 45]
    if not warnings:
        output.append("✅ No issues found.")
    else:
        output.append(f"⚠️  Found {len(warnings)} warning(s):")
        output.extend(f"  • {w}" for w in warnings)
    return "\n".join(output)


def diff_env(reference_path: str, target_path: str, show_values: bool = False) -> str:
    """Compare keys between a reference .env.example and a target .env file."""
    try:
        ref_entries, _ = _load_env_file(reference_path)
        tgt_entries, _ = _load_env_file(target_path)
    except FileNotFoundError as e:
        return f"❌ {e}"

    missing = sorted(set(ref_entries) - set(tgt_entries))
    extra = sorted(set(tgt_entries) - set(ref_entries))
    shared = sorted(set(ref_entries) & set(tgt_entries))

    lines = [
        f"🔀 Env Diff: {reference_path} vs {target_path}",
        "─" * 50,
        f"  Shared keys:  {len(shared)}",
        f"  Missing keys: {len(missing)}",
        f"  Extra keys:   {len(extra)}",
    ]

    if missing:
        lines.append("\n  ❌ Missing in target:")
        for key in missing:
            suffix = f" (example={ref_entries[key]})" if show_values and ref_entries[key] else ""
            lines.append(f"    - {key}{suffix}")

    if extra:
        lines.append("\n  ➕ Extra in target:")
        for key in extra:
            lines.append(f"    + {key}")

    if not missing and not extra:
        lines.append("\n✅ Both files define the exact same keys.")
    return "\n".join(lines)


def generate_template(path: str) -> str:
    """Generate a sanitized .env.example template with secret values stripped."""
    try:
        entries, _ = _load_env_file(path)
    except FileNotFoundError as e:
        return f"❌ {e}"

    lines = [f"# Template generated from {os.path.basename(path)}"]
    for key in entries:
        lines.append(f"{key}=")
    return "\n".join(lines)


if __name__ == '__main__':
    if len(sys.argv) >= 3 and sys.argv[1] == 'check':
        print(check_env(sys.argv[2]))
    elif len(sys.argv) >= 4 and sys.argv[1] == 'diff':
        print(diff_env(sys.argv[2], sys.argv[3], show_values='--show-values' in sys.argv))
    elif len(sys.argv) >= 3 and sys.argv[1] == 'template':
        print(generate_template(sys.argv[2]))
    else:
        print("Usage: python env_tool.py check <file>")
        print("       python env_tool.py diff <example_file> <env_file> [--show-values]")
        print("       python env_tool.py template <env_file>")
