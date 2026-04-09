
from smart_parser import parse


# -----------------------------
# HELPER FUNCTION
# -----------------------------
def section(title):
    print("\n" + "=" * 50)
    print(title)
    print("=" * 50)


# -----------------------------
# PARSER TESTS
# -----------------------------
def test_parser():
    section("PARSER TESTS")

    test_cases = [
        ("Simple assignment", "let x = 10;"),
        ("Arithmetic expression", "let y = x + 5;"),
        ("Print statement", "print 20;"),
        ("If statement", "if (x > 3) { print x; }"),
        ("If-Else statement", "if (x > 3) { print x; } else { print 0; }"),
        ("While loop", "while (i < 5) { let i = i + 1; }"),
    ]

    for name, code in test_cases:
        print(f"\nTest: {name}")
        print(f"Input: {code}")
        try:
            tree = parse(code)
            print("AST:", tree)
        except Exception as e:
            print("Error:", e)


# -----------------------------
# INVALID SYNTAX TESTS
# -----------------------------
def test_invalid_parser():
    section("INVALID SYNTAX TESTS")

    invalid_cases = [
        ("Missing equals", "let x 10;"),
        ("Missing semicolon", "let x = 10"),
        ("Unclosed parentheses", "if (x > 3 { print x; }"),
        ("Unclosed block", "while (i < 5) { let i = i + 1;"),
    ]

    for name, code in invalid_cases:
        print(f"\nTest: {name}")
        print(f"Input: {code}")
        try:
            tree = parse(code)
            print("AST:", tree)
        except Exception as e:
            print("Caught Error:", e)


# -----------------------------
# MAIN
# -----------------------------
if __name__ == "__main__":
    test_parser()
    test_invalid_parser()