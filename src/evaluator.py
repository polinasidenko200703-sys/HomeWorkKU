"""Evaluator that resolves compile-time constants into Python values."""

from copy import deepcopy
from typing import Any

from src.errors import ConfigSemanticError
from src.parser import ConstDecl, ConstRef, DictNode, ProgramNode


def _resolve_dict(
    node: DictNode,
    constants: dict[str, Any],
) -> dict[str, Any]:
    """Evaluate a DictNode into a Python dictionary."""
    result: dict[str, Any] = {}
    for key, raw_value in node.entries:
        if key in result:
            raise ConfigSemanticError(f"Duplicate dictionary key: {key}")
        result[key] = _resolve_value(raw_value, constants)
    return result


def _resolve_value(node: Any, constants: dict[str, Any]) -> Any:
    """Resolve an AST value node using the table of declared constants."""
    if isinstance(node, ConstRef):
        if node.name not in constants:
            raise ConfigSemanticError(f"Undefined constant: {node.name}")
        return deepcopy(constants[node.name])
    if isinstance(node, DictNode):
        return _resolve_dict(node, constants)
    return node


def _register_constant(
    decl: ConstDecl,
    constants: dict[str, Any],
) -> None:
    """Evaluate and store a single constant declaration."""
    if decl.name in constants:
        raise ConfigSemanticError(f"Duplicate constant: {decl.name}")
    constants[decl.name] = _resolve_value(decl.value, constants)


def evaluate_program(program: ProgramNode) -> Any:
    """Evaluate all constant declarations and resolve the root value."""
    constants: dict[str, Any] = {}
    for decl in program.declarations:
        _register_constant(decl, constants)
    return _resolve_value(program.root, constants)
