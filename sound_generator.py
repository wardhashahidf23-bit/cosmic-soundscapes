"""
Cosmic Soundscapes sonification engine.

Planetary reference values are approximate and based on NASA's
Planetary Fact Sheet. Atmospheric mixture values are rounded,
representative values compiled from NASA planetary science pages;
they are not all contained in the Fact Sheet itself.

White dwarf and black hole parameters are clearly marked illustrative
class examples, not measurements of one named object.

The mappings from science to sound are artistic sonification choices,
not physical recordings or literal sounds from space.
"""
import math
import numpy as np
from scipy.signal import butter, sosfilt

SAMPLE_RATE = 44100
DURATION = 32

OBJECTS = {
    "Mercury": {
        "kind": "planet", "composition": {"sodium": .97, "helium": .03},
        "pressure_pa": 1e-9, "temperature_k": 440, "rotation_h": 1407.6,
        "magnetic_t": 3e-7, "magnetic_label": "Weak global magnetic field",
        "pressure_label": "Extremely tenuous exosphere; pressure is an approximate near-surface proxy"
    },
    "Venus": {
        "kind": "planet", "composition": {"carbon dioxide": .965, "nitrogen": .035},
        "pressure_pa": 9.2e6, "temperature_k": 737, "rotation_h": -5832.5,
        "magnetic_t": None, "magnetic_label": "No global intrinsic magnetic field",
        "pressure_label": "Surface pressure"
    },
    "Earth": {
        "kind": "planet", "composition": {"nitrogen": .7808, "oxygen": .2095, "argon": .0093, "carbon dioxide": .0004},
        "pressure_pa": 101325, "temperature_k": 288, "rotation_h": 23.934,
        "magnetic_t": 3.12e-5, "magnetic_label": "Global magnetic field",
        "pressure_label": "Mean sea-level surface pressure"
    },
    "Mars": {
        "kind": "planet", "composition": {"carbon dioxide": .953, "nitrogen": .027, "argon": .016},
        "pressure_pa": 610, "temperature_k": 210, "rotation_h": 24.623,
        "magnetic_t": None, "magnetic_label": "No global intrinsic magnetic field; local crustal fields exist",
        "pressure_label": "Approximate mean surface pressure"
    },
    "Jupiter": {
        "kind": "planet", "composition": {"hydrogen": .90, "helium": .10},
        "pressure_pa": None, "temperature_k": 165, "rotation_h": 9.925,
        "magnetic_t": 4.3e-4, "magnetic_label": "Strong global magnetic field",
        "pressure_label": "No solid surface; pressure not shown as a surface value"
    },
    "Saturn": {
        "kind": "planet", "composition": {"hydrogen": .96, "helium": .04},
        "pressure_pa": None, "temperature_k": 134, "rotation_h": 10.7,
        "magnetic_t": 2.1e-5, "magnetic_label": "Global magnetic field",
        "pressure_label": "No solid surface; pressure not shown as a surface value"
    },
    "Uranus": {
        "kind": "planet", "composition": {"hydrogen": .83, "helium": .15, "methane": .02},
        "pressure_pa": None, "temperature_k": 76, "rotation_h": -17.2,
        "magnetic_t": 2.3e-5, "magnetic_label": "Tilted and offset magnetic field",
        "pressure_label": "No solid surface; pressure not shown as a surface value"
    },
    "Neptune": {
        "kind": "planet", "composition": {"hydrogen": .80, "helium": .19, "methane": .01},
        "pressure_pa": None, "temperature_k": 72, "rotation_h": 16.1,
        "magnetic_t": 1.4e-5, "magnetic_label": "Tilted and offset magnetic field",
        "pressure_label": "No solid surface; pressure not shown as a surface value"
    },
    "White dwarf": {
        "kind": "white_dwarf", "mass_solar": .6, "radius_solar": .012,
        "temperature_k": 10000, "rotation_h": 1.0, "magnetic_t": .01,
        "note": "Illustrative white dwarf parameters. Real white dwarfs vary widely."
    },
    "Black hole": {
        "kind": "black_hole", "mass_solar": 10, "spin": .5,
        "disk_temperature_k": 1e7, "accretion_rate_index": .5, "jet_activity_index": .7,
        "note": "Illustrative black-hole environment. Disk and jet indices are model controls, not universal measured properties."
    }
}

def _log_norm(value, low, high):
    value = max(float(value), low)
    return float(np.clip((math.log10(value)-math.log10(low))/(math.log10(high)-math.log10(low)), 0, 1))

def display_data():
    result = {}
    for name, d in OBJECTS.items():
        if d["kind"] == "planet":
            comp = ", ".join(f"{k}: {v*100:.2f}%" for k,v in d["composition"].items())
            result[name] = {
                "kind": "Planet",
                "characteristics": [
                    ["Atmospheric composition", comp],
                    ["Atmospheric pressure", (f'{d["pressure_pa"]:,.3g} Pa' if d["pressure_pa"] is not None else "Not applicable as a surface value")],
                    ["Temperature", f'{d["temperature_k"]} K'],
                    ["Rotation period", f'{d["rotation_h"]} hours'],
                    ["Magnetic field", d["magnetic_label"] + (f' ({d["magnetic_t"]:.3g} T)' if d["magnetic_t"] is not None else "")]
                ],
                "note": d["pressure_label"] + ". Rotation sign indicates retrograde rotation where applicable."
            }
        elif d["kind"] == "white_dwarf":
            result[name] = {
                "kind": "White dwarf",
                "characteristics": [
                    ["Mass", f'{d["mass_solar"]} solar masses'],
                    ["Radius", f'{d["radius_solar"]} solar radii'],
                    ["Surface temperature", f'{d["temperature_k"]:,} K'],
                    ["Rotation period", f'{d["rotation_h"]} hours (illustrative)'],
                    ["Magnetic field", f'{d["magnetic_t"]} T (illustrative)']
                ], "note": d["note"]
            }
        else:
            result[name] = {
                "kind": "Black hole",
                "characteristics": [
                    ["Mass", f'{d["mass_solar"]} solar masses'],
                    ["Spin", f'{d["spin"]} (dimensionless example)'],
                    ["Accretion disk temperature", f'{d["disk_temperature_k"]:.1e} K (illustrative)'],
                    ["Accretion rate", f'{d["accretion_rate_index"]} relative model index'],
                    ["Jet activity", f'{d["jet_activity_index"]} relative model index']
                ], "note": d["note"] + " A black hole itself has no ordinary atmosphere or solid surface."
            }
    return result

def generate_sound(d, kind):
    n = SAMPLE_RATE * DURATION
    t = np.arange(n, dtype=np.float32) / SAMPLE_RATE
    rng = np.random.default_rng()
    if kind == "planet":
        comp = d["composition"]
        dark = comp.get("carbon dioxide", 0) + .5*comp.get("methane", 0)
        airy = comp.get("hydrogen", 0) + comp.get("helium", 0)
        neutral = comp.get("nitrogen", 0) + comp.get("oxygen", 0) + comp.get("argon", 0)
        # For Mercury's exosphere, sodium is represented as a distinct bright/airy component.
        airy += comp.get("sodium", 0) * .45
        total = max(dark+airy+neutral, 1e-8)
        dark, airy, neutral = dark/total, airy/total, neutral/total
        noise = rng.normal(0, 1, n).astype(np.float32)
        low = butter(3, 550, btype="lowpass", fs=SAMPLE_RATE, output="sos")
        high = butter(2, 1800, btype="highpass", fs=SAMPLE_RATE, output="sos")
        texture = dark*sosfilt(low, noise) + airy*sosfilt(high, noise) + neutral*noise
        # Pressure controls spectral density. Unknown giant-planet surface pressure is neutral.
        p = .45 if d["pressure_pa"] is None else _log_norm(d["pressure_pa"], 1e-9, 1e7)
        cutoff = 350 + (1-p)*6200
        filt = butter(3, cutoff, btype="lowpass", fs=SAMPLE_RATE, output="sos")
        pressure_layer = sosfilt(filt, texture) * (.045 + .13*p)
        temp = _log_norm(d["temperature_k"], 50, 1000)
        temp_layer = np.sin(2*np.pi*(38+125*temp)*t + .25*np.sin(2*np.pi*.035*t))*.17
        # Compress planetary rotation periods into audible modulation rates.
        rot = abs(d["rotation_h"])
        pulse_hz = np.clip(.045 + 1.2/max(rot, .1), .045, .35)
        pulse = .68 + .32*np.sin(2*np.pi*pulse_hz*t)
        magnetic = .04 if d["magnetic_t"] is None else _log_norm(d["magnetic_t"], 1e-7, 1e-3)
        mf = 90 + 420*magnetic
        magnetic_layer = (np.sin(2*np.pi*mf*t) + .3*np.sin(2*np.pi*mf*2.01*t))*(.025+.10*magnetic)
        audio = pressure_layer + pulse*(pressure_layer+temp_layer)*.35 + temp_layer + magnetic_layer
    elif kind == "white_dwarf":
        mass = np.clip((d["mass_solar"]-.3)/1.0, 0, 1)
        radius = _log_norm(d["radius_solar"], .005, .03)
        temp = _log_norm(d["temperature_k"], 3000, 100000)
        rot = max(d["rotation_h"], .01)
        mag = _log_norm(d["magnetic_t"], 1e-5, 1e9)
        audio = (.24*np.sin(2*np.pi*(92-42*mass)*t)
                 + .10*np.sin(2*np.pi*(170+380*(1-radius))*t)
                 + .18*np.sin(2*np.pi*(180+620*temp)*t)
                 + .12*(.5+.5*np.sin(2*np.pi*np.clip(.05+1/rot,.05,1)*t))
                 + (.03+.14*mag)*np.sin(2*np.pi*(280+500*mag)*t))
    else:
        mass = _log_norm(d["mass_solar"], 3, 1e9)
        spin = np.clip(d["spin"], 0, .998)
        disk = _log_norm(d["disk_temperature_k"], 1e4, 1e8)
        acc = np.clip(d["accretion_rate_index"], 0, 1)
        jet = np.clip(d["jet_activity_index"], 0, 1)
        noise = rng.normal(0,1,n).astype(np.float32)
        nf = butter(3, 1400, btype="lowpass", fs=SAMPLE_RATE, output="sos")
        acc_layer = sosfilt(nf, noise)*(.02+.15*acc)
        audio = (.23*np.sin(2*np.pi*(108-70*mass)*t)
                 + .13*(.5+.5*np.sin(2*np.pi*(.07+.75*spin)*t))
                 + .19*np.sin(2*np.pi*(110+650*disk)*t)
                 + acc_layer
                 + (.02+.15*jet)*np.sin(2*np.pi*(240+950*jet)*t + .4*np.sin(2*np.pi*.08*t)))
    # Slow movement, fades and safe normalization.
    audio += .025*np.sin(2*np.pi*.022*t)
    fade_n = min(2*SAMPLE_RATE, n//2)
    fade = np.ones(n, dtype=np.float32)
    fade[:fade_n] = np.linspace(0,1,fade_n)
    fade[-fade_n:] = np.linspace(1,0,fade_n)
    audio = np.tanh(audio*1.4)*fade
    peak = np.max(np.abs(audio))
    if peak > 0:
        audio = audio/peak*.78
    return audio.astype(np.float32), SAMPLE_RATE
