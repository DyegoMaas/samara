"""Search the S1-H1 planform for the least electrical power in hover. Writes records/h1-design.json."""

import json
from multiprocessing import Pool
import numpy as np
from scipy.optimize import differential_evolution
from blade import Blade, Polars, goodman, solve, ENDURANCE, SPIN_MAX
from kit import RECORDS

# The axial inflow is the wing spin times the arm, about 12.5 m/s in hover and 14 at full climb.
HOVER = dict(thrust=1.25, speed=12.5)
LIFTOFF = dict(thrust=3.2, rpm=14500)
CLIMB = dict(thrust=2.3, speed=14.0, rpm=14500)
# Bound on the propeller speed over every completed flight, taken together with SPIN_MAX.
MISSION = 14000
# Hover rpm. Slower blades hover near J=0.9, with no room to throttle down.
SLOWEST, FASTEST = 9500, 11500
BOUNDS = [(8, 13), (10, 18), (10, 20), (9, 18), (6, 14), (4, 9),
          (26, 48), (28, 46), (22, 38), (14, 27), (9, 21), (7, 18),
          (2.2, 4.2), (1.7, 3.4), (1.2, 2.6), (1.0, 2.0), (.9, 1.5), (.8, 1.1)]
KT, RESISTANCE, IDLE = 30/(np.pi*2300), .115, .8


def power(torque, rpm):
    current = torque/KT+IDLE
    return (rpm*np.pi/30*KT+RESISTANCE*current)*current/.94


def trimmed(blade, polars, thrust, speed, n=26, steps=34):
    e = blade.elements(n)
    rpm = np.linspace(6000, 15000, 7)
    t = solve(e, polars, rpm, speed, steps=min(steps, 20))['thrust']
    if t[-1] < thrust or t[0] > thrust:
        return None
    x = np.interp(thrust, t, rpm)
    return x, solve(e, polars, x, speed, steps=steps)


def evaluate(blade, polars, n=26, steps=34):
    hover = trimmed(blade, polars, **HOVER, n=n, steps=steps)
    if not hover:
        return None
    rpm, load = hover
    e = blade.elements(n)
    static = solve(e, polars, LIFTOFF['rpm'], 0., steps=steps)
    climb = solve(e, polars, CLIMB['rpm'], CLIMB['speed'], steps=steps)
    steady, swing = blade.stress(load, rpm)
    steady_peak, swing_peak = blade.stress(static, LIFTOFF['rpm'], SPIN_MAX)
    steady_fast, swing_fast = blade.stress(solve(e, polars, MISSION, HOVER['speed'], steps=steps), MISSION, SPIN_MAX)
    torque = load['torque'][0]
    return dict(rpm=float(rpm), torque=float(torque), watts=float(power(torque, rpm)),
                efficiency=float(HOVER['thrust']*HOVER['speed']/(torque*rpm*np.pi/30)),
                static=float(static['thrust'][0]), static_torque=float(static['torque'][0]), climb=float(climb['thrust'][0]),
                swing=float(swing.max()), fatigue=float(goodman(steady, swing).max()),
                envelope=float(goodman(steady_fast, swing_fast).max()), peak=float((steady_peak+swing_peak).max()))


def cost(x):
    blade = Blade(x[:6], x[6:12], x[12:])
    r = evaluate(blade, POLARS, 15, 16)
    if r is None:
        return 1e3
    mass, inertia = blade.inertia()
    over = lambda value, limit: max(0, value/limit-1)
    chord, twist, thick = map(np.asarray, blade.knots.values())
    ratio = thick/chord
    return (r['watts']+.4*inertia*1e6+60*over(LIFTOFF['thrust'], r['static'])+60*over(CLIMB['thrust'], r['climb'])
            +40*over(r['fatigue'], .72*ENDURANCE)+40*over(r['envelope'], ENDURANCE)+25*over(r['peak'], 19)+30*over(r['rpm'], FASTEST)+60*over(SLOWEST, r['rpm'])
            +30*np.maximum(ratio[2:]-.12, 0).sum()+20*np.maximum(.075-ratio, 0).sum()
            +2*np.maximum(np.diff(twist)[1:], 0).sum())


POLARS = Polars()

if __name__ == '__main__':
    with Pool() as pool:
        best = differential_evolution(cost, BOUNDS, popsize=9, maxiter=45, seed=11, tol=1e-6, polish=False,
                                      updating='deferred', workers=pool.map)
    x = best.x.round(2)
    blade = Blade(x[:6], x[6:12], x[12:])
    result = evaluate(blade, POLARS)
    # The penalty leaves a hair over the limit. Thicken the blade until it is met.
    while result['envelope'] > ENDURANCE:
        x[12:] += .01
        blade = Blade(x[:6], x[6:12], x[12:].round(2))
        result = evaluate(blade, POLARS)
    mass, inertia = blade.inertia()
    data = dict(name='S1-H1', knots=blade.knots, targets=dict(hover=HOVER, liftoff=LIFTOFF, climb=CLIMB),
                predicted=result, mass_g=mass, inertia_kgm2=inertia)
    (RECORDS/'h1-design.json').write_text(json.dumps(data, indent=1)+'\n')
    print(best.fun, best.nfev, json.dumps(data, indent=0))
