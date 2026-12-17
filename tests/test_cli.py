"""Integration tests for the command-line interface and examples."""

from pathlib import Path
import tempfile
import unittest

from src.cli import EXIT_ERROR, EXIT_SUCCESS, main

EXAMPLES_DIR = Path(__file__).resolve().parent.parent / "examples"


class TestCli(unittest.TestCase):
    """End-to-end tests for CLI translation and error handling."""

    def test_cli_translates_file_to_yaml(self) -> None:
        """Translate a temporary input file and verify YAML output."""
        with tempfile.TemporaryDirectory() as tmp_dir:
            tmp_path = Path(tmp_dir)
            input_file = tmp_path / "input.conf"
            output_file = tmp_path / "output.yaml"
            input_file.write_text(
                "NB. Sample config\n"
                "PORT is 9000;\n"
                '{ SERVICE = "api", PORT = ^[PORT], }\n',
                encoding="utf-8",
            )
            exit_code = main(["-i", str(input_file), "-o", str(output_file)])
            self.assertEqual(exit_code, EXIT_SUCCESS)
            expected = "SERVICE: api\nPORT: 9000\n"
            self.assertEqual(output_file.read_text(encoding="utf-8"), expected)

    def test_cli_reports_syntax_error(self) -> None:
        """Return EXIT_ERROR when input contains a syntax error."""
        with tempfile.TemporaryDirectory() as tmp_dir:
            tmp_path = Path(tmp_dir)
            input_file = tmp_path / "bad.conf"
            output_file = tmp_path / "out.yaml"
            input_file.write_text("{ bad_key = 1 }\n", encoding="utf-8")
            exit_code = main(["-i", str(input_file), "-o", str(output_file)])
            self.assertEqual(exit_code, EXIT_ERROR)
            self.assertFalse(output_file.exists())

    def test_cli_reports_missing_file(self) -> None:
        """Return EXIT_ERROR when input file does not exist."""
        with tempfile.TemporaryDirectory() as tmp_dir:
            tmp_path = Path(tmp_dir)
            missing = tmp_path / "nope.conf"
            output_file = tmp_path / "out.yaml"
            exit_code = main(["-i", str(missing), "-o", str(output_file)])
            self.assertEqual(exit_code, EXIT_ERROR)

    def test_domain_examples_translate_successfully(self) -> None:
        """Verify both domain configuration examples translate to YAML."""
        example_files = [
            EXAMPLES_DIR / "web_server.conf",
            EXAMPLES_DIR / "smart_home.conf",
        ]
        with tempfile.TemporaryDirectory() as tmp_dir:
            tmp_path = Path(tmp_dir)
            for example in example_files:
                out_file = tmp_path / f"{example.stem}.yaml"
                code = main(["-i", str(example), "-o", str(out_file)])
                self.assertEqual(code, EXIT_SUCCESS)
                content = out_file.read_text(encoding="utf-8")
                self.assertTrue(content.strip())


if __name__ == "__main__":
    unittest.main()
