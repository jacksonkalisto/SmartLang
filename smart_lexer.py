# smart_lexer.py
# ── SmartLang Lexer ────────────────────────────────────────────────────────────

class SmartLangLexer:
    keywords   = {'let', 'print', 'if', 'else', 'while'}
    operators  = {'+', '-', '*', '/', '=', '>', '<'}
    delimiters = {';', '(', ')', '{', '}'}

    def __init__(self, source):
        self.source = source
        self.pos    = 0
        self.length = len(source)

    def skip_whitespace(self):
        while self.pos < self.length and self.source[self.pos].isspace():
            self.pos += 1

    def next_token(self):
        self.skip_whitespace()
        if self.pos >= self.length:
            return None

        char = self.source[self.pos]

        # Numbers
        if char.isdigit():
            start = self.pos
            while self.pos < self.length and self.source[self.pos].isdigit():
                self.pos += 1
            return ('NUMBER', int(self.source[start:self.pos]))

        # Identifiers / Keywords
        if char.isalpha() or char == '_':
            start = self.pos
            while self.pos < self.length and (self.source[self.pos].isalnum() or self.source[self.pos] == '_'):
                self.pos += 1
            word = self.source[start:self.pos]
            return ('KEYWORD', word) if word in self.keywords else ('IDENTIFIER', word)

        # Multi-character operators: ==, !=, <=, >=
        if char in ('!', '=', '<', '>') and self.pos + 1 < self.length and self.source[self.pos + 1] == '=':
            op = self.source[self.pos:self.pos + 2]
            self.pos += 2
            return ('OPERATOR', op)

        # Single-character operators
        if char in self.operators:
            self.pos += 1
            return ('OPERATOR', char)

        # Delimiters
        if char in self.delimiters:
            self.pos += 1
            return ('DELIMITER', char)

        raise SyntaxError(f"Invalid character '{char}' at position {self.pos}")

    def tokenize(self):
        tokens = []
        while True:
            tok = self.next_token()
            if tok is None:
                break
            tokens.append(tok)
        return tokens


def lex(source):
    """Tokenize a SmartLang source string."""
    return SmartLangLexer(source).tokenize()


# ── demo ──────────────────────────────────────────────────────────────────────
if __name__ == "__main__":
    code = "let x = 10; if (x > 3) { print x; }"
    for tok in lex(code):
        print(tok)
