
from smart_interpreter import run


# -----------------------------
# HELPER FUNCTION
# -----------------------------
def section(title):
    print("\n" + "=" * 50)
    print(title)
    print("=" * 50)


# -----------------------------
# INTERPRETER TESTS
# -----------------------------
def test_interpreter():
    section("INTERPRETER TESTS")

    programs = [
        ("Simple print",
        """
        let x = 10;
        print x;
        """),

        ("Arithmetic",
        """
        let x = 10;
        let y = x + 5;
        print y;
        """),

        ("If statement",
        """
        let x = 5;
        if (x > 3) {
            print x;
        }
        """),

        ("If-Else statement",
        """
        let x = 2;
        if (x > 3) {
            print x;
        } else {
            print 0;
        }
        """),

        ("While loop",
        """
        let i = 0;
        while (i < 3) {
            let i = i + 1;
            print i;
        }
        """)
    ]

    for name, program in programs:
        print(f"\nTest: {name}")
        print("Code:")
        print(program.strip())
        print("Output:")
        try:
            run(program)
        except Exception as e:
            print("Error:", e)


# -----------------------------
# RUNTIME ERROR TESTS
# -----------------------------
def test_runtime_errors():
    section("RUNTIME ERROR TESTS")

    error_cases = [
        ("Undefined variable", "print y;"),
        ("Division by zero", "let x = 10 / 0; print x;"),
    ]

    for name, code in error_cases:
        print(f"\nTest: {name}")
        print(f"Code: {code}")
        try:
            run(code)
        except Exception as e:
            print("Caught Error:", e)


# -----------------------------
# MAIN
# -----------------------------
if __name__ == "__main__":
    test_interpreter()
    test_runtime_errors()