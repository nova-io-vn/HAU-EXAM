"""Check the numerical and algebraic claims from the new blind rubric round."""

from fractions import Fraction
from sympy import Matrix, Rational, Symbol, diff, integrate, pi, simplify
from audit_retained_data import OUT, load, write_json


def main():
    r, x, y, z, t, a = [Symbol(v) for v in "rxyzta"]
    a_set = Matrix([[1, 2], [3, 4]])
    b_set = Matrix([[2, 1], [4, 3]])
    determinant = Matrix([[1, 1, 2, 0], [2, 0, 2, 3], [0, 4, 3, 4], [2, 1, 0, 2]])
    transformed = Matrix([[1, 1, 1], [1, 2, -1], [1, 4, 1]])
    cofactor = [determinant.cofactor(i, 3) for i in range(4)]
    assert determinant.det() == sum(cofactor[i] * determinant[i, 3] for i in range(4)) == -59
    assert cofactor == [22, -13, -6, 2]
    assert (a_set*b_set).det() == a_set.det()*b_set.det() == -4
    assert simplify((a*a_set).inv() - a_set.inv()/a) == Matrix.zeros(2)
    curvature = simplify((abs(diff(-x**3,x,2))/(1+diff(-x**3,x)**2)**Rational(3,2)).subs(x, Rational(1,2)))
    assert curvature == Rational(192,125)
    entries = {
        "P013": ("A", 4*pi*integrate(r**4,(r,0,1))),
        "P028": ("C", sum(diff(f,v) for f,v in zip((x**2*y,y**2*z,z**2*x),(x,y,z))).subs({x:1,y:1,z:1})),
        "P047": ("B", round(Fraction(150,136),2)),
        "P051": ("D", integrate(1,(z,0,1-x-y),(y,0,1-x),(x,0,1))),
        "P079": ("B", round(Fraction(15000,136),1)),
        "P084": ("BD", "(a A)^(-1)=A^(-1)/a for a != 0"),
        "P095": ("B", Rational(48,abs(transformed.det()))),
        "P107": ("", determinant.det()),
        "P109": ("B", 4*10),
        "P195": ("", (a_set*b_set).det()),
        "P204": ("C", tuple(diff(f,t).subs(t,1) for f in (t,t**2,t**3))),
        "P227": ("D", curvature),
        "P229": ("C", 5*3),
        "P240": ("C", Matrix([[1,3,4],[2,5,1],[3,1,2]]).det()),
        "P266": ("C", a_set.det()),
        "P302": ("AB", -a_set.det()),
    }
    expected_values = {"P013":4*pi/5,"P028":6,"P047":Fraction(11,10),"P051":Rational(1,6),"P079":Fraction(1103,10),
                       "P095":8,"P204":(1,2,3),"P240":-46,"P266":-2,"P302":2}
    for uid, expected in expected_values.items():
        assert entries[uid][1] == expected, uid
    reviews = {r["blind_id"]:r for r in load(OUT/"evaluation/bank430/rubric_review_completed_20261202.json")}
    rows = []
    for uid, (choices, value) in entries.items():
        row=reviews[uid]
        assert list(choices)==row["expected"], uid
        rows.append(dict(blind_id=uid, expected_label_set=list(choices), derived_value=str(value),
                         stored_key=row["original_key"], stored_key_correct_unique=row["correct_and_unique"]))
    write_json("statistics/bank430_rubric_symbolic_checks.json", rows)
    print(f"{len(rows)} checks agree with blind judgments")


if __name__ == "__main__":
    main()
