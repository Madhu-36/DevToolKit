#!/usr/bin/env python3
"""
DevToolKit — A collection of handy developer utilities.
Usage: python devtoolkit.py <tool> [args] [options]
"""

import argparse
import sys
import hashlib
import base64
import json
import os
import random
import shlex
import string
import uuid
import re
from datetime import datetime, timezone
from urllib.parse import quote, unquote, urlparse, parse_qs

__version__ = "1.2.0"


def _read_input_text(value: str, allow_file: bool = False) -> str:
    """Read input from stdin when '-', an existing file if allowed, or literal text."""
    if value == '-':
        return sys.stdin.read()
    if allow_file and os.path.isfile(value):
        with open(value, 'r', encoding='utf-8') as f:
            return f.read()
    return value


# ─── Color Converter ─────────────────────────────────────────────

def hex_to_rgb(hex_color: str) -> tuple:
    """Convert HEX color to RGB tuple."""
    hex_color = hex_color.lstrip('#')
    if len(hex_color) == 3:
        hex_color = ''.join(c * 2 for c in hex_color)
    return tuple(int(hex_color[i:i+2], 16) for i in (0, 2, 4))


def rgb_to_hsl(r: int, g: int, b: int) -> tuple:
    """Convert RGB to HSL."""
    r, g, b = r / 255.0, g / 255.0, b / 255.0
    max_c = max(r, g, b)
    min_c = min(r, g, b)
    l = (max_c + min_c) / 2.0

    if max_c == min_c:
        h = s = 0.0
    else:
        d = max_c - min_c
        s = d / (2.0 - max_c - min_c) if l > 0.5 else d / (max_c + min_c)
        if max_c == r:
            h = (g - b) / d + (6 if g < b else 0)
        elif max_c == g:
            h = (b - r) / d + 2
        else:
            h = (r - g) / d + 4
        h /= 6

    return (round(h * 360), round(s * 100), round(l * 100))


def cmd_color(args):
    """Convert colors between HEX, RGB, and HSL."""
    color_input = args.color

    # Try HEX
    hex_match = re.match(r'^#?([0-9a-fA-F]{3}|[0-9a-fA-F]{6})$', color_input)
    if hex_match:
        hex_val = color_input if color_input.startswith('#') else f'#{color_input}'
        r, g, b = hex_to_rgb(hex_val)
        h, s, l = rgb_to_hsl(r, g, b)
        print(f"HEX: {hex_val}")
        print(f"RGB: rgb({r}, {g}, {b})")
        print(f"HSL: hsl({h}, {s}%, {l}%)")
        return

    # Try RGB
    rgb_match = re.match(r'rgb\((\d+),\s*(\d+),\s*(\d+)\)', color_input)
    if rgb_match:
        r, g, b = int(rgb_match.group(1)), int(rgb_match.group(2)), int(rgb_match.group(3))
        hex_val = f'#{r:02x}{g:02x}{b:02x}'
        h, s, l = rgb_to_hsl(r, g, b)
        print(f"HEX: {hex_val}")
        print(f"RGB: rgb({r}, {g}, {b})")
        print(f"HSL: hsl({h}, {s}%, {l}%)")
        return

    print(f"Error: Could not parse color '{color_input}'")
    print("Supported formats: #ff5733, ff5733, rgb(255, 87, 51)")


# ─── Password Generator ──────────────────────────────────────────

def _build_password(length: int, use_special: bool, no_ambiguous: bool) -> tuple:
    """Generate a single password and compute its strength meter."""
    chars = string.ascii_letters + string.digits
    if use_special:
        chars += string.punctuation
    if no_ambiguous:
        chars = chars.translate(str.maketrans('', '', 'Il1O0'))
    if not chars:
        raise ValueError("No characters available with current password options.")

    password = ''.join(random.SystemRandom().choice(chars) for _ in range(length))

    strength = 0
    if length >= 8: strength += 1
    if length >= 12: strength += 1
    if length >= 16: strength += 1
    if any(c in string.digits for c in password): strength += 1
    if any(c in string.punctuation for c in password): strength += 1

    labels = ['Weak', 'Fair', 'Good', 'Strong', 'Very Strong']
    bar = '█' * (strength * 4) + '░' * ((5 - strength) * 4)
    return password, bar, labels[min(strength, 4)]


def cmd_password(args):
    """Generate one or more secure passwords."""
    if args.length < 1 or args.count < 1:
        print("Error: --length and --count must be positive integers.")
        return

    for i in range(args.count):
        password, bar, label = _build_password(args.length, args.special, args.no_ambiguous)
        print(f"Generated: {password}")
        print(f"Strength:  {bar} {label}")
        print(f"Length:    {args.length} characters")
        if i < args.count - 1:
            print()


# ─── Timestamp Tool ───────────────────────────────────────────────

def cmd_timestamp(args):
    """Convert between Unix timestamps and human-readable dates."""
    value = args.value

    if value.lower() == 'now':
        dt = datetime.now(timezone.utc)
        ts = int(dt.timestamp())
    else:
        try:
            ts = int(value)
            dt = datetime.fromtimestamp(ts, tz=timezone.utc)
        except ValueError:
            try:
                dt = datetime.fromisoformat(value)
                ts = int(dt.timestamp())
            except ValueError:
                print(f"Error: Could not parse '{value}'")
                return

    print(f"Unix:      {ts}")
    print(f"UTC:       {dt.strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"ISO 8601:  {dt.isoformat()}")

    # Relative time
    diff = abs((datetime.now(timezone.utc) - dt).total_seconds())
    if diff < 60:
        rel = f"{int(diff)} seconds"
    elif diff < 3600:
        rel = f"{int(diff // 60)} minutes"
    elif diff < 86400:
        rel = f"{int(diff // 3600)} hours"
    elif diff < 2592000:
        rel = f"{int(diff // 86400)} days"
    elif diff < 31536000:
        rel = f"{int(diff // 2592000)} months"
    else:
        rel = f"{int(diff // 31536000)} years"

    direction = "ago" if dt < datetime.now(timezone.utc) else "from now"
    print(f"Relative:  {rel} {direction}")


# ─── UUID Generator ───────────────────────────────────────────────

def cmd_uuid(args):
    """Generate UUID(s)."""
    count = args.count
    for _ in range(count):
        new_uuid = uuid.uuid4()
        print(f"UUID:      {new_uuid}")
        if args.upper:
            print(f"Upper:     {str(new_uuid).upper()}")
        print(f"No dashes: {str(new_uuid).replace('-', '')}")
        if count > 1:
            print()


# ─── Hash Generator ───────────────────────────────────────────────

def cmd_hash(args):
    """Generate hash of input text."""
    text = _read_input_text(args.text)
    algo = args.algorithm.lower()

    algorithms = {
        'md5': hashlib.md5,
        'sha1': hashlib.sha1,
        'sha256': hashlib.sha256,
        'sha512': hashlib.sha512,
    }

    if algo == 'all':
        for name, func in algorithms.items():
            print(f"{name.upper():8s}: {func(text.encode()).hexdigest()}")
    elif algo in algorithms:
        result = algorithms[algo](text.encode()).hexdigest()
        print(f"{algo.upper()}: {result}")
    else:
        print(f"Error: Unknown algorithm '{algo}'")
        print(f"Available: {', '.join(algorithms.keys())}, all")


# ─── Base64 ───────────────────────────────────────────────────────

def cmd_base64_tool(args):
    """Encode or decode Base64."""
    text = _read_input_text(args.text)
    if args.action == 'encode':
        result = base64.b64encode(text.encode()).decode()
        print(f"Encoded: {result}")
    elif args.action == 'decode':
        try:
            result = base64.b64decode(text).decode()
            print(f"Decoded: {result}")
        except Exception as e:
            print(f"Error: Invalid Base64 input — {e}")


# ─── JSON Formatter ──────────────────────────────────────────────

def cmd_json(args):
    """Pretty-print and validate JSON."""
    text = _read_input_text(args.text, allow_file=True)

    try:
        parsed = json.loads(text)
        formatted = json.dumps(parsed, indent=args.indent, sort_keys=args.sort_keys)
        print(formatted)
        print(f"\n✅ Valid JSON — {len(str(parsed))} chars, ", end='')
        if isinstance(parsed, dict):
            print(f"{len(parsed)} keys")
        elif isinstance(parsed, list):
            print(f"{len(parsed)} items")
        else:
            print(f"type: {type(parsed).__name__}")
    except json.JSONDecodeError as e:
        print(f"❌ Invalid JSON: {e}")


# ─── Lorem Ipsum ─────────────────────────────────────────────────

LOREM_WORDS = (
    "lorem ipsum dolor sit amet consectetur adipiscing elit sed do eiusmod "
    "tempor incididunt ut labore et dolore magna aliqua ut enim ad minim "
    "veniam quis nostrud exercitation ullamco laboris nisi ut aliquip ex ea "
    "commodo consequat duis aute irure dolor in reprehenderit in voluptate "
    "velit esse cillum dolore eu fugiat nulla pariatur excepteur sint occaecat "
    "cupidatat non proident sunt in culpa qui officia deserunt mollit anim id "
    "est laborum"
).split()


def cmd_lorem(args):
    """Generate Lorem Ipsum placeholder text."""
    words = []
    for i in range(args.words):
        words.append(random.choice(LOREM_WORDS))

    text = ' '.join(words)
    # Capitalize first letter and add period
    text = text[0].upper() + text[1:] + '.'

    if args.paragraphs > 1:
        paragraphs = []
        words_per_para = args.words // args.paragraphs
        for i in range(args.paragraphs):
            start = i * words_per_para
            end = start + words_per_para
            para = ' '.join(words[start:end])
            if para:
                para = para[0].upper() + para[1:] + '.'
                paragraphs.append(para)
        print('\n\n'.join(paragraphs))
    else:
        print(text)


# ─── URL Tools ────────────────────────────────────────────────────

def cmd_url(args):
    """URL encode/decode and parse."""
    if args.action == 'encode':
        print(f"Encoded: {quote(args.text, safe='')}")
    elif args.action == 'decode':
        print(f"Decoded: {unquote(args.text)}")
    elif args.action == 'parse':
        parsed = urlparse(args.text)
        print(f"Scheme:   {parsed.scheme}")
        print(f"Host:     {parsed.hostname}")
        print(f"Port:     {parsed.port or 'default'}")
        print(f"Path:     {parsed.path}")
        print(f"Query:    {parsed.query}")
        if parsed.query:
            params = parse_qs(parsed.query)
            print(f"Params:")
            for k, v in params.items():
                print(f"  {k}: {', '.join(v)}")
        print(f"Fragment: {parsed.fragment}")


# ─── Unit Converter ──────────────────────────────────────────────

def cmd_units(args):
    """Convert between developer units."""
    value_match = re.match(r'^([\d.]+)\s*(px|rem|em|pt|bytes?|kb|mb|gb|tb)$',
                           args.value.lower())
    if not value_match:
        print("Error: Format should be like '16px', '1rem', '1024bytes'")
        return

    num = float(value_match.group(1))
    unit = value_match.group(2)
    target = args.to.lower() if args.to else None

    # CSS units (base: 16px = 1rem)
    css_units = {'px', 'rem', 'em', 'pt'}
    byte_units = {'bytes', 'byte', 'kb', 'mb', 'gb', 'tb'}

    if unit in css_units:
        # Convert to px first
        if unit == 'px':
            px = num
        elif unit in ('rem', 'em'):
            px = num * 16
        elif unit == 'pt':
            px = num * (4 / 3)

        print(f"{num}{unit} =")
        conversions = {
            'px': px,
            'rem': px / 16,
            'em': px / 16,
            'pt': px * 0.75,
        }
        for u, v in conversions.items():
            marker = " ◄" if u == (target or '') else ""
            print(f"  {v:>10.4f} {u}{marker}")

    elif unit in byte_units:
        # Convert to bytes first
        multipliers = {'bytes': 1, 'byte': 1, 'kb': 1024, 'mb': 1024**2,
                       'gb': 1024**3, 'tb': 1024**4}
        total_bytes = num * multipliers[unit]

        print(f"{num} {unit} =")
        for u in ['bytes', 'kb', 'mb', 'gb', 'tb']:
            v = total_bytes / multipliers[u]
            marker = " ◄" if u == (target or '') else ""
            print(f"  {v:>15.4f} {u.upper()}{marker}")


# ─── Integrated Package Tools ─────────────────────────────────────

def cmd_emoji(args):
    """Look up, search, or list developer emojis."""
    from tools.emoji import list_all, lookup, search
    if args.query == 'list':
        print(list_all())
    elif args.search:
        print(search(args.query))
    else:
        print(lookup(args.query))


def cmd_regex(args):
    """Test a regex pattern or show quick reference."""
    from tools.regex_tester import explain_regex, test_regex
    if args.pattern == 'help' and args.text is None:
        print(explain_regex(""))
        return
    if args.text is None:
        print("Error: Provide both <pattern> and <text>, or run 'devtoolkit regex help'.")
        return
    print(test_regex(args.pattern, args.text, args.flags))


def cmd_jwt(args):
    """Decode and inspect a JWT token."""
    from tools.jwt_decoder import decode_jwt
    print(decode_jwt(args.token))


def cmd_cron(args):
    """Explain a cron expression."""
    from tools.cron_parser import parse_cron
    print(parse_cron(args.expression))


def cmd_markdown(args):
    """Convert Markdown text or file to HTML."""
    import os
    from tools.md_converter import markdown_to_html, wrap_html

    source = args.source
    title = "Converted Document"
    if os.path.isfile(source):
        with open(source, 'r', encoding='utf-8') as f:
            md_text = f.read()
        title = source
    else:
        md_text = source

    html_output = markdown_to_html(md_text)
    if args.full:
        html_output = wrap_html(html_output, title=title)

    if args.output:
        with open(args.output, 'w', encoding='utf-8') as f:
            f.write(html_output)
        print(f"✅ Written to {args.output}")
    else:
        print(html_output)


def cmd_git_log(args):
    """Display prettified git log."""
    from tools.git_pretty import get_git_log
    print(get_git_log(count=args.count, format_type=args.format))


def cmd_ip(args):
    """Analyze and geolocate an IP address."""
    from tools.ip_lookup import analyze_ip, get_my_ip
    if args.address == 'me':
        my_ip = get_my_ip()
        print(f"Your public IP: {my_ip}\n")
        print(analyze_ip(my_ip))
    else:
        print(analyze_ip(args.address))


def cmd_text(args):
    """Convert text case, create slugs, or compute text statistics."""
    from tools.text_tools import convert_case, text_stats
    text = _read_input_text(args.text)
    if args.style == 'stats':
        print(text_stats(text))
    else:
        print(convert_case(text, style=args.style))


def cmd_http(args):
    """Look up, list, or search HTTP status codes."""
    from tools.http_lookup import list_statuses, lookup_status, search_statuses
    if args.query == 'list':
        print(list_statuses(args.filter))
    elif args.search:
        print(search_statuses(args.query))
    else:
        print(lookup_status(args.query))


def cmd_env(args):
    """Validate, diff, or template .env files."""
    from tools.env_tool import check_env, diff_env, generate_template
    if args.action == 'check':
        print(check_env(args.target))
    elif args.action == 'template':
        print(generate_template(args.target))
    elif args.action == 'diff':
        if not args.other:
            print("Error: 'env diff' requires two file paths: env diff <example> <env>")
            return
        print(diff_env(args.target, args.other, show_values=args.show_values))


def cmd_diff(args):
    """Compare two files/strings using unified or semantic JSON diff."""
    from tools.diff_tool import semantic_json_diff, unified_text_diff
    if args.json:
        print(semantic_json_diff(args.left, args.right))
    else:
        print(unified_text_diff(args.left, args.right, context=args.context))


def run_interactive_shell(parser: argparse.ArgumentParser, commands: dict) -> None:
    """Run an interactive REPL accepting DevToolKit subcommands until quit/EOF."""
    print(f"🛠️  DevToolKit v{__version__} Interactive Shell")
    print("Type any command (e.g., 'color #ff5733', 'http 418', 'help', or 'exit').")

    while True:
        try:
            raw = input("devtoolkit> ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nBye!")
            break

        if not raw:
            continue
        if raw.lower() in ('exit', 'quit', 'q'):
            print("Bye!")
            break
        if raw.lower() in ('help', '?'):
            parser.print_help()
            continue

        try:
            tokens = shlex.split(raw)
        except ValueError as e:
            print(f"Parse error: {e}")
            continue

        if tokens and tokens[0] in ('interactive', 'shell'):
            print("Already inside interactive shell.")
            continue

        try:
            parsed = parser.parse_args(tokens)
            if parsed.tool and parsed.tool in commands:
                commands[parsed.tool](parsed)
            else:
                parser.print_help()
        except SystemExit:
            # argparse raises SystemExit on invalid flags or --help inside REPL
            continue


# ─── Main CLI ─────────────────────────────────────────────────────

def build_parser() -> tuple[argparse.ArgumentParser, dict]:
    """Construct the DevToolKit argument parser and command dispatch table."""
    parser = argparse.ArgumentParser(
        prog='devtoolkit',
        description='🛠️  DevToolKit — Handy developer utilities',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python devtoolkit.py color "#ff5733"
  python devtoolkit.py password --length 16 --special --count 3
  python devtoolkit.py timestamp now
  python devtoolkit.py uuid --count 5
  python devtoolkit.py hash sha256 "hello"
  python devtoolkit.py json '{"key": "value"}'
  python devtoolkit.py base64 encode "Hello World"
  python devtoolkit.py lorem --words 100
  python devtoolkit.py url encode "hello world"
  python devtoolkit.py units 16px --to rem
  python devtoolkit.py emoji rocket
  python devtoolkit.py regex "(\\d+)" "Order 42"
  python devtoolkit.py cron "*/5 * * * *"
  python devtoolkit.py text "helloWorld example" --style snake
  python devtoolkit.py http 429
  python devtoolkit.py env check .env
  python devtoolkit.py diff '{"a":1}' '{"a":2}' --json
  python devtoolkit.py interactive
        """
    )
    parser.add_argument('--version', '-V', action='version', version=f'%(prog)s {__version__}')

    subparsers = parser.add_subparsers(dest='tool', help='Tool to use')

    # Color
    p_color = subparsers.add_parser('color', help='Convert colors (HEX/RGB/HSL)')
    p_color.add_argument('color', help='Color value (#ff5733, rgb(255,87,51))')

    # Password
    p_pass = subparsers.add_parser('password', help='Generate secure passwords')
    p_pass.add_argument('--length', '-l', type=int, default=16, help='Password length')
    p_pass.add_argument('--special', '-s', action='store_true', help='Include special chars')
    p_pass.add_argument('--no-ambiguous', action='store_true', help='Exclude ambiguous chars')
    p_pass.add_argument('--count', '-c', type=int, default=1, help='Number of passwords')

    # Timestamp
    p_ts = subparsers.add_parser('timestamp', help='Unix timestamp ↔ date converter')
    p_ts.add_argument('value', help='Timestamp, date string, or "now"')

    # UUID
    p_uuid = subparsers.add_parser('uuid', help='Generate UUIDs')
    p_uuid.add_argument('--count', '-c', type=int, default=1, help='Number of UUIDs')
    p_uuid.add_argument('--upper', '-u', action='store_true', help='Uppercase output')

    # Hash
    p_hash = subparsers.add_parser('hash', help='Generate hashes')
    p_hash.add_argument('algorithm', help='md5, sha1, sha256, sha512, or all')
    p_hash.add_argument('text', help='Text to hash')

    # Base64
    p_b64 = subparsers.add_parser('base64', help='Base64 encode/decode')
    p_b64.add_argument('action', choices=['encode', 'decode'], help='Action')
    p_b64.add_argument('text', help='Text to encode/decode')

    # JSON
    p_json = subparsers.add_parser('json', help='Format and validate JSON')
    p_json.add_argument('text', help='JSON string or file path')
    p_json.add_argument('--indent', '-i', type=int, default=2, help='Indent spaces')
    p_json.add_argument('--sort-keys', '-s', action='store_true', help='Sort keys')

    # Lorem
    p_lorem = subparsers.add_parser('lorem', help='Generate Lorem Ipsum text')
    p_lorem.add_argument('--words', '-w', type=int, default=50, help='Number of words')
    p_lorem.add_argument('--paragraphs', '-p', type=int, default=1, help='Number of paragraphs')

    # URL
    p_url = subparsers.add_parser('url', help='URL encode/decode/parse')
    p_url.add_argument('action', choices=['encode', 'decode', 'parse'], help='Action')
    p_url.add_argument('text', help='URL or text')

    # Units
    p_units = subparsers.add_parser('units', help='Convert developer units')
    p_units.add_argument('value', help='Value with unit (16px, 1rem, 1024bytes)')
    p_units.add_argument('--to', help='Target unit')

    # Emoji
    p_emoji = subparsers.add_parser('emoji', help='Look up or list developer emojis')
    p_emoji.add_argument('query', nargs='?', default='list', help='Emoji name, query, or "list"')
    p_emoji.add_argument('--search', '-s', action='store_true', help='Search matching emoji names')

    # Regex
    p_regex = subparsers.add_parser('regex', help='Test regex patterns against text')
    p_regex.add_argument('pattern', help='Regex pattern or "help"')
    p_regex.add_argument('text', nargs='?', help='Text to test against')
    p_regex.add_argument('--flags', '-f', default='', help='Regex flags (i, m, s, x)')

    # JWT
    p_jwt = subparsers.add_parser('jwt', help='Decode and inspect a JWT token')
    p_jwt.add_argument('token', help='JWT token string')

    # Cron
    p_cron = subparsers.add_parser('cron', help='Parse and explain cron expressions')
    p_cron.add_argument('expression', help='Cron expression (e.g. "*/5 * * * *" or "@daily")')

    # Markdown
    p_md = subparsers.add_parser('md', help='Convert Markdown file or string to HTML')
    p_md.add_argument('source', help='Markdown file path or raw Markdown text')
    p_md.add_argument('--full', action='store_true', help='Wrap in a full styled HTML document')
    p_md.add_argument('--output', '-o', help='Write HTML output to file')

    # Git log
    p_git = subparsers.add_parser('git-log', help='Prettify git commit history')
    p_git.add_argument('--format', '-f', default='pretty',
                       choices=['pretty', 'oneline', 'graph', 'stats', 'authors', 'timeline'],
                       help='Output format style')
    p_git.add_argument('--count', '-c', type=int, default=10, help='Number of commits')

    # IP lookup
    p_ip = subparsers.add_parser('ip', help='Analyze and geolocate an IP address')
    p_ip.add_argument('address', help='IPv4/IPv6 address or "me"')

    # Text tools
    p_text = subparsers.add_parser('text', help='Convert text case, slugs, or show stats')
    p_text.add_argument('text', help='Input text (or "-" for stdin)')
    p_text.add_argument(
        '--style', '-s', default='all',
        choices=['all', 'camel', 'pascal', 'snake', 'kebab', 'constant', 'title', 'slug', 'stats'],
        help='Target conversion style or stats'
    )

    # HTTP status lookup
    p_http = subparsers.add_parser('http', help='Look up or search HTTP status codes')
    p_http.add_argument('query', nargs='?', default='list', help='Status code, search keyword, or "list"')
    p_http.add_argument('--filter', '-f', default='', help='Filter status class when listing (e.g. 4xx)')
    p_http.add_argument('--search', '-s', action='store_true', help='Search status descriptions')

    # Env tools
    p_env = subparsers.add_parser('env', help='Check, diff, or template .env files')
    p_env.add_argument('action', choices=['check', 'diff', 'template'], help='Env action')
    p_env.add_argument('target', help='Target .env or .env.example file')
    p_env.add_argument('other', nargs='?', help='Second .env file for diff')
    p_env.add_argument('--show-values', action='store_true', help='Show example values in diff')

    # Diff tools
    p_diff = subparsers.add_parser('diff', help='Compare two files or strings')
    p_diff.add_argument('left', help='Left file path or inline string')
    p_diff.add_argument('right', help='Right file path or inline string')
    p_diff.add_argument('--json', action='store_true', help='Compare structurally as JSON')
    p_diff.add_argument('--context', '-c', type=int, default=3, help='Context lines for unified diff')

    # Interactive mode
    subparsers.add_parser('interactive', aliases=['shell'], help='Launch interactive DevToolKit shell')

    commands = {
        'color': cmd_color,
        'password': cmd_password,
        'timestamp': cmd_timestamp,
        'uuid': cmd_uuid,
        'hash': cmd_hash,
        'base64': cmd_base64_tool,
        'json': cmd_json,
        'lorem': cmd_lorem,
        'url': cmd_url,
        'units': cmd_units,
        'emoji': cmd_emoji,
        'regex': cmd_regex,
        'jwt': cmd_jwt,
        'cron': cmd_cron,
        'md': cmd_markdown,
        'git-log': cmd_git_log,
        'ip': cmd_ip,
        'text': cmd_text,
        'http': cmd_http,
        'env': cmd_env,
        'diff': cmd_diff,
    }
    return parser, commands


def main():
    parser, commands = build_parser()
    args = parser.parse_args()

    if not args.tool:
        parser.print_help()
        return

    if args.tool in ('interactive', 'shell'):
        run_interactive_shell(parser, commands)
        return

    commands[args.tool](args)


if __name__ == '__main__':
    main()
