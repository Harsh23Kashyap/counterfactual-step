"""Independent high-precision whole-line quadrature; never imports the runner."""
from functools import lru_cache
import mpmath as mp

mp.mp.dps = 40


@lru_cache(maxsize=None)
def expectation(mu, sigma):
    a, s = mp.mpf(mu), mp.mpf(sigma)
    if s == 0:
        return float(mp.log1p(mp.exp(a)))
    # Tanh-sinh on the whole real line, independently of the runner's Simpson
    # truncation. Include both zero and the softplus transition as breakpoints.
    points = sorted({mp.mpf(0),-a/s})
    points = [-mp.inf]+points+[mp.inf]
    def integrand(z):
        x = a+s*z
        value = mp.log1p(mp.exp(-abs(x)))+max(x,0)
        return value*mp.exp(-z*z/2)/mp.sqrt(2*mp.pi)
    return float(mp.quad(integrand,points,method='tanh-sinh'))
