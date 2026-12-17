"""YAML serializer for evaluated configuration values."""

import re
from typing import Any

INDENT_STEP = 2
INITIAL_INDENT = 0
YAML_KEYWORDS = frozenset(
    {"true", "false", "null", "yes", "no", "on", "off", "~"}
)
PLAIN_STRING_PATTERN = re.compile(
    r"^[A-Za-zА-Яа-яЁё0-9_./+\-][A-Za-zА-Яа-яЁё0-9_./+\- ]*$"
)
NUMERIC_PATTERN = re.compile(r"^[+-]?(\d+(\.\d*)?|\.\d+)([eE][+-]?\d+)?$")


def _escape_double_quoted(text: str) -> str:
    """Escape special characters for a double-quoted YAML string."""
    escaped = text.replace("\\", "\\\\").replace('"', '\\"')
    escaped = escaped.replace("\n", "\\n").replace("\r", "\\r")
    escaped = escaped.replace("\t", "\\t")
    return f'"{escaped}"'


def _is_plain_safe(text: str) -> bool:
    """Check whether a string can be safely emitted as a plain YAML scalar."""
    if not text or text != text.strip():
        return False
    if text.lower() in YAML_KEYWORDS:
        return False
    if NUMERIC_PATTERN.match(text):
        return False
    if text.startswith(("-", "+")):
        return False
    return bool(PLAIN_STRING_PATTERN.match(text))


def _format_scalar(value: Any) -> str:
    """Format an integer or string scalar for YAML output."""
    if isinstance(value, int) and not isinstance(value, bool):
        return str(value)
    if isinstance(value, str):
        if _is_plain_safe(value):
            return value
        return _escape_double_quoted(value)
    raise TypeError(f"Unsupported scalar type: {type(value).__name__}")


def _format_dict(mapping: dict[str, Any], indent: int) -> list[str]:
    """Format a dictionary into indented YAML lines."""
    if not mapping:
        return ["{}"]
    prefix = " " * indent
    lines: list[str] = []
    for key, value in mapping.items():
        if isinstance(value, dict) and value:
            lines.append(f"{prefix}{key}:")
            lines.extend(_format_dict(value, indent + INDENT_STEP))
        elif isinstance(value, dict):
            lines.append(f"{prefix}{key}: {{}}")
        else:
            scalar = _format_scalar(value)
            lines.append(f"{prefix}{key}: {scalar}")
    return lines


def serialize_yaml(value: Any) -> str:
    """Serialize an evaluated configuration value to a YAML string."""
    if isinstance(value, dict):
        lines = _format_dict(value, INITIAL_INDENT)
        return "\n".join(lines) + "\n"
    return _format_scalar(value) + "\n"
