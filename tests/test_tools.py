"""Tests for bonus tools."""

import sys
import os

# Add project root to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


class TestEmojiTool:
    def test_lookup_known(self):
        from tools.emoji import lookup
        result = lookup('rocket')
        assert '🚀' in result

    def test_lookup_unknown(self):
        from tools.emoji import lookup
        result = lookup('xyznonexistent')
        assert 'Unknown' in result or '❓' in result

    def test_list_all(self):
        from tools.emoji import list_all
        result = list_all()
        assert 'Available Emojis' in result
        assert '🚀' in result

    def test_search(self):
        from tools.emoji import search
        result = search('fire')
        assert '🔥' in result


class TestRegexTester:
    def test_basic_match(self):
        from tools.regex_tester import test_regex
        result = test_regex(r'\d+', 'Order 42 and 73')
        assert 'Found 2 match' in result
        assert '42' in result
        assert '73' in result

    def test_no_match(self):
        from tools.regex_tester import test_regex
        result = test_regex(r'\d+', 'no numbers here')
        assert 'No matches' in result

    def test_invalid_pattern(self):
        from tools.regex_tester import test_regex
        result = test_regex(r'[invalid', 'test')
        assert 'Invalid regex' in result

    def test_explain(self):
        from tools.regex_tester import explain_regex
        result = explain_regex("")
        assert 'Quick Reference' in result


class TestJWTDecoder:
    def test_decode_valid(self):
        from tools.jwt_decoder import decode_jwt
        # Standard test JWT from jwt.io
        token = "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOiIxMjM0NTY3ODkwIiwibmFtZSI6Ik1hZGh1IiwiaWF0IjoxNTE2MjM5MDIyfQ.SflKxwRJSMeKKF2QT4fwpMeJf36POk6yJV_adQssw5c"
        result = decode_jwt(token)
        assert 'JWT Header' in result
        assert 'HS256' in result
        assert 'Madhu' in result

    def test_decode_invalid(self):
        from tools.jwt_decoder import decode_jwt
        result = decode_jwt("not.a.valid.jwt.token")
        assert 'Invalid JWT' in result

    def test_decode_two_parts(self):
        from tools.jwt_decoder import decode_jwt
        result = decode_jwt("only.two")
        assert 'Invalid JWT' in result


class TestCronParser:
    def test_every_minute(self):
        from tools.cron_parser import parse_cron
        result = parse_cron("* * * * *")
        assert 'Every minute' in result

    def test_specific_time(self):
        from tools.cron_parser import parse_cron
        result = parse_cron("30 9 * * *")
        assert '30' in result
        assert '9' in result

    def test_preset(self):
        from tools.cron_parser import parse_cron
        result = parse_cron("@daily")
        assert 'midnight' in result.lower() or '0 0' in result

    def test_invalid_fields(self):
        from tools.cron_parser import parse_cron
        result = parse_cron("* *")
        assert 'Invalid' in result


class TestMarkdownConverter:
    def test_header(self):
        from tools.md_converter import markdown_to_html
        result = markdown_to_html("# Hello World")
        assert '<h1' in result
        assert 'Hello World' in result

    def test_bold(self):
        from tools.md_converter import markdown_to_html
        result = markdown_to_html("**bold text**")
        assert '<strong>' in result

    def test_link(self):
        from tools.md_converter import markdown_to_html
        result = markdown_to_html("[click](https://example.com)")
        assert '<a href="https://example.com">' in result

    def test_code_block(self):
        from tools.md_converter import markdown_to_html
        result = markdown_to_html("```python\nprint('hi')\n```")
        assert '<pre>' in result
        assert '<code' in result

    def test_list(self):
        from tools.md_converter import markdown_to_html
        result = markdown_to_html("- item 1\n- item 2")
        assert '<ul>' in result
        assert '<li>' in result


class TestIPLookup:
    def test_valid_ipv4(self):
        from tools.ip_lookup import _is_valid_ipv4
        assert _is_valid_ipv4("192.168.1.1") is True
        assert _is_valid_ipv4("8.8.8.8") is True

    def test_invalid_ipv4(self):
        from tools.ip_lookup import _is_valid_ipv4
        assert _is_valid_ipv4("999.999.999.999") is False
        assert _is_valid_ipv4("not_an_ip") is False

    def test_private_detection(self):
        from tools.ip_lookup import _is_private
        assert _is_private([192, 168, 1, 1]) is True
        assert _is_private([10, 0, 0, 1]) is True
        assert _is_private([172, 16, 0, 1]) is True
        assert _is_private([8, 8, 8, 8]) is False

    def test_classify(self):
        from tools.ip_lookup import _classify_ipv4
        assert 'Class A' in _classify_ipv4([10, 0, 0, 1])
        assert 'Class C' in _classify_ipv4([192, 168, 1, 1])

    def test_hex_conversion(self):
        from tools.ip_lookup import ip_to_hex
        assert ip_to_hex("192.168.1.1") == "0xc0a80101"


class TestTextTools:
    def test_tokenize_camel_and_snake(self):
        from tools.text_tools import tokenize_words
        assert tokenize_words("getUserID_v2") == ['get', 'user', 'id', 'v2']

    def test_convert_case_styles(self):
        from tools.text_tools import convert_case
        assert convert_case("hello world", "camel") == "helloWorld"
        assert convert_case("hello world", "pascal") == "HelloWorld"
        assert convert_case("helloWorld", "snake") == "hello_world"
        assert convert_case("helloWorld", "kebab") == "hello-world"
        assert convert_case("helloWorld", "constant") == "HELLO_WORLD"

    def test_slug_unicode(self):
        from tools.text_tools import to_slug
        assert to_slug("Café & DevToolKit v1.1!") == "cafe-devtoolkit-v1-1"

    def test_text_stats(self):
        from tools.text_tools import text_stats
        stats = text_stats("hello world\nsecond line")
        assert "Words:" in stats
        assert "4" in stats
        assert "Lines:" in stats


class TestHTTPLookup:
    def test_lookup_known(self):
        from tools.http_lookup import lookup_status
        res = lookup_status("418")
        assert "I'm a Teapot" in res

    def test_lookup_unknown_and_invalid(self):
        from tools.http_lookup import lookup_status
        assert "not in the built-in catalog" in lookup_status("599")
        assert "Invalid HTTP status code" in lookup_status("abc")

    def test_list_filter(self):
        from tools.http_lookup import list_statuses
        res = list_statuses("4xx")
        assert "404" in res
        assert "200" not in res

    def test_search(self):
        from tools.http_lookup import search_statuses
        res = search_statuses("timeout")
        assert "408" in res
        assert "504" in res


if __name__ == '__main__':
    import pytest
    pytest.main([__file__, '-v'])
