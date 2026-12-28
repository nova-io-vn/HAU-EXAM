from pathlib import Path
import sys,json
R=Path(__file__).resolve().parent
sys.path.insert(0,str(R.parent/'reproducibility_162/research/scripts'))
from check_confirmed_162 import RESEARCH,grade_workbook,load_workbook,read_json
issued=load_workbook(RESEARCH/'Phiếu/Toan_bo_709_cau_hoi.xlsx',data_only=True)
mapping=read_json(RESEARCH/'evaluation/faculty_review_crosswalk_private.json')
forms=[grade_workbook(RESEARCH/'Kết quả'/f'Phieu_Giang_vien_{i}.xlsx',issued,mapping)[1]['experiment'] for i in (1,2,3)]
assert all(set(f)==set(forms[0]) for f in forms)
votes=[sum(int(bool(f[i]['ready_content'])) for f in forms) for i in forms[0]]
assert len(votes)==279 and votes.count(0)+votes.count(3)==173
p=sum(votes)/(3*len(votes))
obs=sum((v*(v-1)+(3-v)*(2-v))/6 for v in votes)/len(votes)
pe=p*p+(1-p)**2
stats=dict(ready_votes=[votes.count(i) for i in range(4)],n=len(votes),observed=obs,expected=pe,fleiss=(obs-pe)/(1-pe))
print(stats)
(R/'agreement.json').write_text(json.dumps(stats,indent=2))
