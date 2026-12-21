from dataclasses import dataclass
from typing import Literal

import tree_sitter_python
from tree_sitter import Language, Parser


@dataclass(frozen=True)
class RepositoryFile:
    path: str
    content: str


@dataclass(frozen=True)
class CodeSymbol:
    name: str
    kind: Literal["class", "function"]
    path: str
    start_line: int
    end_line: int
    source: str


@dataclass(frozen=True)
class ParsedRepository:
    symbols: list[CodeSymbol]
    imports: dict[str, list[str]]
    syntax_errors: list[dict[str, int | str]]


def parse_python_repository(files: list[RepositoryFile]) -> ParsedRepository:
    language = Language(tree_sitter_python.language())
    parser = Parser(language)
    symbols: list[CodeSymbol] = []
    imports: dict[str, list[str]] = {}
    syntax_errors: list[dict[str, int | str]] = []

    for file in files:
        if not file.path.endswith(".py"):
            continue
        source = file.content.encode("utf-8")
        root = parser.parse(source).root_node
        imports[file.path] = []
        pending = [root]
        while pending:
            node = pending.pop()
            if node.type in {"function_definition", "class_definition"}:
                name_node = node.child_by_field_name("name")
                if name_node is not None:
                    symbols.append(
                        CodeSymbol(
                            name=source[name_node.start_byte:name_node.end_byte].decode(
                                "utf-8"
                            ),
                            kind=(
                                "class"
                                if node.type == "class_definition"
                                else "function"
                            ),
                            path=file.path,
                            start_line=node.start_point.row + 1,
                            end_line=node.end_point.row + 1,
                            source=source[node.start_byte:node.end_byte].decode(
                                "utf-8"
                            ),
                        )
                    )
            elif node.type in {"import_statement", "import_from_statement"}:
                imports[file.path].append(
                    source[node.start_byte:node.end_byte].decode("utf-8")
                )
            elif node.type == "ERROR" or node.is_missing:
                syntax_errors.append(
                    {
                        "path": file.path,
                        "line": node.start_point.row + 1,
                        "column": node.start_point.column + 1,
                        "message": "Python syntax could not be parsed.",
                    }
                )
            pending.extend(reversed(node.children))

    return ParsedRepository(
        symbols=symbols,
        imports=imports,
        syntax_errors=syntax_errors,
    )
