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


# ---------- CONVERT AN EXPRESSION INTO CNF CLAUSES ----------
def eliminate_implications(expr):
    kind = expr[0]

    if kind in ("symbol",):
        return expr
    if kind == "not":
        return ("not", eliminate_implications(expr[1]))
    if kind in ("and", "or"):
        return (kind, eliminate_implications(expr[1]), eliminate_implications(expr[2]))
    if kind == "implies":
        a = eliminate_implications(expr[1])
        b = eliminate_implications(expr[2])
        return ("or", ("not", a), b)
    if kind == "iff":
        a = eliminate_implications(expr[1])
        b = eliminate_implications(expr[2])
        return (
            "and",
            ("or", ("not", a), b),
            ("or", ("not", b), a),
        )
    raise ValueError("Unknown expression")


def move_negations_inward(expr, negated=False):
    kind = expr[0]

    if kind == "not":
        return move_negations_inward(expr[1], not negated)

    if kind == "symbol":
        return ("not", expr) if negated else expr

    if kind in ("and", "or"):
        if negated:
            new_kind = "or" if kind == "and" else "and"
        else:
            new_kind = kind
        return (
            new_kind,
            move_negations_inward(expr[1], negated),
            move_negations_inward(expr[2], negated),
        )

    raise ValueError("Implications must be eliminated before NNF conversion")


def is_tautology(clause):
    return any((name, not negated) in clause for name, negated in clause)


def cnf_clauses(expr):
    """Return CNF as a list of frozenset clauses; literal=(symbol, is_negated)."""
    expr = move_negations_inward(eliminate_implications(expr))

    def convert(node):
        kind = node[0]

        if kind == "symbol":
            return [frozenset({(node[1], False)})]

        if kind == "not" and node[1][0] == "symbol":
            return [frozenset({(node[1][1], True)})]

        if kind == "and":
            return convert(node[1]) + convert(node[2])

        if kind == "or":
            left = convert(node[1])
            right = convert(node[2])
            combined = []
            for clause1 in left:
                for clause2 in right:
                    clause = frozenset(clause1 | clause2)
                    if not is_tautology(clause):
                        combined.append(clause)
            return combined

        raise ValueError("Expression is not in negation normal form")

    return convert(expr)


# ---------- RESOLUTION ----------
def complement(literal):
    name, negated = literal
    return name, not negated


def resolve(clause1, clause2):
    resolvents = set()

    for literal in clause1:
        opposite = complement(literal)
        if opposite in clause2:
            new_clause = frozenset(
                (clause1 - {literal}) | (clause2 - {opposite})
            )
            if not is_tautology(new_clause):
                resolvents.add(new_clause)

    return resolvents


def show_clause(clause):
    if not clause:
        return "□"
    literals = []
    for name, negated in sorted(clause):
        literals.append(("¬" if negated else "") + name)
    return " ∨ ".join(literals)


def resolution_prove(kb_text, query_text):
    kb_expressions = [Parser(item).parse() for item in split_kb(kb_text)]
    query_expression = Parser(query_text).parse()

    clauses = set()
    for expression in kb_expressions:
        clauses.update(cnf_clauses(expression))

    # Add the CNF clauses of NOT(query) for refutation.
    negated_query = ("not", query_expression)
    clauses.update(cnf_clauses(negated_query))

    print("\nInput:")
    print("KB:", kb_text)
    print("Query:", query_text)
    print("\nInitial clauses (KB + NOT query):")
    for clause in sorted(clauses, key=lambda c: (len(c), sorted(c))):
        print("  ", show_clause(clause))

    if frozenset() in clauses:
        print("\nPROVED")
        print("Empty clause (□) is present.")
        return True

    while True:
        new_clauses = set()
        current = list(clauses)

        for clause1, clause2 in itertools.combinations(current, 2):
            for resolvent in resolve(clause1, clause2):
                if not resolvent:
                    print("\nPROVED")
                    print("Derived empty clause (□).")
                    return True
                if resolvent not in clauses:
                    new_clauses.add(resolvent)

        if not new_clauses:
            print("\nNOT PROVED")
            print("No new clauses can be generated.")
            return False

        clauses.update(new_clauses)


# ---------- MAIN: USER INPUT ----------
if __name__ == "__main__":
    print("PROPOSITIONAL LOGIC - QUERY PROOF USING RESOLUTION")
    try:
        kb = input("Enter Knowledge Base (example: {P -> Q, P}): ").strip()
        query = input("Enter Query: ").strip()
        resolution_prove(kb, query)
    except ValueError as error:
        print("Input Error:", error)
