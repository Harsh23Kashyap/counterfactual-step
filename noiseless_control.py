"""Post-run strongest-family control; never rewrites the frozen first results."""
from decimal import Decimal, localcontext
from fractions import Fraction
import gzip
import hashlib
import json
import math
from pathlib import Path

ROOT=Path(__file__).resolve().parent


def main():
    out=ROOT/'analysis';out.mkdir(exist_ok=True);target=out/'noiseless-control.json'
    if target.exists():raise SystemExit('Post-run control already exists; refusing overwrite.')
    cases=json.loads(gzip.decompress((ROOT/'results/cases.json.gz').read_bytes()))
    groups=json.loads((ROOT/'results/populations.json').read_text());answer=[];checked=0
    for group in groups:
        n,lam,m=group['n'],group['lambda'],group['m'];p=Fraction(group['p_numerator'],group['p_denominator'])
        selected=[r for r in cases if (r['n'],r['lambda'],r['m'])==(n,lam,m)]
        by_count={k:[r for r in selected if r['k']==k] for k in range(n+1)}
        weights=[Fraction(math.comb(n,k))*p**k*(1-p)**(n-k) for k in range(n+1)]
        weighted=[];high_precision=[];chosen=[]
        with localcontext() as context:
            context.prec=60;dp=Decimal(p.numerator)/p.denominator
            for k,weight in enumerate(weights):
                scored=[];decimal_scored=[]
                for row in by_count[k]:
                    mu=row['means']['exact_summary']
                    risk=max(mu,0)+math.log1p(math.exp(-abs(mu)))-float(p)*mu
                    dmu=Decimal(mu);ref=(1+dmu.exp()).ln()-dp*dmu
                    assert abs(Decimal(risk)-ref)<=Decimal('1e-12')
                    scored.append((risk,-row['j']));decimal_scored.append(ref);checked+=1
                best=max(scored);chosen.append(-best[1]);weighted.append(float(weight)*best[0])
                dw=Decimal(weight.numerator)/weight.denominator
                high_precision.append(dw*max(decimal_scored))
            risk=math.fsum(weighted);reference=sum(high_precision)
            assert abs(Decimal(risk)-reference)<=Decimal('1e-12')
        answer.append({'n':n,'lambda':lam,'m':m,'p_numerator':p.numerator,'p_denominator':p.denominator,
                       'expected_population_loss':risk,'expected_population_excess':risk-group['bernoulli_entropy'],
                       'worst_delete_j_by_original_k':chosen,'sigma':0.0})
    assert len(answer)==90 and checked==4614*5
    result={'state':'passed','classification':'post_run_control_completeness_audit_not_preregistered',
            'cases_checked_at_five_populations':checked,'groups':answer,
            'source_cases_archive_sha256':hashlib.sha256((ROOT/'results/cases.json.gz').read_bytes()).hexdigest(),
            'scope':'Exact noiseless count-summary retraining only for this scalar binary-label family; not a general model or retained-data differential-privacy claim'}
    target.write_text(json.dumps(result,indent=2)+'\n')
    print('PASS: post-run noiseless reference;23070case/populationvalues and90weightedgroups checked with60digitDecimal.')

if __name__=='__main__':main()
