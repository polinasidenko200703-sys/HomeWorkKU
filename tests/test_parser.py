"""Unit tests for the configuration parser and constant evaluator."""

import unittest

from src.errors import ConfigSemanticError, ConfigSyntaxError
from src.evaluator import evaluate_program
from src.parser import parse_config


def _eval_source(source: str) -> object:
    """Parse and evaluate a configuration source string."""
    return evaluate_program(parse_config(source))


class TestParserAndEvaluator(unittest.TestCase):
    """Tests covering all Variant 18 grammar and evaluation constructs."""

    def test_numbers_and_strings(self) -> None:
        """Parse positive integers and double-quoted strings."""
        source = '{ PORT = 8080, TITLE = "Web App", EMPTY = "" }'
        expected = {"PORT": 8080, "TITLE": "Web App", "EMPTY": ""}
        self.assertEqual(_eval_source(source), expected)

    def test_unicode_and_escaped_strings(self) -> None:
        """Parse Cyrillic strings and escaped quotes inside strings."""
        source = r'{ MSG = "Привет, \"мир\"", PATH = "C:\\data" }'
        expected = {"MSG": 'Привет, "мир"', "PATH": r"C:\data"}
        self.assertEqual(_eval_source(source), expected)

    def test_single_line_comments(self) -> None:
        """Ignore NB. single-line comments in any position."""
        source = (
            "NB. Header comment\n"
            "PORT is 443; NB. inline comment\n"
            "{\n"
            "  NB. Inside dictionary\n"
            "  PORT = ^[PORT],\n"
            "  NB = 7,\n"
            "}\n"
            "NB. Trailing comment without newline"
        )
        expected = {"PORT": 443, "NB": 7}
        self.assertEqual(_eval_source(source), expected)

    def test_empty_and_trailing_comma_dicts(self) -> None:
        """Parse empty dictionaries and trailing commas."""
        source = "{ EMPTY = {}, ONE = 1, }"
        expected = {"EMPTY": {}, "ONE": 1}
        self.assertEqual(_eval_source(source), expected)

    def test_nested_dictionaries(self) -> None:
        """Parse multi-level nested dictionaries."""
        source = (
            "{\n"
            "  APP = {\n"
            '    NAME = "core",\n'
            "    DB = {\n"
            '      HOST = "db.local",\n'
            "      PORT = 5432,\n"
            "    },\n"
            "  },\n"
            "}"
        )
        expected = {
            "APP": {
                "NAME": "core",
                "DB": {"HOST": "db.local", "PORT": 5432},
            }
        }
        self.assertEqual(_eval_source(source), expected)

    def test_constants_with_nesting_and_reuse(self) -> None:
        """Resolve chained and nested compile-time constants."""
        source = (
            'HOST is "127.0.0.1";\n'
            "ENDPOINT is { HOST = ^[HOST], PORT = 8000, };\n"
            "{\n"
            "  PRIMARY = ^[ENDPOINT],\n"
            "  BACKUP = ^[ENDPOINT],\n"
            "}"
        )
        expected = {
            "PRIMARY": {"HOST": "127.0.0.1", "PORT": 8000},
            "BACKUP": {"HOST": "127.0.0.1", "PORT": 8000},
        }
        result = _eval_source(source)
        self.assertEqual(result, expected)
        self.assertIsNot(result["PRIMARY"], result["BACKUP"])

    def test_root_constant_reference(self) -> None:
        """Allow a constant reference as the root value."""
        source = 'GREETING is "Hello";\n^[GREETING]'
        self.assertEqual(_eval_source(source), "Hello")

    def test_invalid_numbers_raise_syntax_error(self) -> None:
        """Reject zero, leading zeros, negative, and float literals."""
        invalid_cases = [
            "{ VAL = 0 }",
            "{ VAL = 012 }",
            "{ VAL = -5 }",
            "{ VAL = 3.14 }",
        ]
        for case in invalid_cases:
            with self.assertRaises(ConfigSyntaxError):
                parse_config(case)

    def test_invalid_names_raise_syntax_error(self) -> None:
        """Reject identifiers outside [A-Z]+."""
        invalid_cases = [
            "{ port = 80 }",
            "{ Port = 80 }",
            "{ PORT_NUM = 80 }",
            "{ PORT1 = 80 }",
            "lower is 1;\n{ A = 1 }",
        ]
        for case in invalid_cases:
            with self.assertRaises(ConfigSyntaxError):
                parse_config(case)

    def test_malformed_syntax_raises_syntax_error(self) -> None:
        """Reject missing commas, semicolons, or unclosed braces."""
        invalid_cases = [
            "{ A = 1 B = 2 }",
            "A is 1\n{ B = ^[A] }",
            '{ A = "unterminated }',
            "{ A = 1",
        ]
        for case in invalid_cases:
            with self.assertRaises(ConfigSyntaxError):
                parse_config(case)

    def test_semantic_errors(self) -> None:
        """Reject undefined constants, duplicate constants, and dup keys."""
        invalid_cases = [
            "{ A = ^[MISSING] }",
            "A is 1;\nA is 2;\n{ B = ^[A] }",
            "{ A = 1, A = 2 }",
        ]
        for case in invalid_cases:
            with self.assertRaises(ConfigSemanticError):
                _eval_source(case)


if __name__ == "__main__":
    unittest.main()
