# Changelog

All notable changes to this project will be documented in this file.

## [1.2.0] — 2026-12-03

### ✨ Added
- ⚙️ **Dotenv Tools** (`tools/env_tool.py`, `devtoolkit env`) — `check`, `diff`, and `template` commands for `.env` files
- 🔀 **Unified & JSON Diff** (`tools/diff_tool.py`, `devtoolkit diff`) — Compare files/strings or structural `--json` diffs
- 💬 **Interactive Shell Mode** (`devtoolkit interactive` / `shell`) — Persistent REPL prompt via `shlex`

### 🔧 Changed
- Extracted `build_parser()` in `devtoolkit.py` so CLI and interactive REPL share one command table
- Expanded test suite to 62 tests covering `env`, `diff`, and `interactive`

## [1.1.0] — 2026-11-30

### ✨ Added
- 🔤 **Text & Case Tools** (`tools/text_tools.py`, `devtoolkit text`) — `camel`, `pascal`, `snake`, `kebab`, `constant`, `title`, `slug`, and word/line/reading-time `stats`
- 📡 **HTTP Status Lookup** (`tools/http_lookup.py`, `devtoolkit http`) — Offline lookup, class filtering (`4xx`), and keyword search
- 📦 **PEP 621 Packaging** (`pyproject.toml`) — Installable CLI entry point (`pip install .`) and `--version` flag
- 📥 **Stdin Piping** — Support `-` input across `json`, `hash`, `base64`, and `text`

### 🔧 Changed
- Updated CI workflow to install the package and verify the `devtoolkit` entry point across Python 3.10–3.14
- Updated UTF-8 file handling in `cmd_json`

## [1.0.0] — 2026-11-30

### 🎉 Initial Release

#### Core Tools (devtoolkit.py)
- 🎨 **Color Converter** — HEX ↔ RGB ↔ HSL conversion
- 🔑 **Password Generator** — Secure passwords with strength meter
- 🕐 **Timestamp Tool** — Unix ↔ human-readable date conversion
- 🔗 **URL Tools** — Encode, decode, and parse URLs
- 📦 **Base64** — Encode and decode Base64 strings
- 🧮 **Hash Generator** — MD5, SHA-1, SHA-256, SHA-512
- 📝 **Lorem Ipsum** — Placeholder text generator
- 🎲 **UUID Generator** — v4 UUID generation
- 📊 **JSON Formatter** — Pretty-print and validate JSON
- 📏 **Unit Converter** — px, rem, em, pt, bytes, KB, MB, GB, TB

#### Bonus Tools (tools/)
- 🎭 **Emoji Lookup** — Search and browse 80+ developer emojis
- 🔍 **Regex Tester** — Test patterns with visual match highlighting
- 🔓 **JWT Decoder** — Decode and inspect JWT tokens
- ⏰ **Cron Parser** — Explain cron expressions with next run preview
- 📄 **Markdown → HTML** — Convert Markdown to styled HTML
- 🌳 **Git Log Prettifier** — Beautiful formatted git log views
- 🌐 **IP Lookup** — Analyze, classify, and geolocate IP addresses

#### Project Setup
- MIT License
- Contributing guide
- GitHub Actions CI (Python 3.8–3.12)
- Issue and PR templates
- Comprehensive test suite
