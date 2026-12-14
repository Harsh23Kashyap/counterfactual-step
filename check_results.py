"""Independent Decimal center oracle, whole-line integration and risk audit."""
from collections import Counter
from decimal import Decimal, localcontext
from fractions import Fraction
from functools import lru_cache
import gzip
import hashlib
from itertools import product
import json
import math
from pathlib import Path
import sys

from reference_quadrature import expectation

ROOT=Path(__file__).resolve().parent
D=Decimal
POLICIES=('source','candidate','two_newton','exact_summary')


def decimal_sigmoid(w):
    return D(1)/(D(1)+(-w).exp())


@lru_cache(maxsize=None)
def root_oracle(k,n,lam):
    with localcontext() as context:
        context.prec=60
        coefficient=D(lam);target=D(k)/D(n);lo=-1/coefficient;hi=1/coefficient
        for _ in range(240):
            mid=(lo+hi)/2
            if mid in (lo,hi):break
            if decimal_sigmoid(mid)+coefficient*mid>target:hi=mid
            else:lo=mid
        return (lo+hi)/2


def near(actual,expected,tolerance=1e-10):
    assert actual is not None and math.isfinite(actual)
    assert abs(D(actual)-expected)<=D(str(tolerance)),(actual,str(expected))


def paired(rows,left,right):
    diffs=[r['center_errors'][left]-r['center_errors'][right] for r in rows]
    return {'mean_paired_difference':math.fsum(diffs)/len(diffs),'wins':sum(x < -1e-12 for x in diffs),
            'ties':sum(abs(x)<=1e-12 for x in diffs),'losses':sum(x>1e-12 for x in diffs)}


def main():
    out=ROOT/'results';assert not (out/'FIRST_FAILURE.txt').exists()
    assert json.loads((out/'terminal.json').read_text())['state']=='completed'
    for item in json.loads((out/'manifest.json').read_text()):
        body=(out/item['file']).read_bytes()
        if item['file'].endswith('.gz'):body=gzip.decompress(body)
        assert hashlib.sha256(body).hexdigest()==item['uncompressed_sha256']
    rows=json.loads(gzip.decompress((out/'cases.json.gz').read_bytes()))
    expected=[(n,lam,m,k,j) for n,lam in product((16,64),(.125,.5,2.0)) for m in (0,n//8,n//4)
              for k in range(n+1) for j in range(max(0,m-(n-k)),min(k,m)+1)]
    assert len(rows)==len(expected)==4614
    comparisons=set();near_threshold=[];maximum_root_error=D(0)
    with localcontext() as context:
        context.prec=60
        M=D(1)/(6*D(3).sqrt())
        for i,(r,(n,lam,m,k,j)) in enumerate(zip(rows,expected)):
            assert (r['id'],r['n'],r['lambda'],r['m'],r['k'],r['j'])==(i,n,lam,m,k,j)
            artifact=r['training_artifact'];assert set(artifact)=={'n','w','hessian','third','gradient_residual'} and artifact['n']==n
            w=D(artifact['w']);l=D(lam);q=decimal_sigmoid(w)
            h=q*(1-q)+l;t=q*(1-q)*(1-2*q);res=q+l*w-D(k)/n
            near(artifact['hessian'],h);near(artifact['third'],t);near(artifact['gradient_residual'],res)
            true_original=root_oracle(k,n,lam);retained=root_oracle(k-j,n-m,lam)
            maximum_root_error=max(maximum_root_error,abs(w-true_original));assert abs(w-true_original)<=D('1e-10')
            local=r['local'];gamma=2*M*D(m)**2*4/(l**3*D(n)**2);sigma=gamma*(2*(D('1.25')/D('.01')).ln()).sqrt()
            near(local['gamma'],gamma);near(local['sigma'],sigma)
            if not m:
                assert local['candidate_state']=='unchanged_no_deletion' and local['sigma']==local['gamma']==0
                assert all(mu==artifact['w'] for mu in r['means'].values())
            else:
                deleted=D(m)*(q+l*w)-D(j)
                source=w+deleted/((n-m)*h)
                near(r['means']['source'],source)
                near(local['source'],source)
                g0=q+l*w-D(k-j)/(n-m)
                near(local['retained_gradient_at_original'],g0)
                near(local['retained_hessian_at_original'],h)
                denominator=2*h*h-g0*t;near(local['halley_denominator'],denominator)
                reason='fallback_nonpositive_denominator';proposal=None;bound=None
                if denominator>0:
                    step=-2*g0*h/denominator;proposal=w+step
                    bound=(abs(g0+h*step)+M*step**2/2+D('1e-12')*(1+abs(g0)+abs(h*step)))/l
                    near(local['proposal'],proposal);near(local['proposal_bound'],bound)
                    if abs(proposal)>1/l+D('1e-12'):reason='fallback_outside_optimizer_ball'
                    elif bound>gamma:reason='fallback_bound_exceeds_gamma'
                    else:reason='accepted'
                    if abs(bound-gamma)<=D('1e-10'):near_threshold.append(i)
                if i not in near_threshold:assert local['candidate_state']==reason,(i,local['candidate_state'],reason)
                selected=proposal if local['candidate_state']=='accepted' else source
                near(local['candidate'],selected);near(r['means']['candidate'],selected)
                if local['candidate_state']=='accepted':assert bound<=gamma+D('1e-10')
                step=D(r['means']['candidate'])-w
                returned_bound=(abs(g0+h*step)+M*step**2/2+D('1e-12')*(1+abs(g0)+abs(h*step)))/l
                near(local['returned_bound'],returned_bound)
                assert abs(D(r['means']['candidate'])-retained)<=D(local['returned_bound'])+D('1e-10')
                s=D(r['means']['source']);s_q=decimal_sigmoid(s)
                twice=s-(s_q+l*s-D(k-j)/(n-m))/(s_q*(1-s_q)+l)
                near(r['means']['two_newton'],twice)
            near(r['means']['exact_summary'],retained)
            for policy in POLICIES:
                error=abs(D(r['means'][policy])-retained)
                near(r['center_errors'][policy],error)
                assert error<=gamma+D('1e-10')
                comparisons.add((r['means'][policy],local['sigma']))
                # Independently reproduce the omitted normal-tail upper bound.
                mu=r['means'][policy];s=local['sigma']
                bound=(math.log(2)+abs(mu))*math.erfc(10/math.sqrt(2))+2*s*math.exp(-50)/math.sqrt(2*math.pi) if s else 0.0
                assert abs(r['omitted_tail_bounds'][policy]-bound)<=1e-30
    refs={};max_quadrature_error=0.0
    for number,(mu,sigma) in enumerate(sorted(comparisons),1):
        refs[(mu,sigma)]=expectation(mu,sigma)
        if number%100==0:print(json.dumps({'whole_line_reference_pairs_checked':number,'total_pairs':len(comparisons)}),file=sys.stderr,flush=True)
    for r in rows:
        for policy in POLICIES:
            ref=refs[(r['means'][policy],r['local']['sigma'])]
            error=abs(r['noise_expected_softplus'][policy]-ref)
            assert error<=2e-9+r['omitted_tail_bounds'][policy],(r['id'],policy,error)
            max_quadrature_error=max(max_quadrature_error,error)
    groups=json.loads((out/'populations.json').read_text())
    grid=[(n,lam,m,p) for n,lam in product((16,64),(.125,.5,2.0)) for m in (0,n//8,n//4)
          for p in (Fraction(1,10),Fraction(1,4),Fraction(1,2),Fraction(3,4),Fraction(9,10))]
    assert len(groups)==len(grid)==90
    for population,(n,lam,m,p) in zip(groups,grid):
        assert (population['n'],population['lambda'],population['m'],population['p_numerator'],population['p_denominator'])==(n,lam,m,p.numerator,p.denominator)
        group=[r for r in rows if (r['n'],r['lambda'],r['m'])==(n,lam,m)]
        by_count={k:[r for r in group if r['k']==k] for k in range(n+1)}
        weights=[Fraction(math.comb(n,k))*p**k*(1-p)**(n-k) for k in range(n+1)];assert sum(weights)==1
        entropy=-float(p)*math.log(float(p))-(1-float(p))*math.log1p(-float(p))
        assert abs(population['bernoulli_entropy']-entropy)<1e-14
        for policy in POLICIES:
            stored_weighted=[];reference_weighted=[];choices=[]
            for k,weight in enumerate(weights):
                best=max(by_count[k],key=lambda r:(r['noise_expected_softplus'][policy]-float(p)*r['means'][policy],-r['j']))
                choices.append(best['j']);stored_weighted.append(float(weight)*(best['noise_expected_softplus'][policy]-float(p)*best['means'][policy]))
                worst=max(refs[(r['means'][policy],r['local']['sigma'])]-float(p)*r['means'][policy] for r in by_count[k])
                reference_weighted.append(float(weight)*worst)
            assert population['worst_delete_j_by_original_k'][policy]==choices
            value=population['expected_population_loss'][policy]
            assert abs(value-math.fsum(stored_weighted))<1e-12
            assert abs(value-math.fsum(reference_weighted))<=2e-9
            assert abs(population['expected_population_excess'][policy]-(value-entropy))<1e-12
        clean=math.fsum(float(weights[k])*(math.log1p(math.exp(by_count[k][0]['training_artifact']['w']))-float(p)*by_count[k][0]['training_artifact']['w']) for k in range(n+1))
        assert abs(clean-population['clean_original_model_loss'])<1e-12
    summary=json.loads((out/'summary.json').read_text());assert summary['cases']==4614 and summary['public_configurations']==18 and summary['population_groups']==90
    assert summary['candidate_vs_source']==paired(rows,'candidate','source')
    assert summary['candidate_vs_two_newton']==paired(rows,'candidate','two_newton')
    assert summary['candidate_vs_exact_summary']==paired(rows,'candidate','exact_summary')
    assert summary['guard_states']==dict(Counter(r['local']['candidate_state'] for r in rows))
    assert summary['bound_violations']==summary['center_gamma_violations']==0
    assert summary['maximum_omitted_tail_bound']==max(b for r in rows for b in r['omitted_tail_bounds'].values())
    assert summary['candidate_worst_population_loss_lower_than_source_groups']==sum(r['expected_population_loss']['candidate']<r['expected_population_loss']['source']-1e-10 for r in groups)
    assert summary['candidate_worst_population_loss_higher_than_source_groups']==sum(r['expected_population_loss']['candidate']>r['expected_population_loss']['source']+1e-10 for r in groups)
    print(json.dumps({'state':'passed','cases':4614,'population_groups':90,'whole_line_reference_pairs':len(comparisons),
                      'maximum_quadrature_disagreement':max_quadrature_error,'maximum_training_root_error':str(maximum_root_error),
                      'guard_threshold_near_cases':near_threshold,'all_means_use_same_public_noise_scale':True},indent=2))

if __name__=='__main__':main()
