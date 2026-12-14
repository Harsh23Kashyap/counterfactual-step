"""A lossless column projection of every case, with validation state explicit."""
import gzip
import json
from pathlib import Path
import sys

ROOT=Path(__file__).resolve().parent


def flatten(obj,prefix=''):
    result={}
    for key,value in obj.items():
        assert '.' not in key
        name=f'{prefix}.{key}' if prefix else key
        if isinstance(value,dict):result.update(flatten(value,name))
        else:result[name]=value
    return result


def expand(columns,values):
    result={}
    for name,value in zip(columns,values):
        parts=name.split('.');current=result
        for key in parts[:-1]:current=current.setdefault(key,{})
        current[parts[-1]]=value
    return result


def main():
    assert json.loads((ROOT/'results/terminal.json').read_text())['state']=='completed'
    rows=json.loads(gzip.decompress((ROOT/'results/cases.json.gz').read_bytes()))
    columns=sorted(flatten(rows[0]));values=[]
    for i,row in enumerate(rows):
        flat=flatten(row);assert sorted(flat)==columns and row['id']==i
        packed=[flat[name] for name in columns]
        assert expand(columns,packed)==row
        values.append(packed)
    try:validation=json.loads((ROOT/'independent-check.json').read_text())['state']
    except (FileNotFoundError,json.JSONDecodeError,KeyError):validation='pending'
    body={'columns':columns,'cases':values,'populations':json.loads((ROOT/'results/populations.json').read_text()),
          'summary':json.loads((ROOT/'results/summary.json').read_text()),
          'meta':{'validation_state':validation,'scope':'Finite scalar binary-label model; not real-data or general privacy certification',
                  'epsilon':1,'delta':0.01,'source':'https://arxiv.org/pdf/2103.03279v2'}}
    extra=ROOT/'analysis/noiseless-control.json'
    body['post_run_noiseless_control']=json.loads(extra.read_text()) if extra.exists() else None
    assert len(body['cases'])==4614 and len(body['populations'])==90
    text=json.dumps(body,separators=(',',':'),allow_nan=False)+'\n'
    path=ROOT/'site/study.json'
    if '--check' in sys.argv:assert path.read_text()==text
    else:path.parent.mkdir(exist_ok=True);path.write_text(text)
    if '--release' in sys.argv:
        assert validation=='passed','Independent validation must finish before release'
        assert body['post_run_noiseless_control'] and body['post_run_noiseless_control']['state']=='passed'
    print('PASS: all4614records round-trip losslessly; all90groups/summary retained; validation='+validation)

if __name__=='__main__':main()
