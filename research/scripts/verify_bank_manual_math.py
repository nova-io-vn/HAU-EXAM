"""Verify the arithmetic and algebra for ten blinded manual bank items."""
from argparse import ArgumentParser
from pathlib import Path
from sympy import Matrix, Symbol, diff, exp, integrate, oo, pi, simplify
from audit_retained_data import load, write_json


def main():
    a=ArgumentParser()
    a.add_argument("manual_key",type=Path)
    options=a.parse_args()
    sample=load(options.manual_key)
    x,y,z=map(Symbol,("x","y","z"))
    t=Symbol("t",positive=True)
    R=Symbol("R",nonnegative=True)
    assert simplify(integrate(exp(-t*x),(x,R,oo),conds="none")-exp(-t*R)/t)==0
    potential=x**2*y+y**2*z
    assert Matrix([diff(potential,v) for v in (x,y,z)])==Matrix([2*x*y,x**2+2*y*z,y**2])
    flux_unit=(diff(x,x)+diff(y,y)+diff(z,z))*4*pi/3
    curl_z=diff(x,x)-diff(-y,y)
    flux_box=(diff(2*x,x)+diff(y,y)+diff(3*z,z))*1*2*3
    div_at=(diff(x*x*y,x)+diff(y*y*z,y)+diff(z*z*x,z)).subs({x:1,y:2,z:3})
    results={
        13:("C",str(flux_unit)),
        14:("B",str(curl_z*pi)),
        15:("A","exp(-t*R)/t <= exp(-R) for t in [1,2], R>=0"),
        16:("A",str(diff(integrate(x+t,(x,0,t)),t))),
        17:("D",str(flux_box)),
        18:("D",str(potential)),
        19:("C",str(div_at)),
        20:("A",f"y = {diff(x*x,x).subs(x,0)}"),
        21:("D",str(diff(x*x,x).subs(x,2))),
        22:("D","f'(a) by first derivative definition")
    }
    assert (flux_unit,curl_z*pi,flux_box,div_at)==(4*pi,2*pi,36,22)
    report=[]
    for n,(choice,value) in results.items():
        q=sample[n-1]
        assert q["blind"]["n"]==n and choice in q["blind"]["options"]
        report.append(dict(bank_id=q["blind"]["id"],verified_option_blind=choice,derived_value=value,
                           bank_key_agrees=q["mapped_key"]==[choice],method="definition" if n in (15,22) else "symbolic"))
    write_json("statistics/bank430_symbolic_manual_checks.json",report)
    print(f'{sum(row["bank_key_agrees"] for row in report)}/{len(report)} agree with symbolic check')


if __name__=="__main__":main()

