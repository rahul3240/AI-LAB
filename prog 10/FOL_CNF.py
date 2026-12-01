import re

TOKEN = re.compile(r"\s*(<->|<=>|->|=>|[∀∃¬~!∧&∨|↔→]|[A-Za-z_]\w*|[(),])")

WORDS = {
    "forall": "∀", "exists": "∃", "not": "¬",
    "and": "∧", "or": "∨", "->": "→",
    "=>": "→", "<->": "↔", "<=>": "↔",
    "~": "¬", "!": "¬", "&": "∧", "|": "∨"
}


class Parser:
    def __init__(self, text):
        self.t, p = [], 0
        while p < len(text):
            m = TOKEN.match(text, p)
            if not m:
                if text[p:].strip():
                    raise ValueError("Invalid character: " + text[p])
                break
            x = m.group(1)
            self.t.append(WORDS.get(x.lower(), x))
            p = m.end()
        self.i = 0

    def peek(self):
        return self.t[self.i] if self.i < len(self.t) else None

    def pop(self):
        x = self.peek()
        if x is None:
            raise ValueError("Unexpected end of formula")
        self.i += 1
        return x

    def need(self, x):
        if self.pop() != x:
            raise ValueError("Expected " + x)

    def parse(self):
        x = self.iff()
        if self.peek() is not None:
            raise ValueError("Unexpected token: " + self.peek())
        return x

    def iff(self):
        x = self.imp()
        while self.peek() == "↔":
            self.pop()
            x = ("iff", x, self.imp())
        return x

    def imp(self):
        x = self.or_expr()
        if self.peek() == "→":
            self.pop()
            return ("imp", x, self.imp())
        return x

    def or_expr(self):
        x = self.and_expr()
        while self.peek() == "∨":
            self.pop()
            x = ("or", x, self.and_expr())
        return x

    def and_expr(self):
        x = self.unary()
        while self.peek() == "∧":
            self.pop()
            x = ("and", x, self.unary())
        return x

    def unary(self):
        x = self.peek()

        if x == "¬":
            self.pop()
            return ("not", self.unary())

        if x in ("∀", "∃"):
            q, v = self.pop(), self.pop()
            return ("all" if q == "∀" else "some", v, self.iff())

        if x == "(":
            self.pop()
            y = self.iff()
            self.need(")")
            return y

        return self.predicate()

    def term(self):
        x = self.pop()
        if self.peek() == "(":
            self.pop()
            args = [self.term()]
            while self.peek() == ",":
                self.pop()
                args.append(self.term())
            self.need(")")
            return ("fn", x, tuple(args))
        return x

    def predicate(self):
        name = self.pop()
        args = []

        if self.peek() == "(":
            self.pop()
            if self.peek() != ")":
                args.append(self.term())
                while self.peek() == ",":
                    self.pop()
                    args.append(self.term())
            self.need(")")

        return ("pred", name, tuple(args))


# 1. Eliminate implications and biconditionals
def eliminate(n):
    k = n[0]

    if k == "imp":
        return ("or", ("not", eliminate(n[1])), eliminate(n[2]))

    if k == "iff":
        a, b = eliminate(n[1]), eliminate(n[2])
        return ("and",
                ("or", ("not", a), b),
                ("or", ("not", b), a))

    if k in ("and", "or"):
        return (k, eliminate(n[1]), eliminate(n[2]))

    if k == "not":
        return (k, eliminate(n[1]))

    if k in ("all", "some"):
        return (k, n[1], eliminate(n[2]))

    return n


# 2. Move negations inward (NNF)
def nnf(n, neg=False):
    k = n[0]

    if k == "not":
        return nnf(n[1], not neg)

    if k == "pred":
        return ("not", n) if neg else n

    if k in ("and", "or"):
        op = ("or" if k == "and" else "and") if neg else k
        return (op, nnf(n[1], neg), nnf(n[2], neg))

    if k in ("all", "some"):
        q = ("some" if k == "all" else "all") if neg else k
        return (q, n[1], nnf(n[2], neg))

    raise ValueError("Remove implications first")


# Find variables in terms
def term_vars(t):
    if isinstance(t, str):
        return {t}
    return set().union(*(term_vars(a) for a in t[2])) if t[2] else set()


# Find free variables
def free_vars(n):
    k = n[0]

    if k == "pred":
        return set().union(*(term_vars(t) for t in n[2])) if n[2] else set()

    if k == "not":
        return free_vars(n[1])

    if k in ("and", "or"):
        return free_vars(n[1]) | free_vars(n[2])

    if k in ("all", "some"):
        return free_vars(n[2]) - {n[1]}

    return set()


# 3. Standardize variables apart
def standardize(n):
    free, used, seen = free_vars(n), set(), set()

    def collect_term(t):
        if isinstance(t, str):
            used.add(t)
        else:
            used.add(t[1])
            for a in t[2]:
                collect_term(a)

    def collect(x):
        if x[0] == "pred":
            used.add(x[1])
            for t in x[2]:
                collect_term(t)

        elif x[0] == "not":
            collect(x[1])

        elif x[0] in ("and", "or"):
            collect(x[1])
            collect(x[2])

        elif x[0] in ("all", "some"):
            used.add(x[1])
            collect(x[2])

    collect(n)
    count = [1]

    def fresh(v):
        while True:
            z = v + str(count[0])
            count[0] += 1
            if z not in used:
                used.add(z)
                return z

    def mt(t, env):
        if isinstance(t, str):
            return env.get(t, t)
        return ("fn", t[1], tuple(mt(a, env) for a in t[2]))

    def go(x, env):
        k = x[0]

        if k == "pred":
            return (k, x[1], tuple(mt(t, env) for t in x[2]))

        if k == "not":
            return (k, go(x[1], env))

        if k in ("and", "or"):
            return (k, go(x[1], env), go(x[2], env))

        if k in ("all", "some"):
            v = x[1]
            new = fresh(v) if v in seen or v in free else v
            seen.add(v)
            e = dict(env)
            e[v] = new
            return (k, new, go(x[2], e))

        return x

    return go(n, {})


# 4. Move quantifiers to the front (Prenex form)
def prenex(n):
    k = n[0]

    if k in ("all", "some"):
        p, m = prenex(n[2])
        return [(k, n[1])] + p, m

    if k in ("and", "or"):
        p, a = prenex(n[1])
        q, b = prenex(n[2])
        return p + q, (k, a, b)

    return [], n


# Substitute variables
def substitute(n, v, value):

    def mt(t):
        if isinstance(t, str):
            return value if t == v else t
        return ("fn", t[1], tuple(mt(a) for a in t[2]))

    k = n[0]

    if k == "pred":
        return (k, n[1], tuple(mt(t) for t in n[2]))

    if k == "not":
        return (k, substitute(n[1], v, value))

    if k in ("and", "or"):
        return (k,
                substitute(n[1], v, value),
                substitute(n[2], v, value))

    if k in ("all", "some") and n[1] != v:
        return (k, n[1], substitute(n[2], v, value))

    return n


# 5. Skolemization
def skolemize(prefix, matrix):
    universal, used, fi, ci = [], set(), 0, 1

    def sym_term(t):
        if isinstance(t, str):
            used.add(t)
        else:
            used.add(t[1])
            for a in t[2]:
                sym_term(a)

    def symbols(x):
        if x[0] == "pred":
            used.add(x[1])
            for t in x[2]:
                sym_term(t)

        elif x[0] == "not":
            symbols(x[1])

        elif x[0] in ("and", "or"):
            symbols(x[1])
            symbols(x[2])

    symbols(matrix)

    for k, v in prefix:

        if k == "all":
            universal.append(v)

        else:
            if universal:
                names = ["f", "g", "h", "k", "m", "n", "s", "t"]

                while fi < len(names) and names[fi] in used:
                    fi += 1

                if fi < len(names):
                    name = names[fi]
                else:
                    while "sk" + str(fi) in used:
                        fi += 1
                    name = "sk" + str(fi)

                fi += 1
                used.add(name)
                value = ("fn", name, tuple(universal))

            else:
                while "c" + str(ci) in used:
                    ci += 1

                value = "c" + str(ci)
                used.add(value)
                ci += 1

            matrix = substitute(matrix, v, value)

    return matrix


# 6. Distribute OR over AND
def distribute(n):
    k = n[0]

    if k == "and":
        return ("and", distribute(n[1]), distribute(n[2]))

    if k == "or":
        a, b = distribute(n[1]), distribute(n[2])

        if a[0] == "and":
            return ("and",
                    distribute(("or", a[1], b)),
                    distribute(("or", a[2], b)))

        if b[0] == "and":
            return ("and",
                    distribute(("or", a, b[1])),
                    distribute(("or", a, b[2])))

        return ("or", a, b)

    return n


# Display terms
def show_term(t):
    if isinstance(t, str):
        return t

    return t[1] + "(" + ", ".join(show_term(a) for a in t[2]) + ")"


# Display final expression
def show(n, parent=0):
    k = n[0]

    if k == "pred":
        return n[1] + (
            "(" + ", ".join(map(show_term, n[2])) + ")"
            if n[2] else ""
        )

    if k == "not":
        return "¬" + show(n[1], 3)

    p = 2 if k == "and" else 1

    s = show(n[1], p) + (
        " ∧ " if k == "and" else " ∨ "
    ) + show(n[2], p)

    return "(" + s + ")" if p < parent else s


# Complete CNF conversion
def convert_to_cnf(text):
    n = Parser(text).parse()

    n = eliminate(n)
    n = nnf(n)
    n = standardize(n)

    prefix, matrix = prenex(n)

    matrix = skolemize(prefix, matrix)
    matrix = distribute(matrix)

    return show(matrix)


if __name__ == "__main__":

    fol = input("Enter FOL expression: ")

    try:
        cnf = convert_to_cnf(fol)

        print("\nInput FOL :", fol)
        print("Output CNF:", cnf)

    except ValueError as e:
        print("Error:", e)