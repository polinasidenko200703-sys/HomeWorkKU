"""Unit tests for the YAML serializer."""

import unittest

from src.serializer import serialize_yaml


class TestYamlSerializer(unittest.TestCase):
    """Tests for formatting numbers, strings, and nested dicts as YAML."""

    def test_serialize_nested_dict(self) -> None:
        """Serialize nested dictionaries with two-space indentation."""
        data = {
            "SERVER": {
                "HOST": "localhost",
                "PORT": 8080,
                "EMPTY": {},
            }
        }
        expected = (
            "SERVER:\n"
            "  HOST: localhost\n"
            "  PORT: 8080\n"
            "  EMPTY: {}\n"
        )
        self.assertEqual(serialize_yaml(data), expected)

    def test_serialize_special_strings_quoted(self) -> None:
        """Quote strings that resemble YAML keywords, numbers, or specials."""
        data = {
            "BOOLWORD": "true",
            "NUMSTR": "123",
            "COLON": "a: b",
            "EMPTY": "",
            "SPACES": " padded ",
        }
        expected = (
            'BOOLWORD: "true"\n'
            'NUMSTR: "123"\n'
            'COLON: "a: b"\n'
            'EMPTY: ""\n'
            'SPACES: " padded "\n'
        )
        self.assertEqual(serialize_yaml(data), expected)

    def test_serialize_empty_root_dict(self) -> None:
        """Serialize an empty root dictionary."""
        self.assertEqual(serialize_yaml({}), "{}\n")

    def test_serialize_scalar_root(self) -> None:
        """Serialize scalar root values."""
        self.assertEqual(serialize_yaml(42), "42\n")
        self.assertEqual(serialize_yaml("hello"), "hello\n")


if __name__ == "__main__":
    unittest.main()
