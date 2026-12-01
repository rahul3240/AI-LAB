import itertools
import re


# ---------- TOKENIZER AND PARSER ----------
TOKEN_RE = re.compile(
    r"\s*(<->|<=>|->|=>|↔|→|[()~!¬&∧^|∨-]|[A-Za-z_][A-Za-z0-9_]*)"
)


def tokenize(text):
    tokens = []
    pos = 0

    while pos < len(text):
        if text[pos].isspace():
            pos += 1
            continue

        match = TOKEN_RE.match(text, pos)
        if not match:
            raise ValueError("Invalid character: " + text[pos])

        token = match.group(1)
        pos = match.end()
        lower = token.lower()

        if token in ("<->", "<=>", "↔") or lower == "iff":
            tokens.append("IFF")
        elif token in ("->", "=>", "→") or lower == "implies":
            tokens.append("IMPLIES")
        elif token in ("~", "!", "¬", "-") or lower == "not":
            tokens.append("NOT")
        elif token in ("&", "∧", "^") or lower == "and":
            tokens.append("AND")
        elif token in ("|", "∨") or lower in ("or", "v"):
            tokens.append("OR")
        elif token in ("(", ")"):
            tokens.append(token)
        else:
            tokens.append(token)

    return tokens


class Parser:
    def __init__(self, text):
        self.tokens = tokenize(text)
        self.pos = 0

    def peek(self):
        return self.tokens[self.pos] if self.pos < len(self.tokens) else None

    def pop(self):
        token = self.peek()
        if token is None:
            raise ValueError("Unexpected end of expression")
        self.pos += 1
        return token

    def parse(self):
        if not self.tokens:
            raise ValueError("Expression cannot be empty")
        result = self.parse_iff()
        if self.peek() is not None:
            raise ValueError("Unexpected token: " + self.peek())
        return result

    def parse_iff(self):
        left = self.parse_implies()
        while self.peek() == "IFF":
            self.pop()
            left = ("iff", left, self.parse_implies())
        return left

    def parse_implies(self):
        left = self.parse_or()
        if self.peek() == "IMPLIES":
            self.pop()
            return ("implies", left, self.parse_implies())
        return left

    def parse_or(self):
        left = self.parse_and()
        while self.peek() == "OR":
            self.pop()
            left = ("or", left, self.parse_and())
        return left

    def parse_and(self):
        left = self.parse_not()
        while self.peek() == "AND":
            self.pop()
            left = ("and", left, self.parse_not())
        return left

    def parse_not(self):
        if self.peek() == "NOT":
            self.pop()
            return ("not", self.parse_not())
        return self.parse_atom()

    def parse_atom(self):
        token = self.peek()
        if token is None:
            raise ValueError("Unexpected end of expression")

        if token == "(":
            self.pop()
            result = self.parse_iff()
            if self.pop() != ")":
                raise ValueError("Expected ')'")
            return result

        if token in ("NOT", "AND", "OR", "IMPLIES", "IFF", ")"):
            raise ValueError("Unexpected token: " + token)

        self.pop()
        return ("symbol", token)


def split_kb(text):
    """Split {P -> Q, P} into statements, ignoring commas inside parentheses."""
    text = text.strip()
    if text.startswith("{") and text.endswith("}"):
        text = text[1:-1]

    parts = []
    start = 0
    depth = 0

    for i, char in enumerate(text):
        if char == "(":
            depth += 1
        elif char == ")":
            depth -= 1
            if depth < 0:
                raise ValueError("Mismatched parentheses in knowledge base")
        elif char == "," and depth == 0:
            part = text[start:i].strip()
            if part:
                parts.append(part)
            start = i + 1

    if depth != 0:
        raise ValueError("Mismatched parentheses in knowledge base")

    last = text[start:].strip()
    if last:
        parts.append(last)

    if not parts:
        raise ValueError("Knowledge base cannot be empty")
    return parts


# ---------- TRUTH-TABLE ENTAILMENT ----------
def extract_symbols(expr):
    kind = expr[0]
    if kind == "symbol":
        return {expr[1]}
    if kind == "not":
        return extract_symbols(expr[1])
    if kind in ("and", "or", "implies", "iff"):
        return extract_symbols(expr[1]) | extract_symbols(expr[2])
    return set()


def evaluate(expr, assignment):
    kind = expr[0]

    if kind == "symbol":
        return assignment[expr[1]]
    if kind == "not":
        return not evaluate(expr[1], assignment)
    if kind == "and":
        return evaluate(expr[1], assignment) and evaluate(expr[2], assignment)
    if kind == "or":
        return evaluate(expr[1], assignment) or evaluate(expr[2], assignment)
    if kind == "implies":
        return (not evaluate(expr[1], assignment)) or evaluate(expr[2], assignment)
    if kind == "iff":
        return evaluate(expr[1], assignment) == evaluate(expr[2], assignment)

    raise ValueError("Unknown expression")


def check_entailment(kb_text, query_text):
    kb_exprs = [Parser(item).parse() for item in split_kb(kb_text)]
    query_expr = Parser(query_text).parse()

    symbols = set()
    for expr in kb_exprs:
        symbols |= extract_symbols(expr)
    symbols |= extract_symbols(query_expr)
    symbols = sorted(symbols)

    print("\nInput:")
    print("KB:", kb_text)
    print("Query:", query_text)
    print("\nResult:")

    for values in itertools.product([True, False], repeat=len(symbols)):
        assignment = dict(zip(symbols, values))
        kb_is_true = all(evaluate(expr, assignment) for expr in kb_exprs)

        if kb_is_true and not evaluate(query_expr, assignment):
            counterexample = ", ".join(
                f"{name} = {'TRUE' if value else 'FALSE'}"
                for name, value in assignment.items()
            )
            print("NOT ENTAILED")
            print("Counterexample:", counterexample)
            return False

    print("ENTAILED")
    return True


# ---------- MAIN: USER INPUT ----------
if __name__ == "__main__":
    print("PROPOSITIONAL LOGIC - CHECKING ENTAILMENT")
    try:
        kb = input("Enter Knowledge Base (example: {P -> Q, P}): ").strip()
        query = input("Enter Query: ").strip()
        check_entailment(kb, query)
    except ValueError as error:
        print("Input Error:", error)
