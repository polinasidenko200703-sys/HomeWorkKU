"""Syntax parser for the educational configuration language."""

from dataclasses import dataclass
from typing import Any

from pyparsing import (
    DelimitedList,
    Forward,
    Group,
    Keyword,
    Optional,
    ParseException,
    ParseResults,
    ParserElement,
    QuotedString,
    Regex,
    Suppress,
    ZeroOrMore,
)

from src.errors import ConfigSyntaxError

COMMENT_PATTERN = r"NB\.[^\n]*"
NAME_PATTERN = r"[A-Z]+(?![A-Za-z0-9_])"
NUMBER_PATTERN = r"[1-9][0-9]*(?![0-9A-Za-z_])"


@dataclass(frozen=True)
class ConstRef:
    """AST node representing a compile-time constant reference."""

    name: str


@dataclass(frozen=True)
class ConstDecl:
    """AST node representing a compile-time constant declaration."""

    name: str
    value: Any


@dataclass(frozen=True)
class DictNode:
    """AST node representing a dictionary literal."""

    entries: tuple[tuple[str, Any], ...]


@dataclass(frozen=True)
class ProgramNode:
    """AST node representing a full configuration document."""

    declarations: tuple[ConstDecl, ...]
    root: Any


def _to_number(tokens: ParseResults) -> int:
    """Convert a matched positive integer token to an int."""
    return int(tokens[0])


def _to_const_ref(tokens: ParseResults) -> ConstRef:
    """Build a ConstRef node from a parsed constant reference."""
    return ConstRef(name=tokens[0])


def _to_const_decl(tokens: ParseResults) -> ConstDecl:
    """Build a ConstDecl node from a parsed declaration."""
    return ConstDecl(name=tokens[0], value=tokens[1])


def _to_dict_entry(tokens: ParseResults) -> tuple[str, Any]:
    """Build a key-value pair from a parsed dictionary entry."""
    return (tokens[0], tokens[1])


def _to_dict_node(tokens: ParseResults) -> DictNode:
    """Build a DictNode from parsed dictionary entries."""
    return DictNode(entries=tuple(tokens))


def _to_program_node(tokens: ParseResults) -> ProgramNode:
    """Build a ProgramNode from declarations and the root value."""
    declarations = tuple(tokens["declarations"])
    root_value = tokens["root"]
    return ProgramNode(declarations=declarations, root=root_value)


def build_grammar() -> ParserElement:
    """Construct the pyparsing grammar for the configuration language."""
    comment = Regex(COMMENT_PATTERN)
    name = Regex(NAME_PATTERN).set_name("identifier")
    number = Regex(NUMBER_PATTERN).set_name("number")
    number.set_parse_action(_to_number)
    string = QuotedString('"', esc_char="\\").set_name("string")

    const_ref = Suppress("^[") + name + Suppress("]")
    const_ref.set_parse_action(_to_const_ref)

    value = Forward()
    entry = (name + Suppress("=") + value).set_parse_action(_to_dict_entry)
    entries = Optional(
        DelimitedList(entry, delim=",") + Optional(Suppress(","))
    )
    dictionary = Suppress("{") + entries + Suppress("}")
    dictionary.set_parse_action(_to_dict_node)

    value <<= number | string | dictionary | const_ref

    const_decl = name + Suppress(Keyword("is")) + value + Suppress(";")
    const_decl.set_parse_action(_to_const_decl)

    declarations = Group(ZeroOrMore(const_decl))("declarations")
    program = declarations + value("root")
    program.set_parse_action(_to_program_node)
    program.ignore(comment)
    return program


_GRAMMAR = build_grammar()


def parse_config(source: str) -> ProgramNode:
    """Parse configuration source text into a ProgramNode AST."""
    try:
        parsed = _GRAMMAR.parse_string(source, parse_all=True)
    except ParseException as exc:
        raise ConfigSyntaxError(exc.msg, exc.lineno, exc.col) from exc
    return parsed[0]
