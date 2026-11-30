"""Regex tester utility — test patterns against strings with detailed output."""

import re
import sys


def test_regex(pattern: str, text: str, flags_str: str = "") -> str:
    """Test a regex pattern against text and show matches."""
    output = []

    # Parse flags
    flags = 0
    flag_map = {
        'i': re.IGNORECASE,
        'm': re.MULTILINE,
        's': re.DOTALL,
        'x': re.VERBOSE,
    }
    for f in flags_str:
        if f in flag_map:
            flags |= flag_map[f]

    output.append(f"Pattern:  /{pattern}/{''.join(flags_str)}")
    output.append(f"Text:     \"{text}\"")
    output.append(f"{'─' * 50}")

    try:
        compiled = re.compile(pattern, flags)
    except re.error as e:
        output.append(f"❌ Invalid regex: {e}")
        return "\n".join(output)

    matches = list(compiled.finditer(text))

    if not matches:
        output.append("❌ No matches found.")
        return "\n".join(output)

    output.append(f"✅ Found {len(matches)} match(es):\n")

    for i, match in enumerate(matches):
        output.append(f"  Match {i + 1}:")
        output.append(f"    Full:     \"{match.group()}\"")
        output.append(f"    Position: {match.start()}-{match.end()}")

        # Named groups
        if match.groupdict():
            for name, value in match.groupdict().items():
                output.append(f"    Group '{name}': \"{value}\"")

        # Numbered groups
        if match.groups():
            for j, group in enumerate(match.groups(), 1):
                output.append(f"    Group {j}:   \"{group}\"")

        output.append("")

    # Show visual highlight
    output.append("  Highlighted:")
    highlighted = text
    offset = 0
    for m in matches:
        start = m.start() + offset
        end = m.end() + offset
        replacement = f"[{m.group()}]"
        highlighted = highlighted[:start] + replacement + highlighted[end:]
        offset += len(replacement) - (m.end() - m.start())
    output.append(f"    {highlighted}")

    return "\n".join(output)


def explain_regex(pattern: str) -> str:
    """Provide a simple explanation of common regex tokens."""
    explanations = {
        '.': 'Any character (except newline)',
        '*': 'Zero or more of the previous',
        '+': 'One or more of the previous',
        '?': 'Zero or one of the previous',
        '^': 'Start of string/line',
        '$': 'End of string/line',
        '\\d': 'Any digit [0-9]',
        '\\D': 'Any non-digit',
        '\\w': 'Any word character [a-zA-Z0-9_]',
        '\\W': 'Any non-word character',
        '\\s': 'Any whitespace',
        '\\S': 'Any non-whitespace',
        '\\b': 'Word boundary',
        '|': 'OR operator',
        '[]': 'Character class',
        '()': 'Capture group',
        '(?:)': 'Non-capturing group',
        '(?=)': 'Positive lookahead',
        '(?!)': 'Negative lookahead',
        '{n}': 'Exactly n times',
        '{n,m}': 'Between n and m times',
    }

    output = ["Regex Quick Reference:\n"]
    for token, desc in explanations.items():
        output.append(f"  {token:8s}  {desc}")

    return "\n".join(output)


if __name__ == "__main__":
    if len(sys.argv) >= 3:
        flags = sys.argv[3] if len(sys.argv) > 3 else ""
        print(test_regex(sys.argv[1], sys.argv[2], flags))
    elif len(sys.argv) == 2 and sys.argv[1] == "help":
        print(explain_regex(""))
    else:
        print("Usage: python regex_tester.py <pattern> <text> [flags]")
        print("       python regex_tester.py help")
        print("\nExample: python regex_tester.py '(\\d+)' 'Order 42 and 73'")
