
from smart_lexer import SmartLangLexer
from smart_parser import parse
from smart_interpreter import run


def print_header(title):
    print("\n" + "=" * 50)
    print(title)
    print("=" * 50)


# -------------------------
# LEXER TESTS
# -------------------------
def test_lexer():
    print_header("LEXER TESTS")

    tests = [
        "let x = 10;",
        "let y = x + 5;",
        "if (x > 3) { print x; }"
    ]

    for code in tests:
        print(f"\nInput: {code}")
        lexer = SmartLangLexer(code)
        tokens = lexer.tokenize()
        print("Tokens:", tokens)

    # Error test
    print("\nInvalid Input Test:")
    try:
        lexer = SmartLangLexer("let x = 10 @;")
        lexer.tokenize()
    except Exception as e:
        print("Caught Error:", e)


# -------------------------
# PARSER TESTS
# -------------------------
def test_parser():
    print_header("PARSER TESTS")

    tests = [
        "let x = 10;",
        "let y = x + 5;"
    ]

    for code in tests:
        print(f"\nInput: {code}")
        tree = parse(code)
        print("AST:", tree)

    # Error test
    print("\nInvalid Syntax Test:")
    try:
        parse("let x 10;")
    except Exception as e:
        print("Caught Error:", e)


# -------------------------
# INTERPRETER TESTS
# -------------------------
def test_interpreter():
    print_header("INTERPRETER TESTS")

    programs = [
        # Basic test
        """
        let x = 10;
        print x;
        """,

        # Arithmetic
        """
        let x = 10;
        let y = x + 5;
        print y;
        """,

        # If statement
        """
        let x = 5;
        if (x > 3) {
            print x;
        }
        """,

        # While loop
        """
        let i = 0;
        while (i < 3) {
            let i = i + 1;
            print i;
        }
        """
    ]

    for program in programs:
        print("\nRunning Program:")
        print(program)
        run(program)

    # Error test
    print("\nError Test:")
    try:
        run("print y;")
    except Exception as e:
        print("Caught Error:", e)


# -------------------------
# MAIN RUNNER
# -------------------------
if __name__ == "__main__":
    test_lexer()
    test_parser()
    test_interpreter()