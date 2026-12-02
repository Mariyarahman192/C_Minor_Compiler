
import argparse
import sys
from dataclasses import fields, is_dataclass

from lexer import Lexer
from parser import Parser
from semantic_analyzer import SemanticAnalyzer
from diagnostics import CompilerError

VERSION = "1.4.0"

def read_source_file(filename):
    try:
        with open(filename, "r", encoding="utf-8") as file:
            return file.read()

    except FileNotFoundError:
        raise CompilerError(
            f"Source file '{filename}' not found",
            0, 0, "E100"
        )

    except UnicodeDecodeError:
        raise CompilerError(
            "Source file is not valid UTF-8",
            0, 0, "E101"
        )

    except OSError as error:
        raise CompilerError(
            f"Cannot read source file: {error}",
            0, 0, "E102"
        )

def display_tokens(tokens):
    print("\n========== TOKEN LIST ==========")

    for token in tokens:
        print(
            f"Type: {token.kind.name:<15} "
            f"Value: {token.lexeme:<10} "
            f"Line: {token.line:<5} "
            f"Column: {token.column:<5} "
            f"Source: {token.source_path}"
        )

    print("========== END OF TOKENS ==========")

def format_value(value):
    if value is None:
        return "None"

    if isinstance(value, list):
        return f"[{len(value)} items]"

    return str(value)

def display_ast(node, prefix="", is_last=True):
    if node is None:
        return

    if isinstance(node, list):
        for index, item in enumerate(node):
            display_ast(
                item,
                prefix,
                index == len(node) - 1
            )
        return

    if not is_dataclass(node):
        print(prefix + str(node))
        return

    node_name = type(node).__name__
    details = []

    for field in fields(node):
        if field.name == "span":
            continue

        value = getattr(node, field.name)

        if not is_dataclass(value) and not isinstance(value, list):
            details.append(f"{field.name}={format_value(value)}")

    detail_text = ", ".join(details)
    label = node_name

    if detail_text:
        label += f" ({detail_text})"

    connector = "└── " if is_last else "├── "
    print(prefix + connector + label)

    children = []

    for field in fields(node):
        if field.name == "span":
            continue

        value = getattr(node, field.name)

        if is_dataclass(value) or isinstance(value, list):
            if value is not None:
                children.append(value)

    child_prefix = prefix + ("    " if is_last else "│   ")

    for index, child in enumerate(children):
        display_ast(
            child,
            child_prefix,
            index == len(children) - 1
        )

def main():
    cli_parser = argparse.ArgumentParser(
        description="C Minor Compiler",
        epilog="Example: python main.py test.c --dump-ast"
    )

    cli_parser.add_argument(
        "source",
        nargs="?",
        help="C Minor source file"
    )

    cli_parser.add_argument("--dump-tokens", action="store_true")
    cli_parser.add_argument("--dump-ast", action="store_true")
    cli_parser.add_argument("--dump-symbols", action="store_true")
    cli_parser.add_argument("--check", action="store_true")

    cli_parser.add_argument(
        "--version",
        action="version",
        version=f"C Minor Compiler Version {VERSION}"
    )

    args = cli_parser.parse_args()

    if not args.source:
        cli_parser.print_help()
        return 0

    if not (
        args.dump_tokens
        or args.dump_ast
        or args.dump_symbols
        or args.check
    ):
        args.check = True

    try:
        # Step 1: Read source code
        source_code = read_source_file(args.source)

        # Step 2: Lexical analysis
        lexer = Lexer(source_code, args.source)
        tokens = lexer.tokenize()

        if args.dump_tokens:
            display_tokens(tokens)

        # Step 3: Syntax analysis
        syntax_tree = Parser(tokens).parse_program()

        # Step 4: Semantic analysis
        analyzer = SemanticAnalyzer()
        symbol_table = analyzer.analyze(syntax_tree)

        # Step 5: Display AST
        if args.dump_ast:
            print("\n========== ABSTRACT SYNTAX TREE ==========")
            display_ast(syntax_tree)
            print("========== END OF AST ==========")

        # Step 6: Display symbol table
        if args.dump_symbols:
            print(symbol_table.dump())

        # Step 7: Check result
        if args.check:
            print("\nLexical analysis successful.")
            print("Syntax analysis successful.")
            print("Semantic analysis successful.")
            print("No compilation errors found.")

        return 0

    except CompilerError as error:
        print(error, file=sys.stderr)
        return 1

if __name__ == "__main__":
    sys.exit(main())