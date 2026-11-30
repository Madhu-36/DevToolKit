"""Emoji lookup utility."""

EMOJI_MAP = {
    # Faces
    'happy': '😊', 'sad': '😢', 'laugh': '😂', 'wink': '😉',
    'cool': '😎', 'think': '🤔', 'love': '😍', 'angry': '😡',
    'cry': '😭', 'shock': '😱', 'sleep': '😴', 'nerd': '🤓',
    'clown': '🤡', 'skull': '💀', 'ghost': '👻', 'alien': '👽',

    # Hands
    'thumbsup': '👍', 'thumbsdown': '👎', 'clap': '👏', 'wave': '👋',
    'pray': '🙏', 'muscle': '💪', 'point': '👉', 'ok': '👌',

    # Hearts & Symbols
    'heart': '❤️', 'fire': '🔥', 'star': '⭐', 'sparkle': '✨',
    'check': '✅', 'cross': '❌', 'warn': '⚠️', 'question': '❓',
    'bang': '❗', 'hundred': '💯', 'rainbow': '🌈', 'bolt': '⚡',

    # Developer
    'rocket': '🚀', 'python': '🐍', 'bug': '🐛', 'tool': '🔧',
    'light': '💡', 'code': '💻', 'lock': '🔒', 'key': '🔑',
    'gear': '⚙️', 'link': '🔗', 'package': '📦', 'clipboard': '📋',
    'folder': '📁', 'file': '📄', 'search': '🔍', 'trash': '🗑️',

    # Nature
    'sun': '☀️', 'moon': '🌙', 'cloud': '☁️', 'rain': '🌧️',
    'snow': '❄️', 'tree': '🌳', 'flower': '🌸', 'earth': '🌍',

    # Celebration
    'party': '🎉', 'gift': '🎁', 'trophy': '🏆', 'medal': '🥇',
    'crown': '👑', 'balloon': '🎈', 'cake': '🎂', 'confetti': '🎊',

    # Food
    'coffee': '☕', 'pizza': '🍕', 'taco': '🌮', 'cookie': '🍪',
    'beer': '🍺', 'apple': '🍎', 'avocado': '🥑', 'ramen': '🍜',
}


def lookup(name: str) -> str:
    """Look up an emoji by name."""
    result = EMOJI_MAP.get(name.lower())
    if result:
        return f"{result}  {name}"
    # Fuzzy match
    matches = [k for k in EMOJI_MAP if name.lower() in k]
    if matches:
        return "\n".join(f"  {EMOJI_MAP[k]}  {k}" for k in matches)
    return f"❓ Unknown emoji: '{name}'. Try 'list' to see all."


def list_all() -> str:
    """List all available emojis grouped by category."""
    output = []
    output.append("🎨 Available Emojis:\n")
    for name, emoji in EMOJI_MAP.items():
        output.append(f"  {emoji}  {name}")
    output.append(f"\n  Total: {len(EMOJI_MAP)} emojis")
    return "\n".join(output)


def search(query: str) -> str:
    """Search emojis by partial name."""
    matches = {k: v for k, v in EMOJI_MAP.items() if query.lower() in k}
    if not matches:
        return f"No emojis matching '{query}'"
    return "\n".join(f"  {v}  {k}" for k, v in matches.items())


if __name__ == "__main__":
    import sys
    if len(sys.argv) > 1:
        if sys.argv[1] == "list":
            print(list_all())
        else:
            print(lookup(sys.argv[1]))
    else:
        print(list_all())
