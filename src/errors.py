"""Custom exception types for configuration parsing and translation."""


class ConfigError(Exception):
    """Base exception for all configuration translation errors."""


class ConfigSyntaxError(ConfigError):
    """Raised when input text violates the configuration grammar."""

    def __init__(self, message: str, line: int, column: int) -> None:
        """Initialize a syntax error with location metadata."""
        self.line = line
        self.column = column
        formatted = f"Syntax error at line {line}, column {column}: {message}"
        super().__init__(formatted)


class ConfigSemanticError(ConfigError):
    """Raised when semantic rules are violated during evaluation."""
