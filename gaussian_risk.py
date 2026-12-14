"""Deterministic, tail-bounded numerical Gaussian softplus expectation."""
from functools import lru_cache
import math

TOLERANCE = 5e-11
MAX_DEPTH = 24
NORMALIZER = math.sqrt(2*math.pi)


def softplus(x):
    return max(x,0)+math.log1p(math.exp(-abs(x)))


def tail_bound(mu, sigma):
    return 2*(math.log(2)+abs(mu))*0.5*math.erfc(10/math.sqrt(2))+2*sigma*math.exp(-50)/NORMALIZER


def adaptive_simpson(function, left, right, tolerance, depth):
    mid = (left+right)/2
    fa, fm, fb = function(left), function(mid), function(right)
    whole = (right-left)*(fa+4*fm+fb)/6

    def recurse(a,b,f_a,f_m,f_b,previous,tol,remaining):
        m = (a+b)/2
        lm, rm = (a+m)/2, (m+b)/2
        fl, fr = function(lm), function(rm)
        lpart = (m-a)*(f_a+4*fl+f_m)/6
        rpart = (b-m)*(f_m+4*fr+f_b)/6
        change = lpart+rpart-previous
        if abs(change) <= 15*tol:
            return lpart+rpart+change/15
        if remaining == 0:
            raise ArithmeticError('Gaussian quadrature depth exhausted before tolerance')
        return recurse(a,m,f_a,fl,f_m,lpart,tol/2,remaining-1)+recurse(m,b,f_m,fr,f_b,rpart,tol/2,remaining-1)

    return recurse(left,right,fa,fm,fb,whole,tolerance,depth)


@lru_cache(maxsize=None)
def _positive_expectation(mu, sigma):
    if sigma == 0:
        return softplus(mu)
    def integrand(z):
        return softplus(mu+sigma*z)*math.exp(-z*z/2)/NORMALIZER
    points = [-10.0,10.0]
    crossing = -mu/sigma
    if -10 < crossing < 10:
        points.insert(1,crossing)
    return math.fsum(adaptive_simpson(integrand,a,b,TOLERANCE/(len(points)-1),MAX_DEPTH) for a,b in zip(points,points[1:]))


def expected_softplus(mu, sigma):
    assert math.isfinite(mu) and math.isfinite(sigma) and sigma >= 0
    return _positive_expectation(abs(mu),sigma)+min(mu,0)
