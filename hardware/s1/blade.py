"""S1-H1: planform, mass and first-order stress of the project's own three-blade propeller."""

import numpy as np
from scipy.interpolate import PchipInterpolator
from foil import Polars, surface
from bemt import solve

BLADES, RADIUS, HUB = 3, 63.5, 6.35
# Laser-sintered PA12. The endurance limit is a screening value, not a certified allowable.
DENSITY, MODULUS = 1010., 1.7e9
ENDURANCE, STRENGTH = 9.0, 48.0
KNOTS = np.array([8, 14, 24, 38, 52, 61.])
# Airframe spin in rad/s: steady hover, and the envelope of the simulated missions.
SPIN, SPIN_MAX = 48., 53.


def section_properties(ratio):
    """Area and bending modulus per chord·t and chord·t² at one thickness ratio, from the real contour."""
    xy = surface(ratio, 101)
    x, y = xy.T
    cross = x*np.roll(y, -1)-np.roll(x, -1)*y
    area = .5*cross.sum()
    yc = ((y+np.roll(y, -1))*cross).sum()/6/area
    inertia = ((y*y+y*np.roll(y, -1)+np.roll(y, -1)**2)*cross).sum()/12-area*yc*yc
    return abs(area)/ratio, abs(inertia)/max(y.max()-yc, yc-y.min())/ratio**2


RATIOS = np.linspace(.05, .40, 36)
AREAS, MODULI = np.array([section_properties(t) for t in RATIOS]).T


def area(e):
    return np.interp(e['ratio'], RATIOS, AREAS)*e['chord']*e['thickness']


def goodman(steady, swing):
    """Fully reversed stress with the same damage, in MPa."""
    return swing/np.maximum(1-steady/STRENGTH, .05)


class Blade:
    def __init__(self, chord, twist, thickness, tip_sweep=6.):
        self.knots = dict(chord=list(chord), twist=list(twist), thickness=list(thickness))
        curve = {k: PchipInterpolator(KNOTS, v, extrapolate=True) for k, v in self.knots.items()}
        self.curve = curve
        self.sweep = tip_sweep

    def at(self, r):
        """Chord, twist and thickness with a rounded tip, in mm and degrees."""
        r = np.asarray(r, float)
        fade = np.sqrt(np.clip(1-(np.clip(r-(RADIUS-5), 0, 5)/5.15)**2, 0, 1))
        chord = self.curve['chord'](np.minimum(r, 61))*fade
        return chord, self.curve['twist'](np.minimum(r, RADIUS)), np.maximum(self.curve['thickness'](np.minimum(r, 61))*fade, .10)

    def elements(self, n=26):
        edge = np.linspace(HUB+.6, RADIUS-.1, n+1)
        r = .5*(edge[1:]+edge[:-1])
        chord, twist, thick = self.at(r)
        return dict(r=r*1e-3, dr=np.diff(edge)*1e-3, chord=chord*1e-3, twist=twist, ratio=thick/chord,
                    thickness=thick*1e-3, tip=RADIUS*1e-3, hub=HUB*1e-3)

    def inertia(self):
        """Mass in g and polar inertia in kg m² of blades and hub."""
        e = self.elements(60)
        dm = DENSITY*area(e)*e['dr']
        hub = DENSITY*np.pi*((HUB*1e-3)**2-.0025**2)*.006858
        return 1e3*(BLADES*dm.sum()+hub), BLADES*(dm*e['r']**2).sum()+.5*hub*((HUB*1e-3)**2+.0025**2)

    def stress(self, load, rpm, spin=SPIN):
        """Steady and alternating root-to-tip stress in MPa for one element solution."""
        e = self.elements(len(load['lift'][0]))
        r, omega = e['r'], rpm*np.pi/30
        dm = DENSITY*area(e)*e['dr']
        c, s = np.cos(np.radians(e['twist'])), np.sin(np.radians(e['twist']))
        modulus = np.interp(e['ratio'], RATIOS, MODULI)*e['chord']*e['thickness']**2
        steady, swing = [], []
        for i in range(len(r)):
            arm = np.maximum(r[i:]-r[i], 0)
            flap = (load['lift'][0][i:]*e['dr'][i:]*arm).sum()
            lag = (load['drag'][0][i:]*e['dr'][i:]*arm).sum()
            pull = (dm[i:]*r[i:]).sum()*omega**2/area(e)[i]
            steady.append(pull+(flap*c[i]+lag*s[i])/modulus[i])
            swing.append(2*omega*spin*(dm[i:]*r[i:]*arm).sum()*c[i]/modulus[i])
        return np.array(steady)/1e6, np.array(swing)/1e6
