"""Recompute the closures used in four database-model question reviews."""

from itertools import combinations
from audit_retained_data import write_json


def closure(attrs, dependencies):
    present = set(attrs)
    while True:
        step = present.union(*(right for left, right in dependencies if left <= present))
        if step == present:
            return present
        present = step


def subsets(attrs):
    for n in range(len(attrs) + 1):
        for combo in combinations(sorted(attrs), n):
            yield set(combo)


def projection(attrs, dependencies):
    return [(start, extra) for start in subsets(attrs)
            if (extra := (closure(start, dependencies) & set(attrs)) - start)]


def main():
    f = lambda pairs: [(set(k), set(v)) for k, v in pairs]
    deps = f([("A", "BCD"), ("BC", "DA"), ("D", "B")])
    merged = projection("DB", deps) + projection("ACD", deps)
    assert closure("BC", deps) == set("ABCD") and closure("BC", merged) == set("BC")
    transitive = f([("A","B"),("B","C")])
    assert closure("A",transitive)==set("ABC") and closure("B",transitive)==set("BC")
    bcnf = f([("A", "CD"), ("D", "B")])
    assert closure("D",bcnf)==set("BD") and closure("A",bcnf)==set("ABCD")
    dep = f([("12", "345"), ("4", "2")])
    candidates = [x for x in subsets("12345") if closure(x,dep) == set("12345")]
    minimal=[x for x in candidates if not any(s < x for s in candidates)]
    assert minimal == [set("12"),set("14")]
    assert closure("4",dep)==set("24")
    write_json("statistics/functional_dependency_checks.json",[
        dict(blind_id="S14", result="BC->AD not preserved; using projections gives BC+ = BC"),
        dict(blind_id="S26", result="A+ = ABC and B+ = BC; B->C violates 3NF"),
        dict(blind_id="S69", result="A+ = ABCD and D+ = BD; D->B violates BCNF"),
        dict(blind_id="V20", result="candidate keys A1A2 and A1A4; A4+ = A2A4; A4 is prime but not a superkey"),
    ])
    print("4 functional-dependency checks passed")


if __name__=="__main__":
    main()
