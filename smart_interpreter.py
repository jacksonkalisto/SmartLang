# smart_interpreter.py
# ── SmartLang Interpreter ──────────────────────────────────────────────────────
#
# Imports AST node types from smart_parser (single definition, shared by both).
# Executes Program nodes produced by smart_parser.parse().

from smart_parser import (
    parse,
    Program, LetStatement, PrintStatement, IfStatement, WhileStatement,
    BinaryOp, Number, Identifier,
)


# ── Environment (scope management) ───────────────────────────────────────────

class Environment:
    """Holds variables for a single scope; chains to a parent scope."""

    def __init__(self, parent=None):
        self.vars   = {}
        self.parent = parent

    def get(self, name):
        if name in self.vars:
            return self.vars[name]
        if self.parent:
            return self.parent.get(name)
        raise NameError(f"Variable '{name}' is not defined")

    def set(self, name, value):
        """Always sets in the current (innermost) scope."""
        self.vars[name] = value

    def assign(self, name, value):
        """
        Walk up the chain to update an existing variable.
        Falls back to creating it in the current scope if not found.
        """
        if name in self.vars:
            self.vars[name] = value
        elif self.parent:
            self.parent.assign(name, value)
        else:
            self.vars[name] = value


# ── Interpreter ───────────────────────────────────────────────────────────────

class Interpreter:
    def __init__(self):
        self.global_env = Environment()

    # ── dispatch ──────────────────────────────────────────────────────────────

    def visit(self, node, env=None):
        if env is None:
            env = self.global_env

        # ── expressions ───────────────────────────────────────────────────────
        if isinstance(node, Number):
            return node.value

        if isinstance(node, Identifier):
            return env.get(node.name)

        if isinstance(node, BinaryOp):
            left  = self.visit(node.left,  env)
            right = self.visit(node.right, env)
            return self._eval_op(left, node.op, right)

        # ── statements ────────────────────────────────────────────────────────
        if isinstance(node, LetStatement):
            value = self.visit(node.value, env)
            env.set(node.name, value)
            return None

        if isinstance(node, PrintStatement):
            print(self.visit(node.value, env))
            return None

        if isinstance(node, IfStatement):
            condition = self.visit(node.condition, env)
            block     = node.then_block if condition else (node.else_block or [])
            inner_env = Environment(parent=env)
            for stmt in block:
                self.visit(stmt, inner_env)
            return None

        if isinstance(node, WhileStatement):
            while self.visit(node.condition, env):
                inner_env = Environment(parent=env)
                for stmt in node.body:
                    self.visit(stmt, inner_env)
                # propagate any 'let' mutations back (simple re-binding strategy)
                for name, val in inner_env.vars.items():
                    env.assign(name, val)
            return None

        if isinstance(node, Program):
            for stmt in node.body:
                self.visit(stmt, env)
            return None

        raise RuntimeError(f"Unknown node type: {type(node).__name__}")

    # ── operator evaluation ───────────────────────────────────────────────────

    def _eval_op(self, left, op, right):
        ops = {
            '+':  lambda a, b: a + b,
            '-':  lambda a, b: a - b,
            '*':  lambda a, b: a * b,
            '/':  lambda a, b: a / b,
            '>':  lambda a, b: a > b,
            '<':  lambda a, b: a < b,
            '>=': lambda a, b: a >= b,
            '<=': lambda a, b: a <= b,
            '==': lambda a, b: a == b,
            '!=': lambda a, b: a != b,
        }
        if op not in ops:
            raise RuntimeError(f"Unknown operator: '{op}'")
        if op == '/' and right == 0:
            raise ZeroDivisionError("Division by zero")
        return ops[op](left, right)


# ── convenience wrapper ───────────────────────────────────────────────────────

def run(source):
    """Parse and execute a SmartLang source string."""
    ast = parse(source)
    Interpreter().visit(ast)


# ── demo ──────────────────────────────────────────────────────────────────────
if __name__ == "__main__":
    code = """
    let x = 10;
    let y = x + 5;
    print y;

    if (x > 3) {
        print x;
    } else {
        let z = 0;
        print z;
    }

    let x = 0;
    while (x < 5) {
        let x = x + 1;
        print x;
    }
    """

    try:
        run(code)
    except (SyntaxError, NameError, RuntimeError, ZeroDivisionError) as e:
        print("Error:", e)
