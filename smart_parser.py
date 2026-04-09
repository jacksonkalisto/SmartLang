# smart_parser.py
# ── SmartLang Parser ───────────────────────────────────────────────────────────
#
# Imports the lexer.  Defines the canonical AST node set that the interpreter
# also imports — so there is ONE definition of every node, shared by both files.

from smart_lexer import lex


# ── AST nodes (single source of truth — imported by the interpreter too) ──────

class Node:
    """Base class – auto repr from __dict__."""
    def __repr__(self):
        fields = ', '.join(f'{k}={v!r}' for k, v in self.__dict__.items())
        return f'{self.__class__.__name__}({fields})'


class Program(Node):
    def __init__(self, body):
        self.body = body                  # list[statement]

class LetStatement(Node):
    def __init__(self, name, value):
        self.name  = name                 # str
        self.value = value                # expression node

class PrintStatement(Node):
    def __init__(self, value):
        self.value = value                # expression node

class IfStatement(Node):
    def __init__(self, condition, then_block, else_block=None):
        self.condition  = condition       # expression node
        self.then_block = then_block      # list[statement]
        self.else_block = else_block      # list[statement] | None

class WhileStatement(Node):
    def __init__(self, condition, body):
        self.condition = condition        # expression node
        self.body      = body             # list[statement]

class BinaryOp(Node):
    def __init__(self, op, left, right):
        self.op    = op                   # str
        self.left  = left
        self.right = right

class Number(Node):
    def __init__(self, value):
        self.value = value                # int

class Identifier(Node):
    def __init__(self, name):
        self.name = name                  # str


# ── Parser ────────────────────────────────────────────────────────────────────

class SmartLangParser:
    """
    Recursive-descent parser for SmartLang.

    Grammar (informal):
        program    ::= statement*
        statement  ::= let_stmt | print_stmt | if_stmt | while_stmt
        let_stmt   ::= 'let' IDENTIFIER '=' expr ';'
        print_stmt ::= 'print' expr ';'
        if_stmt    ::= 'if' '(' expr ')' block ( 'else' block )?
        while_stmt ::= 'while' '(' expr ')' block
        block      ::= '{' statement* '}'
        expr       ::= term ( ('+' | '-' | '>' | '<' | '==' | '!=' | '<=' | '>=') term )*
        term       ::= factor ( ('*' | '/') factor )*
        factor     ::= NUMBER | IDENTIFIER | '(' expr ')'
    """

    def __init__(self, tokens):
        self.tokens = tokens
        self.pos    = 0

    # ── token helpers ──────────────────────────────────────────────────────────

    def peek(self):
        return self.tokens[self.pos] if self.pos < len(self.tokens) else None

    def advance(self):
        tok = self.tokens[self.pos]
        self.pos += 1
        return tok

    def expect(self, kind, value=None):
        tok = self.peek()
        if tok is None:
            raise SyntaxError(f"Unexpected end of input; expected ({kind!r}, {value!r})")
        if tok[0] != kind or (value is not None and tok[1] != value):
            raise SyntaxError(f"Expected ({kind!r}, {value!r}) but got {tok!r}")
        return self.advance()

    def match(self, kind, value=None):
        tok = self.peek()
        if tok and tok[0] == kind and (value is None or tok[1] == value):
            self.advance()
            return True
        return False

    # ── top-level ──────────────────────────────────────────────────────────────

    def parse(self):
        body = []
        while self.peek() is not None:
            body.append(self.parse_statement())
        return Program(body)

    # ── statements ────────────────────────────────────────────────────────────

    def parse_statement(self):
        tok = self.peek()
        if tok is None:
            raise SyntaxError("Unexpected end of input")
        if tok == ('KEYWORD', 'let'):   return self.parse_let()
        if tok == ('KEYWORD', 'print'): return self.parse_print()
        if tok == ('KEYWORD', 'if'):    return self.parse_if()
        if tok == ('KEYWORD', 'while'): return self.parse_while()
        raise SyntaxError(f"Unexpected token {tok!r}")

    def parse_let(self):
        self.expect('KEYWORD', 'let')
        name = self.expect('IDENTIFIER')[1]
        self.expect('OPERATOR', '=')
        value = self.parse_expr()
        self.expect('DELIMITER', ';')
        return LetStatement(name, value)

    def parse_print(self):
        self.expect('KEYWORD', 'print')
        value = self.parse_expr()
        self.expect('DELIMITER', ';')
        return PrintStatement(value)

    def parse_if(self):
        self.expect('KEYWORD', 'if')
        self.expect('DELIMITER', '(')
        condition = self.parse_expr()
        self.expect('DELIMITER', ')')
        then_block = self.parse_block()
        else_block = None
        if self.peek() == ('KEYWORD', 'else'):
            self.advance()
            else_block = self.parse_block()
        return IfStatement(condition, then_block, else_block)

    def parse_while(self):
        self.expect('KEYWORD', 'while')
        self.expect('DELIMITER', '(')
        condition = self.parse_expr()
        self.expect('DELIMITER', ')')
        body = self.parse_block()
        return WhileStatement(condition, body)

    def parse_block(self):
        self.expect('DELIMITER', '{')
        stmts = []
        while self.peek() and self.peek() != ('DELIMITER', '}'):
            stmts.append(self.parse_statement())
        self.expect('DELIMITER', '}')
        return stmts

    # ── expressions ───────────────────────────────────────────────────────────

    def parse_expr(self):
        """Additive / comparison level."""
        left = self.parse_term()
        _cmp = {'+', '-', '>', '<', '==', '!=', '<=', '>='}
        while True:
            tok = self.peek()
            if tok and tok[0] == 'OPERATOR' and tok[1] in _cmp:
                op    = self.advance()[1]
                right = self.parse_term()
                left  = BinaryOp(op, left, right)
            else:
                break
        return left

    def parse_term(self):
        """Multiplicative level."""
        left = self.parse_factor()
        while True:
            tok = self.peek()
            if tok and tok[0] == 'OPERATOR' and tok[1] in ('*', '/'):
                op    = self.advance()[1]
                right = self.parse_factor()
                left  = BinaryOp(op, left, right)
            else:
                break
        return left

    def parse_factor(self):
        """Atoms: number, identifier, parenthesised expression."""
        tok = self.peek()
        if tok is None:
            raise SyntaxError("Unexpected end of input in expression")
        if tok[0] == 'NUMBER':
            return Number(self.advance()[1])
        if tok[0] == 'IDENTIFIER':
            return Identifier(self.advance()[1])
        if tok == ('DELIMITER', '('):
            self.advance()
            node = self.parse_expr()
            self.expect('DELIMITER', ')')
            return node
        raise SyntaxError(f"Unexpected token in expression: {tok!r}")


# ── convenience wrapper ───────────────────────────────────────────────────────

def parse(source):
    """Lex and parse a SmartLang source string, returning a Program node."""
    return SmartLangParser(lex(source)).parse()


# ── pretty printer ────────────────────────────────────────────────────────────

def pretty(node, indent=0):
    pad = "  " * indent
    if isinstance(node, Program):
        print(f"{pad}Program")
        for stmt in node.body:
            pretty(stmt, indent + 1)
    elif isinstance(node, LetStatement):
        print(f"{pad}Let '{node.name}'")
        pretty(node.value, indent + 1)
    elif isinstance(node, PrintStatement):
        print(f"{pad}Print")
        pretty(node.value, indent + 1)
    elif isinstance(node, IfStatement):
        print(f"{pad}If")
        print(f"{pad}  condition:")
        pretty(node.condition, indent + 2)
        print(f"{pad}  then:")
        for s in node.then_block: pretty(s, indent + 2)
        if node.else_block:
            print(f"{pad}  else:")
            for s in node.else_block: pretty(s, indent + 2)
    elif isinstance(node, WhileStatement):
        print(f"{pad}While")
        print(f"{pad}  condition:")
        pretty(node.condition, indent + 2)
        print(f"{pad}  body:")
        for s in node.body: pretty(s, indent + 2)
    elif isinstance(node, BinaryOp):
        print(f"{pad}BinaryOp '{node.op}'")
        pretty(node.left,  indent + 1)
        pretty(node.right, indent + 1)
    elif isinstance(node, Number):
        print(f"{pad}Number({node.value})")
    elif isinstance(node, Identifier):
        print(f"{pad}Identifier('{node.name}')")
    else:
        print(f"{pad}{node!r}")


# ── demo ──────────────────────────────────────────────────────────────────────
if __name__ == "__main__":
    code = """
    let x = 10;
    let y = x + 5;
    print y;

    if (x > 3) {
        print x;
    } else {
        let x = 0;
        print x;
    }

    while (x < 12) {
        let x = x + 1;
        print x;
    }
    """
    try:
        ast = parse(code)
        pretty(ast)
    except SyntaxError as e:
        print("Parse error:", e)
