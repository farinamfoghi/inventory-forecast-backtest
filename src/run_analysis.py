"""Run from repository root: python src/run_analysis.py."""
import argparse, json
from pathlib import Path
from analysis import resolve_data, load_shortlist, summary, raw_audit, SHORT_NAME, RAW_NAME
from visuals import produce_charts

p=argparse.ArgumentParser()
p.add_argument('--require-raw', action='store_true',help='Reject incomplete source package.')
a=p.parse_args()
s=load_shortlist(resolve_data(SHORT_NAME))
result=summary(s)
raw_path=resolve_data(RAW_NAME,required=a.require_raw)
if raw_path is not None:
    result['raw_audit']=raw_audit(raw_path,s)
else:
    result['raw_audit']={'status':'NOT VERIFIED: source absent'}
produce_charts(s,result,'figures',show=False)
Path('figures/metrics.json').write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps(result,indent=2))
