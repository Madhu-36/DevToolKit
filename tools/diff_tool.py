"""Unified text and semantic JSON diff utility."""

import difflib
import json
import os
import sys


def _load_source(source: str) -> tuple[str, str]:
    """Return (label, content) from a file path or literal string."""
    if os.path.isfile(source):
        with open(source, 'r', encoding='utf-8') as f:
            return source, f.read()
    return "<inline>", source


def unified_text_diff(left: str, right: str, context: int = 3) -> str:
    """Compare two files or inline strings and return a unified diff with stats."""
    left_label, left_text = _load_source(left)
    right_label, right_text = _load_source(right)

    left_lines = left_text.splitlines()
    right_lines = right_text.splitlines()

    diff_lines = list(difflib.unified_diff(
        left_lines,
        right_lines,
        fromfile=left_label,
        tofile=right_label,
        n=context,
        lineterm="",
    ))

    if not diff_lines:
        return "✅ No differences found."

    added = sum(1 for line in diff_lines if line.startswith('+') and not line.startswith('+++'))
    removed = sum(1 for line in diff_lines if line.startswith('-') and not line.startswith('---'))

    header = f"📊 Diff Summary: +{added} added, -{removed} removed"
    return "\n".join([header, "─" * 50, *diff_lines])


def _diff_json_nodes(left, right, path: str = "$") -> list[str]:
    """Recursively collect structural differences between two JSON values."""
    changes: list[str] = []
    if type(left) is not type(right):
        changes.append(f"~ {path}: type changed {type(left).__name__} -> {type(right).__name__}")
        return changes

    if isinstance(left, dict):
        all_keys = sorted(set(left) | set(right))
        for key in all_keys:
            child_path = f"{path}.{key}"
            if key not in left:
                changes.append(f"+ {child_path}: {json.dumps(right[key])}")
            elif key not in right:
                changes.append(f"- {child_path}: {json.dumps(left[key])}")
            else:
                changes.extend(_diff_json_nodes(left[key], right[key], child_path))
        return changes

    if isinstance(left, list):
        shared_len = min(len(left), len(right))
        for idx in range(shared_len):
            changes.extend(_diff_json_nodes(left[idx], right[idx], f"{path}[{idx}]"))
        for idx in range(shared_len, len(left)):
            changes.append(f"- {path}[{idx}]: {json.dumps(left[idx])}")
        for idx in range(shared_len, len(right)):
            changes.append(f"+ {path}[{idx}]: {json.dumps(right[idx])}")
        return changes

    if left != right:
        changes.append(f"~ {path}: {json.dumps(left)} -> {json.dumps(right)}")
    return changes


def semantic_json_diff(left: str, right: str) -> str:
    """Compare two JSON files or inline JSON strings structurally."""
    _, left_text = _load_source(left)
    _, right_text = _load_source(right)

    try:
        left_obj = json.loads(left_text)
        right_obj = json.loads(right_text)
    except json.JSONDecodeError as e:
        return f"❌ Invalid JSON input: {e}"

    changes = _diff_json_nodes(left_obj, right_obj)
    if not changes:
        return "✅ JSON structures are equivalent."

    return "\n".join([f"🔍 Semantic JSON Diff ({len(changes)} change(s)):", "─" * 50, *changes])


if __name__ == '__main__':
    if len(sys.argv) >= 3:
        args = [a for a in sys.argv[1:] if a != '--json']
        if '--json' in sys.argv:
            print(semantic_json_diff(args[0], args[1]))
        else:
            print(unified_text_diff(args[0], args[1]))
    else:
        print("Usage: python diff_tool.py <left> <right> [--json]")
