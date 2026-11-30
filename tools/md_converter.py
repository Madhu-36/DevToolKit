"""Markdown to HTML converter with syntax highlighting support."""

import re
import sys
import html


def markdown_to_html(text: str) -> str:
    """Convert basic Markdown to HTML."""
    lines = text.split('\n')
    html_lines = []
    in_code_block = False
    in_list = False
    in_ordered_list = False
    code_lang = ""

    for line in lines:
        # Fenced code blocks
        if line.strip().startswith('```'):
            if in_code_block:
                html_lines.append('</code></pre>')
                in_code_block = False
            else:
                code_lang = line.strip()[3:].strip()
                lang_attr = f' class="language-{code_lang}"' if code_lang else ''
                html_lines.append(f'<pre><code{lang_attr}>')
                in_code_block = True
            continue

        if in_code_block:
            html_lines.append(html.escape(line))
            continue

        # Empty line
        if not line.strip():
            if in_list:
                html_lines.append('</ul>')
                in_list = False
            if in_ordered_list:
                html_lines.append('</ol>')
                in_ordered_list = False
            html_lines.append('')
            continue

        # Headers
        header_match = re.match(r'^(#{1,6})\s+(.+)$', line)
        if header_match:
            level = len(header_match.group(1))
            content = _inline_format(header_match.group(2))
            anchor = re.sub(r'[^a-z0-9-]', '', header_match.group(2).lower().replace(' ', '-'))
            html_lines.append(f'<h{level} id="{anchor}">{content}</h{level}>')
            continue

        # Horizontal rule
        if re.match(r'^(-{3,}|\*{3,}|_{3,})$', line.strip()):
            html_lines.append('<hr>')
            continue

        # Unordered list
        list_match = re.match(r'^(\s*)[*+-]\s+(.+)$', line)
        if list_match:
            if not in_list:
                html_lines.append('<ul>')
                in_list = True
            content = _inline_format(list_match.group(2))
            html_lines.append(f'  <li>{content}</li>')
            continue

        # Ordered list
        ol_match = re.match(r'^(\s*)\d+\.\s+(.+)$', line)
        if ol_match:
            if not in_ordered_list:
                html_lines.append('<ol>')
                in_ordered_list = True
            content = _inline_format(ol_match.group(2))
            html_lines.append(f'  <li>{content}</li>')
            continue

        # Blockquote
        if line.startswith('>'):
            content = _inline_format(line.lstrip('> '))
            html_lines.append(f'<blockquote>{content}</blockquote>')
            continue

        # Paragraph
        content = _inline_format(line)
        html_lines.append(f'<p>{content}</p>')

    # Close any open lists
    if in_list:
        html_lines.append('</ul>')
    if in_ordered_list:
        html_lines.append('</ol>')
    if in_code_block:
        html_lines.append('</code></pre>')

    return '\n'.join(html_lines)


def _inline_format(text: str) -> str:
    """Apply inline Markdown formatting."""
    # Bold + Italic
    text = re.sub(r'\*\*\*(.+?)\*\*\*', r'<strong><em>\1</em></strong>', text)
    # Bold
    text = re.sub(r'\*\*(.+?)\*\*', r'<strong>\1</strong>', text)
    text = re.sub(r'__(.+?)__', r'<strong>\1</strong>', text)
    # Italic
    text = re.sub(r'\*(.+?)\*', r'<em>\1</em>', text)
    text = re.sub(r'_(.+?)_', r'<em>\1</em>', text)
    # Strikethrough
    text = re.sub(r'~~(.+?)~~', r'<del>\1</del>', text)
    # Inline code
    text = re.sub(r'`(.+?)`', r'<code>\1</code>', text)
    # Links
    text = re.sub(r'\[(.+?)\]\((.+?)\)', r'<a href="\2">\1</a>', text)
    # Images
    text = re.sub(r'!\[(.+?)\]\((.+?)\)', r'<img src="\2" alt="\1">', text)

    return text


def wrap_html(body: str, title: str = "Converted Document") -> str:
    """Wrap converted HTML in a full document with basic styling."""
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{html.escape(title)}</title>
    <style>
        body {{
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Helvetica, Arial, sans-serif;
            max-width: 800px;
            margin: 40px auto;
            padding: 0 20px;
            line-height: 1.6;
            color: #333;
        }}
        pre {{
            background: #f6f8fa;
            padding: 16px;
            border-radius: 6px;
            overflow-x: auto;
        }}
        code {{
            background: #f0f0f0;
            padding: 2px 6px;
            border-radius: 3px;
            font-size: 0.9em;
        }}
        pre code {{
            background: none;
            padding: 0;
        }}
        blockquote {{
            border-left: 4px solid #ddd;
            margin: 0;
            padding: 0 16px;
            color: #666;
        }}
        hr {{
            border: none;
            border-top: 1px solid #ddd;
            margin: 24px 0;
        }}
        a {{ color: #0366d6; }}
        img {{ max-width: 100%; }}
    </style>
</head>
<body>
{body}
</body>
</html>"""


if __name__ == "__main__":
    if len(sys.argv) > 1:
        filepath = sys.argv[1]
        try:
            with open(filepath, 'r', encoding='utf-8') as f:
                md_text = f.read()
            html_output = markdown_to_html(md_text)

            if '--full' in sys.argv:
                html_output = wrap_html(html_output, title=filepath)

            if '--output' in sys.argv:
                idx = sys.argv.index('--output')
                out_path = sys.argv[idx + 1]
                with open(out_path, 'w', encoding='utf-8') as f:
                    f.write(html_output)
                print(f"✅ Written to {out_path}")
            else:
                print(html_output)
        except FileNotFoundError:
            print(f"❌ File not found: {filepath}")
    else:
        print("Usage: python md_converter.py <file.md> [--full] [--output file.html]")
