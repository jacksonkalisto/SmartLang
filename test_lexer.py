
from smart_lexer import SmartLangLexer

# -----------------------------
# HELPER FUNCTION
# -----------------------------
def section(title):
    print("\n" + "=" * 50)
    print(title)
    print("=" * 50)


# -----------------------------
# LEXER TESTS
# -----------------------------
def test_lexer():
    section("LEXER TESTS")

    test_cases = [
        # Valid cases
        ("Simple assignment", "let x = 10;"),
        ("Arithmetic expression", "let y = x + 5;"),
        ("Comparison", "if (x > 3) { print x; }"),
        ("Loop", "while (i < 5) { let i = i + 1; }"),
    ]

    for name, code in test_cases:
        print(f"\nTest: {name}")
        print(f"Input: {code}")
        try:
            lexer = SmartLangLexer(code)
            tokens = lexer.tokenize()
            print("Tokens:", tokens)
        except Exception as e:
            print("Error:", e)

    # -----------------------------
    # INVALID TESTS
    # -----------------------------
    section("INVALID INPUT TESTS")

    invalid_cases = [
        ("Invalid character", "let x = 10 @;"),
        ("Missing semicolon", "let x = 10"),
    ]

    for name, code in invalid_cases:
        print(f"\nTest: {name}")
        print(f"Input: {code}")
        try:
            lexer = SmartLangLexer(code)
            tokens = lexer.tokenize()
            print("Tokens:", tokens)
        except Exception as e:
            print("Caught Error:", e)


# -----------------------------
# MAIN
# -----------------------------
if __name__ == "__main__":
    test_lexer()