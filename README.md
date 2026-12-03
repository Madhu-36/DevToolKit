# 🛠️ DevToolKit

> A collection of **21 handy developer utilities** — right from your terminal. No dependencies required.

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![PRs Welcome](https://img.shields.io/badge/PRs-welcome-brightgreen.svg)](CONTRIBUTING.md)
[![Python 3.10+](https://img.shields.io/badge/python-3.10+-blue.svg)](https://python.org)
[![Tests](https://github.com/Madhu-36/DevToolKit/actions/workflows/tests.yml/badge.svg)](https://github.com/Madhu-36/DevToolKit/actions)

## ✨ Features

### Core Tools (`devtoolkit.py`)

| Tool | Command | Description |
|------|---------|-------------|
| 🎨 **Color Converter** | `color` | Convert between HEX, RGB, and HSL color formats |
| 🔑 **Password Generator** | `password` | Generate secure passwords with custom rules |
| 📏 **Unit Converter** | `units` | Convert between developer units (px, rem, em, bytes) |
| 🕐 **Timestamp Tool** | `timestamp` | Convert between Unix timestamps and human-readable dates |
| 🔗 **URL Tools** | `url` | Encode/decode URLs, parse query strings |
| 📦 **Base64** | `base64` | Encode and decode Base64 strings |
| 🧮 **Hash Generator** | `hash` | Generate MD5, SHA-1, SHA-256, SHA-512 hashes |
| 📝 **Lorem Ipsum** | `lorem` | Generate placeholder text |
| 🎲 **UUID Generator** | `uuid` | Generate v4 UUIDs |
| 📊 **JSON Formatter** | `json` | Pretty-print and validate JSON |

### Bonus Tools (`tools/`, also available as `devtoolkit.py` subcommands)

| Tool | Command | File | Description |
|------|---------|------|-------------|
| 🎭 **Emoji Lookup** | `emoji` | `tools/emoji.py` | Search and browse 80+ developer-friendly emojis |
| 🔍 **Regex Tester** | `regex` | `tools/regex_tester.py` | Test patterns with visual match highlighting |
| 🔓 **JWT Decoder** | `jwt` | `tools/jwt_decoder.py` | Decode and inspect JWT tokens (header, payload, claims) |
| ⏰ **Cron Parser** | `cron` | `tools/cron_parser.py` | Explain cron expressions with next run preview |
| 📄 **Markdown → HTML** | `md` | `tools/md_converter.py` | Convert Markdown to styled HTML documents |
| 🌳 **Git Prettifier** | `git-log` | `tools/git_pretty.py` | Beautiful formatted git log views (6 styles) |
| 🌐 **IP Lookup** | `ip` | `tools/ip_lookup.py` | Analyze, classify, and geolocate IP addresses |
| 🔤 **Text & Case Tools** | `text` | `tools/text_tools.py` | Convert cases (camel/snake/kebab/slug) and text stats |
| 📡 **HTTP Status Lookup** | `http` | `tools/http_lookup.py` | Offline HTTP status code reference and keyword search |
| ⚙️ **Dotenv Tools** | `env` | `tools/env_tool.py` | Validate, diff, and template `.env` files |
| 🔀 **Unified & JSON Diff** | `diff` | `tools/diff_tool.py` | Compare files/strings or structural JSON diffs |
| 💬 **Interactive Shell** | `interactive` | `devtoolkit.py` | Run commands in a persistent REPL prompt |

## 🚀 Quick Start

```bash
# Clone the repo
git clone https://github.com/Madhu-36/DevToolKit.git
cd DevToolKit

# Optional: install the `devtoolkit` CLI command locally
pip install .
```

**No dependencies needed!** Everything uses Python standard library.

## 📖 Usage Examples

### 🎨 Color Converter
```bash
$ python devtoolkit.py color "#ff5733"
HEX: #ff5733
RGB: rgb(255, 87, 51)
HSL: hsl(11, 100%, 60%)
```

### 🔑 Password Generator
```bash
$ python devtoolkit.py password --length 20 --special
Generated: Kx$9mPvQ#nW2jR&fLs7!
Strength:  ████████████████████ Very Strong
Length:    20 characters
```

### 🕐 Timestamp Tool
```bash
$ python devtoolkit.py timestamp now
Unix:      1732997000
UTC:       2026-11-30 12:30:00
ISO 8601:  2026-11-30T12:30:00+00:00
Relative:  0 seconds ago
```

### 🔍 Regex Tester
```bash
$ python tools/regex_tester.py "(\d+)" "Order 42 and item 73"
Pattern:  /(\d+)/
Text:     "Order 42 and item 73"
──────────────────────────────────────────────────
✅ Found 2 match(es):

  Match 1:
    Full:     "42"
    Position: 6-8
    Group 1:   "42"

  Match 2:
    Full:     "73"
    Position: 18-20
    Group 1:   "73"

  Highlighted:
    Order [42] and item [73]
```

### 🔓 JWT Decoder
```bash
$ python tools/jwt_decoder.py "eyJhbGciOiJIUzI1NiJ9..."
🔑 JWT Header:
  Algorithm: HS256
  Type:      JWT

📋 JWT Payload:
  {"sub": "1234567890", "name": "Madhu", "iat": 1516239022}

📊 Decoded Claims:
  Subject     : 1234567890
  Name        : Madhu
  Issued At   : 2018-01-18T01:30:22+00:00
```

### ⏰ Cron Parser
```bash
$ python tools/cron_parser.py "*/5 9-17 * * 1-5"
📋 Field Breakdown:
  minute          */5        Every 5 minute(s)
  hour            9-17       From 9 to 17
  day_of_month    *          Every day of month
  month           *          Every month
  day_of_week     1-5        From Monday to Friday

📖 Human-Readable:
  Every 5 minutes

🕐 Next 5 Approximate Runs:
  → 2026-12-01 09:00 (Monday)
  → 2026-12-01 09:05 (Monday)
  ...
```

### 🌐 IP Lookup
```bash
$ python tools/ip_lookup.py 8.8.8.8
🌐 IP Address Analysis: 8.8.8.8
──────────────────────────────────────────────────
  Version:    IPv4
  Class:      Class A
  Private:    No
  📍 Geolocation:
    Country:  United States (US)
    City:     Mountain View
    ISP:      Google LLC
```

### More core tools:
```bash
python devtoolkit.py uuid                              # Generate UUID
python devtoolkit.py uuid --count 5                    # Generate 5 UUIDs
python devtoolkit.py hash sha256 "hello world"         # SHA-256 hash
python devtoolkit.py hash all "hello"                  # All hash algorithms
python devtoolkit.py json '{"key": "value"}'           # Format JSON
python devtoolkit.py base64 encode "Hello World"       # Base64 encode
python devtoolkit.py base64 decode "SGVsbG8gV29ybGQ="  # Base64 decode
python devtoolkit.py lorem --words 100 --paragraphs 3  # Lorem ipsum
python devtoolkit.py url encode "hello world & foo"    # URL encode
python devtoolkit.py url parse "https://example.com/path?q=1"  # Parse URL
python devtoolkit.py units 16px --to rem               # Convert CSS units
python devtoolkit.py units 1024bytes                   # Convert byte units
python devtoolkit.py text "helloWorld" --style snake   # Case conversion & slugs
python devtoolkit.py http 429                          # HTTP status code lookup
python devtoolkit.py env check .env                    # Validate .env syntax & duplicates
python devtoolkit.py diff '{"a":1}' '{"a":2}' --json   # Structural JSON diff
python devtoolkit.py interactive                       # Launch interactive REPL
echo '{"a":1}' | python devtoolkit.py json -           # Pipe input via stdin
```

## 🧪 Running Tests

```bash
pip install pytest
python -m pytest tests/ -v
```

## 🤝 Contributing

Contributions are welcome! Please read [CONTRIBUTING.md](CONTRIBUTING.md) for details.

1. Fork the repo
2. Create your feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## 📄 License

This project is licensed under the MIT License — see [LICENSE](LICENSE) for details.

## 🗺️ Roadmap

- [x] Interactive shell mode (`devtoolkit interactive`)
- [x] Local `pip install .` support (`pyproject.toml`)
- [ ] Plugin system for custom tools
- [ ] Config file support
- [ ] Shell autocompletion
- [ ] PyPI release (`pip install devtoolkit-cli`)

## ⭐ Show Your Support

If you find this useful, give it a **star**! ⭐ It helps others discover the project.

---

Made with ❤️ by [Madhu-36](https://github.com/Madhu-36)
