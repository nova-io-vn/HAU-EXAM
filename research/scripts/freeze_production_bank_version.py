"""Freeze dataset version references without adding source text or personal metadata."""
from hashlib import sha256
import json
from pathlib import Path
from audit_retained_data import OUT,load,write_json

d=OUT/"data"
p=d/"production_bank_census_430.json"
census=load(p)
assert census["visible_bank"]==430 and census["production_ai_outputs_matched"]==403
version="production-bank-v2-"+census["inventory_hash"][:12]
files=("production_bank_inventory_430.csv","production_bank_census_430.json","production_non_c_job_metadata.csv")
manifest=dict(version=version,observed_at=census["observed_at"],scope="production lecturer Question API",
              count=430,content_matching_method="NFC normalized, HTML decoded, excludes option order, includes correct answer text",
              groups={"A":"historical experimental benchmark; no bank ID assumed","B":"legacy production subset of C",
                      "C":340,"known_repetitions_outside_C":60,"AI_outside_ten_books":3,"manual":27,
                      "D_eligible_at_snapshot":0},
              inputs=[{"file":str(f),"sha256":sha256((d/f).read_bytes()).hexdigest()} for f in files])
write_json("data/production_bank_manifest_430.json",manifest)
history=load(d/"dataset_version_history.json")
if not any(x["version"]==version for x in history):
    history.append({"version":version,"basis":"API census plus normalized content matches",
                    "new_question_dataset":"EMPTY_IN_TEN_BOOK_SCOPE","snapshot":"production_bank_manifest_430.json"})
write_json("data/dataset_version_history.json",history)

