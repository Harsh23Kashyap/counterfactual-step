"""First complete scalar-logistic center and matched-noise population census."""
from collections import Counter
from fractions import Fraction
from itertools import product
import gzip
import hashlib
import json
import math
from pathlib import Path
import platform
import subprocess
import sys
import time
import traceback

from local_update import train, local_centers, optimum, two_newton
from gaussian_risk import expected_softplus, softplus, tail_bound

ROOT=Path(__file__).resolve().parent
POLICIES=('source','candidate','two_newton','exact_summary')
POPULATIONS=(Fraction(1,10),Fraction(1,4),Fraction(1,2),Fraction(3,4),Fraction(9,10))


def compare(rows,left,right):
    diffs=[r['center_errors'][left]-r['center_errors'][right] for r in rows]
    return {'mean_paired_difference':math.fsum(diffs)/len(diffs),'wins':sum(x < -1e-12 for x in diffs),
            'ties':sum(abs(x)<=1e-12 for x in diffs),'losses':sum(x>1e-12 for x in diffs)}


def main():
    out=ROOT/'results'
    if out.exists():raise SystemExit('First results already exist; refusing overwrite.')
    out.mkdir();start=time.monotonic()
    try:
        rows=[]
        for n,lam in product((16,64),(.125,.5,2.0)):
            for m in (0,n//8,n//4):
                for k in range(n+1):
                    artifact=train(k,n,lam)
                    for j in range(max(0,m-(n-k)),min(k,m)+1):
                        local=local_centers(artifact,m,j,lam)
                        retained=optimum(k-j,n-m,lam)
                        means={'source':local['source'],'candidate':local['candidate'],
                               'two_newton':two_newton(local['source'],k-j,n-m,lam) if m else artifact['w'],
                               'exact_summary':retained}
                        errors={name:abs(mu-retained) for name,mu in means.items()}
                        assert errors['candidate']<=local['returned_bound']+1e-10
                        assert all(error<=local['gamma']+1e-10 for error in errors.values())
                        expectations={name:expected_softplus(mu,local['sigma']) for name,mu in means.items()}
                        rows.append({'id':len(rows),'n':n,'lambda':lam,'m':m,'k':k,'j':j,'training_artifact':artifact,
                                     'local':local,'means':means,'center_errors':errors,'noise_expected_softplus':expectations,
                                     'omitted_tail_bounds':{name:tail_bound(mu,local['sigma']) if local['sigma'] else 0.0 for name,mu in means.items()}})
                print(json.dumps({'configuration_completed':{'n':n,'lambda':lam,'m':m},'cases_collected':len(rows)}),flush=True)
        assert len(rows)==4614
        populations=[]
        for n,lam in product((16,64),(.125,.5,2.0)):
            for m,p in product((0,n//8,n//4),POPULATIONS):
                group=[r for r in rows if (r['n'],r['lambda'],r['m'])==(n,lam,m)]
                by_count={k:[r for r in group if r['k']==k] for k in range(n+1)}
                weights=[Fraction(math.comb(n,k))*p**k*(1-p)**(n-k) for k in range(n+1)]
                assert sum(weights)==1
                entropy=-float(p)*math.log(float(p))-(1-float(p))*math.log1p(-float(p))
                risks={};worst={}
                for policy in POLICIES:
                    weighted=[];choices=[]
                    for k,weight in enumerate(weights):
                        best=max(by_count[k],key=lambda r:(r['noise_expected_softplus'][policy]-float(p)*r['means'][policy],-r['j']))
                        weighted.append(float(weight)*(best['noise_expected_softplus'][policy]-float(p)*best['means'][policy]))
                        choices.append(best['j'])
                    risks[policy]=math.fsum(weighted);worst[policy]=choices
                clean=math.fsum(float(weights[k])*(softplus(by_count[k][0]['training_artifact']['w'])-float(p)*by_count[k][0]['training_artifact']['w']) for k in range(n+1))
                populations.append({'n':n,'lambda':lam,'m':m,'p_numerator':p.numerator,'p_denominator':p.denominator,
                                    'worst_delete_j_by_original_k':worst,'expected_population_loss':risks,
                                    'expected_population_excess':{name:risk-entropy for name,risk in risks.items()},
                                    'bernoulli_entropy':entropy,'clean_original_model_loss':clean})
        assert len(populations)==90
        summary={'cases':len(rows),'public_configurations':18,'population_groups':len(populations),
                 'candidate_vs_source':compare(rows,'candidate','source'),
                 'candidate_vs_two_newton':compare(rows,'candidate','two_newton'),
                 'candidate_vs_exact_summary':compare(rows,'candidate','exact_summary'),
                 'guard_states':dict(Counter(r['local']['candidate_state'] for r in rows)),
                 'bound_violations':0,'center_gamma_violations':0,
                 'maximum_omitted_tail_bound':max(b for r in rows for b in r['omitted_tail_bounds'].values()),
                 'candidate_worst_population_loss_lower_than_source_groups':sum(r['expected_population_loss']['candidate']<r['expected_population_loss']['source']-1e-10 for r in populations),
                 'candidate_worst_population_loss_higher_than_source_groups':sum(r['expected_population_loss']['candidate']>r['expected_population_loss']['source']+1e-10 for r in populations),
                 'scope':'Finite1Dbinary-label family; independently implemented formulas and fixed matched Gaussian noise; no real-data/high-dimensional/general privacy claim'}
        manifest=[]
        for name,body in [('cases.json.gz',rows),('populations.json',populations),('summary.json',summary)]:
            raw=(json.dumps(body,sort_keys=True,separators=(',',':'))+'\n').encode()
            (out/name).write_bytes(gzip.compress(raw,mtime=0) if name.endswith('.gz') else raw)
            manifest.append({'file':name,'uncompressed_sha256':hashlib.sha256(raw).hexdigest()})
        (out/'manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')
        (out/'execution.json').write_text(json.dumps({'executed_commit':subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip(),
                                                  'source_sha256':{name:hashlib.sha256((ROOT/name).read_bytes()).hexdigest() for name in ['study.py','local_update.py','gaussian_risk.py','reference_quadrature.py']},
                                                  'python':sys.version,'platform':platform.platform()},indent=2)+'\n')
        (out/'terminal.json').write_text(json.dumps({'state':'completed','cases':len(rows),'population_groups':len(populations),'elapsed_seconds':time.monotonic()-start},indent=2)+'\n')
        print(json.dumps({'state':'completed','cases':len(rows),'population_groups':len(populations),'elapsed_seconds':time.monotonic()-start}),flush=True)
    except BaseException:
        (out/'FIRST_FAILURE.txt').write_text(traceback.format_exc());raise

if __name__=='__main__':main()
