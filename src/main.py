
import argparse
import sys

from lexer import Lexer
from diagnostics import CompilerError


VERSION = "1.1.0"


def read_source_file(filename):
    try:
        with open(filename, "r", encoding="utf-8") as file:
            return file.read()

    except FileNotFoundError:
        raise CompilerError(
            f"Source file '{filename}' not found",
            0,
            0,
            "E100"
        )

    except UnicodeDecodeError:
        raise CompilerError(
            "Source file is not valid UTF-8",
            0,
            0,
            "E101"
        )

    except OSError as error:
        raise CompilerError(
            f"Cannot read source file: {error}",
            0,
            0,
            "E102"
        )


def display_tokens(tokens):
    print("\n========== TOKEN LIST ==========")

    for token in tokens:
        print(
            f"Type: {token.kind.name:<15} "
            f"Value: {token.lexeme:<10} "
            f"Line: {token.line:<5} "
            f"Column: {token.column}"
        )

    print("========== END OF TOKENS ==========")


def main():

    parser = argparse.ArgumentParser(
        description="C Minor Compiler - Lexer and CLI Manager",
        epilog="Example: python main.py test.c --dump-tokens"
    )

    parser.add_argument(
        "source",
        nargs="?",
        help="C Minor source file"
    )

    parser.add_argument(
        "--dump-tokens",
        action="store_true",
        help="Display all lexer tokens"
    )

    parser.add_argument(
        "--check",
        action="store_true",
        help="Check source file for lexical errors"
    )

    parser.add_argument(
        "--version",
        action="version",
        version=f"C Minor Compiler Version {VERSION}"
    )

    args = parser.parse_args()

    if not args.source:
        parser.print_help()
        return 0

    if not args.dump_tokens and not args.check:
        args.check = True

    try:
        source_code = read_source_file(args.source)

        lexer = Lexer(source_code)
        tokens = lexer.tokenize()

        if args.dump_tokens:
            display_tokens(tokens)

        if args.check:
            print("\nLexical analysis successful.")
            print("No lexical errors found.")

        return 0

    except CompilerError as error:
        print(error, file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
