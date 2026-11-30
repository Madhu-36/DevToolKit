"""Text transformation and analysis utilities — case conversion, slugs, and stats."""

import re
import sys
import unicodedata


def tokenize_words(text: str) -> list[str]:
    """Split text across spaces, punctuation, underscores, hyphens, and camelCase."""
    # Insert boundary before uppercase letters following lowercase/digits or before acronym ends
    spaced = re.sub(r'([a-z0-9])([A-Z])', r'\1 \2', text)
    spaced = re.sub(r'([A-Z]+)([A-Z][a-z])', r'\1 \2', spaced)
    return [w.lower() for w in re.findall(r'[A-Za-z0-9]+', spaced)]


def to_slug(text: str) -> str:
    """Convert text to a lowercase URL-friendly ASCII slug."""
    normalized = unicodedata.normalize('NFKD', text)
    ascii_text = normalized.encode('ascii', 'ignore').decode('ascii')
    slug = re.sub(r'[^a-zA-Z0-9]+', '-', ascii_text).strip('-').lower()
    return slug


def convert_case(text: str, style: str = 'all') -> str:
    """Convert text to a target naming convention or display all styles."""
    words = tokenize_words(text)
    if not words:
        return "Error: Input contains no alphanumeric words to convert."

    styles = {
        'camel': words[0] + ''.join(w.capitalize() for w in words[1:]),
        'pascal': ''.join(w.capitalize() for w in words),
        'snake': '_'.join(words),
        'kebab': '-'.join(words),
        'constant': '_'.join(w.upper() for w in words),
        'title': ' '.join(w.capitalize() for w in words),
        'slug': to_slug(text),
    }

    target = style.lower()
    if target == 'all':
        lines = [f"Input: \"{text}\"", "─" * 45]
        for name, converted in styles.items():
            lines.append(f"  {name:<10s}: {converted}")
        return "\n".join(lines)

    if target in styles:
        return styles[target]

    valid = ', '.join(list(styles.keys()) + ['all'])
    return f"Error: Unknown style '{style}'. Available: {valid}"


def text_stats(text: str) -> str:
    """Compute character, word, line, byte, and reading-time statistics."""
    chars = len(text)
    chars_no_spaces = len(re.sub(r'\s', '', text))
    words = len(text.split())
    lines = len(text.splitlines()) if text else 0
    byte_count = len(text.encode('utf-8'))
    read_seconds = max(1, round((words / 200) * 60)) if words else 0

    return "\n".join([
        "📊 Text Statistics:",
        "─" * 35,
        f"  Characters:          {chars}",
        f"  Chars (no spaces):   {chars_no_spaces}",
        f"  Words:               {words}",
        f"  Lines:               {lines}",
        f"  UTF-8 bytes:         {byte_count}",
        f"  Est. reading time:   {read_seconds}s",
    ])


if __name__ == '__main__':
    if len(sys.argv) >= 3 and sys.argv[1] == 'stats':
        print(text_stats(' '.join(sys.argv[2:])))
    elif len(sys.argv) >= 3:
        print(convert_case(' '.join(sys.argv[2:]), style=sys.argv[1]))
    else:
        print("Usage: python text_tools.py <all|camel|pascal|snake|kebab|constant|title|slug|stats> <text>")
