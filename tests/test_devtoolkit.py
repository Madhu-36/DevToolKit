"""Tests for DevToolKit utilities."""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from devtoolkit import hex_to_rgb, rgb_to_hsl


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
        """Password should be generated (tested via CLI)."""
        # Functional test — just ensure no crash
        import subprocess
        result = subprocess.run(
            [sys.executable, 'devtoolkit.py', 'password', '--length', '8'],
            capture_output=True, text=True,
            cwd=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        )
        assert result.returncode == 0
        assert 'Generated:' in result.stdout


class TestTimestamp:
    def test_now(self):
        import subprocess
        result = subprocess.run(
            [sys.executable, 'devtoolkit.py', 'timestamp', 'now'],
            capture_output=True, text=True,
            cwd=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        )
        assert result.returncode == 0
        assert 'Unix:' in result.stdout


class TestUUID:
    def test_generate_uuid(self):
        import subprocess
        result = subprocess.run(
            [sys.executable, 'devtoolkit.py', 'uuid'],
            capture_output=True, text=True,
            cwd=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        )
        assert result.returncode == 0
        assert 'UUID:' in result.stdout


class TestHash:
    def test_sha256(self):
        import subprocess
        result = subprocess.run(
            [sys.executable, 'devtoolkit.py', 'hash', 'sha256', 'hello'],
            capture_output=True, text=True,
            cwd=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        )
        assert result.returncode == 0
        assert '2cf24dba' in result.stdout  # Known SHA256 prefix for "hello"


if __name__ == '__main__':
    import pytest
    pytest.main([__file__, '-v'])
