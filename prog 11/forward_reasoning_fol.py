import re


# Parse a predicate
def parse_atom(text):
    text = text.strip().rstrip(".")
    m = re.fullmatch(r"([A-Za-z_]\w*)\s*(?:\((.*)\))?", text)

    if not m:
        raise ValueError("Invalid predicate: " + text)

    name, args = m.groups()

    if args is None or not args.strip():
        return name, ()

    args = tuple(x.strip() for x in args.split(","))
    return name, args


# Parse rules
def parse_rule(text):
    parts = re.split(r"\s*(?:->|→|=>)\s*", text, maxsplit=1)

    if len(parts) != 2:
        raise ValueError("Invalid rule")

    left, right = parts

    premises = re.split(r"\s*(?:∧|&|\band\b)\s*", left,
                        flags=re.IGNORECASE)

    premises = tuple(parse_atom(p) for p in premises if p.strip())
    conclusion = parse_atom(right)

    return premises, conclusion


# Check whether a term is a variable
def is_variable(term):
    return term.startswith("?") or term[0].islower()


# Resolve variable substitutions
def resolve(term, substitution):
    while is_variable(term) and term in substitution:
        term = substitution[term]
    return term


# Unification
def unify_atoms(pattern, fact, substitution=None):
    if substitution is None:
        substitution = {}
    else:
        substitution = dict(substitution)

    p1, a1 = pattern
    p2, a2 = fact

    if p1 != p2 or len(a1) != len(a2):
        return None

    for x, y in zip(a1, a2):
        x = resolve(x, substitution)
        y = resolve(y, substitution)

        if x == y:
            continue
        elif is_variable(x):
            substitution[x] = y
        elif is_variable(y):
            substitution[y] = x
        else:
            return None

    return substitution


# Apply substitution
def apply_substitution(atom, substitution):
    name, args = atom

    return name, tuple(resolve(x, substitution) for x in args)


# Find matching substitutions for premises
def find_matches(premises, facts):
    results = []

    def match_next(index, substitution):
        if index == len(premises):
            results.append(substitution)
            return

        premise = apply_substitution(premises[index], substitution)

        for fact in facts:
            new_sub = unify_atoms(premise, fact, substitution)

            if new_sub is not None:
                match_next(index + 1, new_sub)

    match_next(0, {})
    return results


# Forward chaining algorithm
def forward_chain(facts, rules):
    known = list(dict.fromkeys(facts))
    known_set = set(known)
    derived = []

    while True:
        new_fact_added = False

        for premises, conclusion in rules:

            substitutions = find_matches(premises, list(known))

            for sub in substitutions:
                new_fact = apply_substitution(conclusion, sub)

                if any(is_variable(x) for x in new_fact[1]):
                    continue

                if new_fact not in known_set:
                    known_set.add(new_fact)
                    known.append(new_fact)
                    derived.append(new_fact)
                    new_fact_added = True

        if not new_fact_added:
            break

    return known, derived


# Display predicate
def show(atom):
    name, args = atom

    if not args:
        return name

    return name + "(" + ", ".join(args) + ")"


# Main program
if __name__ == "__main__":

    print("FORWARD REASONING USING FIRST-ORDER LOGIC")

    try:
        # Read facts
        n = int(input("\nEnter number of facts: "))
        facts = []

        for i in range(n):
            facts.append(parse_atom(input(f"Enter fact {i+1}: ")))

        # Read rules
        r = int(input("\nEnter number of rules: "))
        rules = []

        for i in range(r):
            rules.append(parse_rule(input(f"Enter rule {i+1}: ")))

        # Read query
        query = parse_atom(input("\nEnter query: "))

        # Perform forward reasoning
        known, derived = forward_chain(facts, rules)

        print("\n---------- RESULT ----------")
        print("Query:", show(query))

        # Check whether query is proved
        proved = any(unify_atoms(query, fact) is not None
                     for fact in known)

        if proved:
            print("PROVED")

            if query in facts:
                print("Query is already present in the knowledge base.")
            else:
                print("Query is derived using the given rules.")

        else:
            print("NOT PROVED")
            print("No fact or rule derives the query.")

        # Display derived facts
        print("\nDerived Facts:")

        if derived:
            for fact in derived:
                print(show(fact))
        else:
            print("No new facts derived.")

    except ValueError as e:
        print("Error:", e)