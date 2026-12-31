"""Section family of the S1-H1 propeller and its low-Reynolds polars from NeuralFoil."""

import numpy as np
from kit import RECORDS

CAMBER, PEAK = .050, .42
THICKNESS = np.array([.06, .08, .11, .15, .21, .30])
REYNOLDS = np.array([6e3, 1.2e4, 2.5e4, 4.5e4, 7e4, 1.1e5, 1.8e5])
ALPHA = np.arange(-14, 21.)
TABLE = RECORDS/'polars.npz'


def surface(ratio, n=41):
    """Unit-chord coordinates, trailing edge to nose along the top and back underneath."""
    u = .5-.5*np.cos(np.linspace(0, np.pi, n))
    half = 5*ratio*(.2969*np.sqrt(u)-.1260*u-.3516*u**2+.2843*u**3-.1015*u**4)
    half += .0045*u
    ahead = u < PEAK
    line = np.where(ahead, CAMBER/PEAK**2*(2*PEAK*u-u*u),
                    CAMBER/(1-PEAK)**2*(1-2*PEAK+2*PEAK*u-u*u))
    slope = np.where(ahead, 2*CAMBER/PEAK**2*(PEAK-u), 2*CAMBER/(1-PEAK)**2*(PEAK-u))
    angle = np.arctan(slope)
    top = np.stack([u-half*np.sin(angle), line+half*np.cos(angle)], 1)
    low = np.stack([u+half*np.sin(angle), line-half*np.cos(angle)], 1)
    return np.vstack([top[::-1], low[1:]])


def build():
    import neuralfoil
    cl = np.zeros((len(THICKNESS), len(REYNOLDS), len(ALPHA)))
    cd = cl.copy()
    trust = cl.copy()
    for i, ratio in enumerate(THICKNESS):
        for j, re in enumerate(REYNOLDS):
            r = neuralfoil.get_aero_from_coordinates(surface(ratio), ALPHA, re, n_crit=7, model_size='xlarge')
            cl[i, j], cd[i, j], trust[i, j] = r['CL'], r['CD'], r['analysis_confidence']
    np.savez_compressed(TABLE, cl=cl.round(5), cd=cd.round(5), trust=trust.round(3))


class Polars:
    def __init__(self):
        with np.load(TABLE) as f:
            self.cl, self.cd, self.trust = f['cl'], f['cd'], f['trust']

    def __call__(self, ratio, re, alpha):
        """Trilinear lookup, blended to a flat plate past the tabulated range."""
        def index(grid, value):
            value = np.clip(value, grid[0], grid[-1])
            k = np.clip(np.searchsorted(grid, value)-1, 0, len(grid)-2)
            return k, (value-grid[k])/(grid[k+1]-grid[k])
        a, b, c = np.broadcast_arrays(ratio, re, alpha)
        (i, x), (j, y), (k, z) = index(THICKNESS, a), index(np.log(REYNOLDS), np.log(np.maximum(b, 1))), index(ALPHA, c)
        out = []
        for table in (self.cl, self.cd):
            value = 0
            for di, wi in ((0, 1-x), (1, x)):
                for dj, wj in ((0, 1-y), (1, y)):
                    for dk, wk in ((0, 1-z), (1, z)):
                        value = value+wi*wj*wk*table[i+di, j+dj, k+dk]
            out.append(value)
        excess = np.clip((np.abs(c-3)-11)/8, 0, 1)
        s, t = np.sin(np.radians(c)), np.cos(np.radians(c))
        return out[0]*(1-excess)+1.8*s*t*excess, out[1]*(1-excess)+(.03+1.8*s*s)*excess


if __name__ == '__main__':
    build()
    p = Polars()
    for re in (2e4, 5e4, 1e5):
        a = np.arange(0, 11, 2.)
        cl, cd = p(.09, re, a)
        print(int(re), cl.round(2), (cl/cd).round(1), p.trust[:, :, 14:24].min().round(2))
