"""Access-bounded local center updates for the frozen scalar logistic family."""
from functools import lru_cache
import math

M = 1/(6*math.sqrt(3))
EPSILON, DELTA = 1.0, 0.01


def sigmoid(w):
    if w >= 0:
        t = math.exp(-w)
        return 1/(1+t)
    t = math.exp(w)
    return t/(1+t)


def derivatives(w, positive_fraction, lam):
    q = sigmoid(w)
    h = q*(1-q)
    return q-positive_fraction+lam*w, h+lam, h*(1-2*q)


@lru_cache(maxsize=None)
def optimum(positive_count, count, lam):
    lo, hi = -1/lam, 1/lam
    p = positive_count/count
    for _ in range(200):
        mid = (lo+hi)/2
        if mid == lo or mid == hi:
            break
        if sigmoid(mid)+lam*mid > p:
            hi = mid
        else:
            lo = mid
    return (lo+hi)/2


def train(positive_count, count, lam):
    w = optimum(positive_count, count, lam)
    residual, h, t = derivatives(w, positive_count/count, lam)
    return {'n':count,'w':w,'hessian':h,'third':t,'gradient_residual':residual}


def local_centers(artifact, removed, removed_positives, lam):
    """No original positive count or retained labels are accepted by this API."""
    assert set(artifact) == {'n','w','hessian','third','gradient_residual'}
    n, w = artifact['n'], artifact['w']
    assert 0 <= removed_positives <= removed < n
    gamma = 2*M*removed**2*4/(lam**3*n**2)
    sigma = gamma*math.sqrt(2*math.log(1.25/DELTA))/EPSILON
    if removed == 0:
        return {'source':w,'candidate':w,'gamma':0.0,'sigma':0.0,'candidate_state':'unchanged_no_deletion',
                'proposal':w,'proposal_bound':0.0,'returned_bound':0.0,'retained_gradient_at_original':artifact['gradient_residual'],
                'retained_hessian_at_original':artifact['hessian'],'halley_denominator':2*artifact['hessian']**2}
    deleted_gradient = removed*(sigmoid(w)+lam*w)-removed_positives
    h0 = (n*artifact['hessian']-removed*artifact['hessian'])/(n-removed)
    t0 = (n*artifact['third']-removed*artifact['third'])/(n-removed)
    source_h = deleted_gradient/((n-removed)*h0)
    source = w+source_h
    g0 = (n*artifact['gradient_residual']-deleted_gradient)/(n-removed)

    def bound(h):
        eta = 1e-12*(1+abs(g0)+abs(h0*h))
        return (abs(g0+h0*h)+M*h*h/2+eta)/lam

    denominator = 2*h0*h0-g0*t0
    proposal, proposal_bound, state = None, None, 'fallback_nonpositive_denominator'
    if math.isfinite(denominator) and denominator > 0:
        h = -2*g0*h0/denominator
        if not math.isfinite(h):
            state = 'fallback_nonfinite_proposal'
        else:
            proposal = w+h
            proposal_bound = bound(h)
            if abs(proposal) > 1/lam+1e-12:
                state = 'fallback_outside_optimizer_ball'
            elif proposal_bound > gamma:
                state = 'fallback_bound_exceeds_gamma'
            else:
                state = 'accepted'
    candidate = proposal if state == 'accepted' else source
    return {'source':source,'candidate':candidate,'gamma':gamma,'sigma':sigma,'candidate_state':state,
            'proposal':proposal,'proposal_bound':proposal_bound,'returned_bound':bound(candidate-w),
            'retained_gradient_at_original':g0,'retained_hessian_at_original':h0,'halley_denominator':denominator}


def two_newton(source, retained_positives, retained_count, lam):
    g,h,_ = derivatives(source, retained_positives/retained_count, lam)
    return source-g/h
