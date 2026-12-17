"""Build a navigable inventory of Python definitions and their source lines."""

import ast
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def build_inventory():
    lines = [
        "# Python source map",
        "",
        "Line ranges refer to the current source tree. Each entry identifies a definition",
        "and its first docstring sentence. Module-level statements are listed separately.",
        "",
    ]
    for source in sorted((ROOT / "src").rglob("*.py")):
        tree = ast.parse(source.read_text(encoding="utf-8"), filename=str(source))
        relative = source.relative_to(ROOT).as_posix()
        lines.extend([f"## [{relative}](../{relative})", ""])
        for node in ast.walk(tree):
            if isinstance(node, (ast.ClassDef, ast.FunctionDef, ast.AsyncFunctionDef)):
                description = (ast.get_docstring(node) or "").split("\n")[0]
                lines.append(
                    f"- Lines {node.lineno}–{node.end_lineno}, `{node.name}`"
                    + (f" — {description}" if description else "")
                )
        statements = [
            str(node.lineno) for node in tree.body
            if not isinstance(node, (ast.ClassDef, ast.FunctionDef, ast.AsyncFunctionDef))
            and hasattr(node, "lineno")
        ]
        if statements:
            lines.append("- Module-level statements start on lines " + ", ".join(statements) + ".")
        if not tree.body:
            lines.append("- Empty package marker.")
        lines.append("")
    return "\n".join(lines)


def describe_statement(node):
    """Describe the operation at a statement's first source line."""
    if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
        return f"Defines the callable `{node.name}`."
    if isinstance(node, ast.ClassDef):
        return f"Defines the class `{node.name}`."
    if isinstance(node, (ast.Import, ast.ImportFrom)):
        return f"Imports `{ast.unparse(node)}`."
    if isinstance(node, ast.Return):
        value = ast.unparse(node.value) if node.value else "None"
        return f"Returns `{value[:110]}`."
    if isinstance(node, (ast.Assign, ast.AnnAssign, ast.AugAssign)):
        targets = node.targets if isinstance(node, ast.Assign) else [node.target]
        return "Sets " + ", ".join(f"`{ast.unparse(target)[:65]}`" for target in targets) + "."
    if isinstance(node, ast.If):
        return f"Branches on `{ast.unparse(node.test)[:110]}`."
    if isinstance(node, (ast.For, ast.AsyncFor)):
        return f"Iterates over `{ast.unparse(node.iter)[:95]}`."
    if isinstance(node, ast.While):
        return f"Repeats while `{ast.unparse(node.test)[:95]}`."
    if isinstance(node, (ast.With, ast.AsyncWith)):
        return "Opens a managed context for the enclosed statements."
    if isinstance(node, ast.Try):
        return "Starts an exception-handling block."
    if isinstance(node, ast.Raise):
        return f"Raises `{ast.unparse(node.exc)[:100] if node.exc else 'the current error'}`."
    if isinstance(node, ast.Expr):
        if isinstance(node.value, ast.Constant) and isinstance(node.value.value, str):
            return "Documents the surrounding code."
        return f"Evaluates `{ast.unparse(node.value)[:110]}`."
    return f"Runs a {type(node).__name__} statement."


def build_line_guide():
    lines = [
        "# Source line guide",
        "",
        "This generated guide describes each logical Python statement in `src`.",
        "Line numbers link to the source. Multiline statements span the following lines",
        "until the next statement. Comments and blank lines remain in the source.",
        "For design findings and limitations, read [Review notes](REVIEW_NOTES.md).",
        "",
    ]
    for source in sorted((ROOT / "src").rglob("*.py")):
        tree = ast.parse(source.read_text(encoding="utf-8"))
        relative = source.relative_to(ROOT).as_posix()
        lines.extend([f"## [{relative}](../{relative})", ""])
        statements = sorted(
            (node for node in ast.walk(tree) if isinstance(node, ast.stmt)),
            key=lambda node: (node.lineno, node.col_offset),
        )
        for node in statements:
            lines.append(
                f"- [{node.lineno}](../{relative}#L{node.lineno}) · {describe_statement(node)}"
            )
        if not statements:
            lines.append("- Empty package marker.")
        lines.append("")
    return "\n".join(lines)


if __name__ == "__main__":
    (ROOT / "docs").mkdir(exist_ok=True)
    (ROOT / "docs" / "SOURCE_MAP.md").write_text(build_inventory(), encoding="utf-8")
    (ROOT / "docs" / "SOURCE_LINES.md").write_text(build_line_guide(), encoding="utf-8")
