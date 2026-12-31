"""Blade-element momentum model with Prandtl losses. SI units, angles in degrees."""

import numpy as np

NU, RHO = 1.48e-5, 1.2


def solve(geometry, polars, rpm, speed, blades=3, rho=RHO, steps=34):
    """Thrust, torque and radial loads. geometry holds r, chord, twist, ratio at the element centres."""
    r, dr, chord, twist, ratio = (geometry[k] for k in ('r', 'dr', 'chord', 'twist', 'ratio'))
    rpm, speed = np.broadcast_arrays(np.atleast_1d(rpm).astype(float), np.atleast_1d(speed).astype(float))
    omega = rpm[:, None]*np.pi/30
    v = speed[:, None]
    tip, hub = geometry['tip'], geometry['hub']
    lo, hi = np.full((len(rpm), len(r)), -.35), np.full((len(rpm), len(r)), 1.45)

    def state(phi):
        s, c = np.sin(phi), np.cos(phi)
        side = np.maximum(np.abs(s), 1e-6)
        loss = (2/np.pi)**2*np.arccos(np.exp(-blades/2*(tip-r)/(r*side)))*np.arccos(np.exp(-blades/2*(r-hub)/(hub*side)))
        loss = np.maximum(loss, 1e-3)
        # Resultant speed from the tangential balance, without swirl singularities.
        alpha = twist-np.degrees(phi)
        w = np.maximum(omega*r*c+v*s, .05*omega*r)
        for _ in range(2):
            cl, cd = polars(ratio, w*chord/NU, alpha)
            ct = cl*s+cd*c
            swirl = blades*chord*w*w*ct/(8*np.pi*r*np.maximum(loss*w*side, 1e-6))
            swirl = np.minimum(swirl, .5*omega*r)
            w = np.maximum((omega*r-swirl)*c+(v+0)*s, .05*omega*r)
        cn = cl*c-cd*s
        axial = w*s
        induced = axial-v
        # Positive means that the momentum side takes less load than the blade.
        load = blades*chord*w*w*cn/(8*np.pi*r*loss)
        return load-np.maximum(np.abs(axial), 0)*induced, w, cn, ct

    for _ in range(steps):
        mid = .5*(lo+hi)
        f = state(mid)[0]
        lo, hi = np.where(f > 0, mid, lo), np.where(f > 0, hi, mid)
    _, w, cn, ct = state(.5*(lo+hi))
    q = .5*rho*w*w*chord
    lift, drag = q*cn, q*ct
    return dict(thrust=blades*(lift*dr).sum(1), torque=blades*(drag*r*dr).sum(1), lift=lift, drag=drag,
                angle=twist-np.degrees(.5*(lo+hi)), speed=w)
