from sympy import Eq, solve, sympify
import re
from math import sqrt

def readunits():
    global units
    units = {}
    with open("Eq.txt", "r") as eq:
        dump = [line.strip() for line in eq if line.strip()]
        dump = dump[dump.index("#unit") + 1:dump.index("#equation")]
        for unit in dump:
            units[unit[:unit.index("(")].strip()] = (
                unit[unit.index("(") + 1:unit.index(")")].strip(),
                unit[unit.index(")") + 3:len(unit) - 1].strip()
            )
        print(units)
    readEq()


def readEq():
    global relations
    relations = {}

    with open("Eq.txt", "r") as f:
        dump = [line.strip() for line in f if line.strip()]
        dump = dump[dump.index("#equation") + 1:]

    for line in dump:
        eq_str = re.sub(r'\s+', '', line)
        if '=' not in eq_str:
            continue

        left_str, right_str = eq_str.split('=')
        left = sympify(left_str)
        right = sympify(right_str)
        equation = Eq(left, right)
        variables = list(equation.free_symbols)

        for var in variables:
            sols = solve(equation, var)
            for s in sols:
                # Skip negative square roots or purely negative duplicates
                s_str = str(s)
                if s_str.startswith('-sqrt'):
                    continue
                if str(var) not in relations:
                    relations[str(var)] = []
                if s_str not in relations[str(var)]:
                    relations[str(var)].append(s_str)

    for var, rhs_list in relations.items():
        print(f"{var}: {rhs_list}")
    postReadCleanup()

def postReadCleanup():
    print(units)
    print(relations)
    for u in units:
        if u not in relations:
            print(f"Unit {u} defined but never used")
    for rel in relations:
        if rel not in units:
            raise ValueError(f"{rel} has equations assigned but no name or symbols in unit definitions")
def findAppropriateEq(output: str, *knowndata, visited=None):
    if visited is None:
        visited = set()

    if output in visited:
        return None
    visited.add(output)

    # Convert known variables to a set for easy checking
    known = set(knowndata)

    if output not in relations:
        return None

    for i in range(len(relations[output])):
        rhs_expr = relations[output][i]
        vars_in_rhs = {str(v) for v in sympify(rhs_expr).free_symbols}

        # If all variables are known, return this equation
        if vars_in_rhs.issubset(known):
            return f"{output} = {rhs_expr}"

        # Try to resolve unknown variables
        for v in vars_in_rhs - known:
            # Recursively resolve v, but include known variables
            step = findAppropriateEq(v, *known, visited=visited)
            if step is not None:
                # Add newly resolved variable to known set
                known.add(v)
                print(step)
        if vars_in_rhs.issubset(known):
            return f"{output} = {rhs_expr}"

    return None
# Example call
readunits()
print(findAppropriateEq("kineticenergy", "velocity", "force", "acceleration"))