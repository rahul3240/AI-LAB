import re


# ---------- TERMS ----------
class Term:
    pass


class Variable(Term):
    def __init__(self, name):
        self.name = name

    def __eq__(self, other):
        return isinstance(other, Variable) and self.name == other.name

    def __hash__(self):
        return hash(("Variable", self.name))

    def __str__(self):
        return self.name


class Constant(Term):
    def __init__(self, name):
        self.name = name

    def __eq__(self, other):
        return isinstance(other, Constant) and self.name == other.name

    def __hash__(self):
        return hash(("Constant", self.name))

    def __str__(self):
        return self.name


class Compound(Term):
    def __init__(self, name, args):
        self.name = name
        self.args = list(args)

    def __eq__(self, other):
        return (
            isinstance(other, Compound)
            and self.name == other.name
            and self.args == other.args
        )

    def __hash__(self):
        return hash(("Compound", self.name, tuple(self.args)))

    def __str__(self):
        return self.name + "(" + ", ".join(str(arg) for arg in self.args) + ")"


# ---------- TOKENIZER AND PARSER ----------
TOKEN_RE = re.compile(r"\s*([A-Za-z_][A-Za-z0-9_]*|[(),])")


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

        tokens.append(match.group(1))
        pos = match.end()

    return tokens


def is_variable_name(name):
    """Lab convention: single lowercase u-z letters (e.g. x, y, z) are variables."""
    return re.fullmatch(r"[u-z][0-9]*", name) is not None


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

    def parse_term(self):
        name = self.pop()

        if name in ("(", ")", ","):
            raise ValueError("Expected an identifier, got: " + name)

        if self.peek() == "(":
            self.pop()
            args = []

            if self.peek() == ")":
                raise ValueError("Function/predicate must have at least one argument")

            while True:
                args.append(self.parse_term())
                token = self.pop()
                if token == ")":
                    break
                if token != ",":
                    raise ValueError("Expected ',' or ')' in argument list")
                if self.peek() in (None, ")", ","):
                    raise ValueError("Missing function/predicate argument")

            return Compound(name, args)

        if is_variable_name(name):
            return Variable(name)
        return Constant(name)

    def parse(self):
        if not self.tokens:
            raise ValueError("Expression cannot be empty")
        result = self.parse_term()
        if self.peek() is not None:
            raise ValueError("Unexpected trailing token: " + self.peek())
        return result


# ---------- UNIFICATION OPERATIONS ----------
def apply_substitution(term, theta):
    if isinstance(term, Variable):
        if term in theta:
            return apply_substitution(theta[term], theta)
        return term

    if isinstance(term, Compound):
        return Compound(
            term.name,
            [apply_substitution(arg, theta) for arg in term.args]
        )

    return term


def occurs(variable, term, theta):
    term = apply_substitution(term, theta)

    if variable == term:
        return True
    if isinstance(term, (Variable, Constant)):
        return False
    if isinstance(term, Compound):
        return any(occurs(variable, arg, theta) for arg in term.args)
    return False


def unify_terms(expr1, expr2):
    theta = {}
    equations = [(expr1, expr2)]

    while equations:
        left, right = equations.pop(0)
        left = apply_substitution(left, theta)
        right = apply_substitution(right, theta)

        if left == right:
            continue

        if isinstance(left, Variable):
            if occurs(left, right, theta):
                return None, "Occurs-check failure"
            theta[left] = right
            continue

        if isinstance(right, Variable):
            if occurs(right, left, theta):
                return None, "Occurs-check failure"
            theta[right] = left
            continue

        if isinstance(left, Constant) and isinstance(right, Constant):
            return None, "Different constants"

        if isinstance(left, Compound) and isinstance(right, Compound):
            if left.name != right.name or len(left.args) != len(right.args):
                return None, "Different function/predicate names or arities"
            equations = list(zip(left.args, right.args)) + equations
            continue

        return None, "Term types do not match"

    # Normalize the final substitutions so every value is fully substituted.
    normalized = {}
    for variable, value in theta.items():
        normalized[variable] = apply_substitution(value, theta)

    return normalized, None


def unify(expr1_text, expr2_text):
    expr1 = Parser(expr1_text).parse()
    expr2 = Parser(expr2_text).parse()

    theta, reason = unify_terms(expr1, expr2)

    print("\nInput:")
    print("Expression 1:", expr1_text)
    print("Expression 2:", expr2_text)
    print("\nResult:")

    if theta is None:
        print("FAILURE")
        print("Reason:", reason)
        return False

    if theta:
        bindings = ", ".join(
            f"{variable.name} / {value}"
            for variable, value in theta.items()
        )
    else:
        bindings = ""

    print("MGU: θ = {" + bindings + "}")
    print("Unification successful.")
    return True


# ---------- MAIN: USER INPUT ----------
if __name__ == "__main__":
    print("FIRST-ORDER LOGIC - UNIFICATION")
    try:
        expr1 = input("Enter Expression 1: ").strip()
        expr2 = input("Enter Expression 2: ").strip()
        unify(expr1, expr2)
    except ValueError as error:
        print("Input Error:", error)
