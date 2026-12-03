"""Tests for DevToolKit utilities."""

import os
import subprocess
import sys

ROOT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT_DIR)

from devtoolkit import hex_to_rgb, rgb_to_hsl


def _run_cli(*args, input_text=None):
    """Run devtoolkit.py with the given CLI arguments and return CompletedProcess."""
    return subprocess.run(
        [sys.executable, 'devtoolkit.py', *args],
        input=input_text,
        capture_output=True,
        text=True,
        encoding='utf-8',
        cwd=ROOT_DIR,
    )


class TestColorConverter:
    def test_hex_to_rgb_full(self):
        assert hex_to_rgb("#ff5733") == (255, 87, 51)

    def test_hex_to_rgb_short(self):
        assert hex_to_rgb("#fff") == (255, 255, 255)

    def test_hex_to_rgb_no_hash(self):
        assert hex_to_rgb("000000") == (0, 0, 0)

    def test_rgb_to_hsl_red(self):
        h, s, l = rgb_to_hsl(255, 0, 0)
        assert h == 0
        assert s == 100
        assert l == 50

    def test_rgb_to_hsl_white(self):
        h, s, l = rgb_to_hsl(255, 255, 255)
        assert l == 100
        assert s == 0

    def test_rgb_to_hsl_black(self):
        h, s, l = rgb_to_hsl(0, 0, 0)
        assert l == 0


class TestPasswordGenerator:
    def test_password_length(self):
        """Password should be generated via CLI."""
        result = _run_cli('password', '--length', '8')
        assert result.returncode == 0
        assert 'Generated:' in result.stdout

    def test_password_count(self):
        """Multiple passwords should be generated when --count is specified."""
        result = _run_cli('password', '--length', '10', '--count', '3')
        assert result.returncode == 0
        assert result.stdout.count('Generated:') == 3


class TestTimestamp:
    def test_now(self):
        result = _run_cli('timestamp', 'now')
        assert result.returncode == 0
        assert 'Unix:' in result.stdout


class TestUUID:
    def test_generate_uuid(self):
        result = _run_cli('uuid')
        assert result.returncode == 0
        assert 'UUID:' in result.stdout


class TestHash:
    def test_sha256(self):
        result = _run_cli('hash', 'sha256', 'hello')
        assert result.returncode == 0
        assert '2cf24dba' in result.stdout  # Known SHA256 prefix for "hello"


class TestCoreCLI:
    def test_base64_roundtrip(self):
        enc = _run_cli('base64', 'encode', 'DevToolKit')
        assert enc.returncode == 0
        assert 'RGV2VG9vbEtpdA==' in enc.stdout

        dec = _run_cli('base64', 'decode', 'RGV2VG9vbEtpdA==')
        assert dec.returncode == 0
        assert 'DevToolKit' in dec.stdout

    def test_json_valid_and_invalid(self):
        ok = _run_cli('json', '{"a": 1}')
        assert ok.returncode == 0
        assert 'Valid JSON' in ok.stdout

        bad = _run_cli('json', '{bad}')
        assert bad.returncode == 0
        assert 'Invalid JSON' in bad.stdout

    def test_units_supported_and_unsupported(self):
        px = _run_cli('units', '16px', '--to', 'rem')
        assert px.returncode == 0
        assert '1.0000 rem' in px.stdout

        unsupported = _run_cli('units', '50vh')
        assert unsupported.returncode == 0
        assert 'Error:' in unsupported.stdout


class TestIntegratedToolsCLI:
    def test_emoji_cli(self):
        result = _run_cli('emoji', 'rocket')
        assert result.returncode == 0
        assert 'rocket' in result.stdout

    def test_regex_cli(self):
        result = _run_cli('regex', r'\d+', 'Order 42')
        assert result.returncode == 0
        assert 'Found 1 match' in result.stdout

    def test_cron_cli(self):
        result = _run_cli('cron', '@daily')
        assert result.returncode == 0
        assert '0 0 * * *' in result.stdout

    def test_md_cli(self):
        result = _run_cli('md', '# Hello')
        assert result.returncode == 0
        assert '<h1' in result.stdout

    def test_jwt_cli(self):
        token = (
            'eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.'
            'eyJzdWIiOiIxMjM0NTY3ODkwIiwibmFtZSI6Ik1hZGh1IiwiaWF0IjoxNTE2MjM5MDIyfQ.'
            'SflKxwRJSMeKKF2QT4fwpMeJf36POk6yJV_adQssw5c'
        )
        result = _run_cli('jwt', token)
        assert result.returncode == 0
        assert 'HS256' in result.stdout

    def test_text_cli(self):
        result = _run_cli('text', 'helloWorld Example', '--style', 'snake')
        assert result.returncode == 0
        assert 'hello_world_example' in result.stdout

    def test_http_cli(self):
        result = _run_cli('http', '429')
        assert result.returncode == 0
        assert 'Too Many Requests' in result.stdout

    def test_version_and_stdin(self):
        ver = _run_cli('--version')
        assert ver.returncode == 0
        assert '1.2.0' in ver.stdout

        piped = _run_cli('json', '-', input_text='{"ok": true}')
        assert piped.returncode == 0
        assert 'Valid JSON' in piped.stdout

    def test_env_cli(self, tmp_path):
        env_file = tmp_path / '.env'
        env_file.write_text('APP_NAME=DevToolKit\n', encoding='utf-8')
        result = _run_cli('env', 'check', str(env_file))
        assert result.returncode == 0
        assert 'No issues found' in result.stdout

    def test_diff_cli(self):
        result = _run_cli('diff', '{"a": 1}', '{"a": 2}', '--json')
        assert result.returncode == 0
        assert '$.a: 1 -> 2' in result.stdout

    def test_interactive_cli(self):
        result = _run_cli('interactive', input_text='http 418\nexit\n')
        assert result.returncode == 0
        assert "I'm a Teapot" in result.stdout
        assert 'Bye!' in result.stdout


if __name__ == '__main__':
    import pytest
    pytest.main([__file__, '-v'])
