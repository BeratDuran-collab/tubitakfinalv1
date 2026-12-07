"""Test için sentetik EKG üretici (uygulamadaki test sinyaliyle aynı morfoloji)."""
import numpy as np

def beat(phase):
    return (0.15*np.exp(-((phase-.18)/.035)**2) - .22*np.exp(-((phase-.28)/.012)**2)
            + 1.35*np.exp(-((phase-.30)/.015)**2) - .30*np.exp(-((phase-.32)/.012)**2)
            + .32*np.exp(-((phase-.52)/.055)**2))

def synth_ecg(bpm=72, seconds=70, fs=100, rr_sd_ms=30, noise=0.03, wander=0.15, seed=1, invert=False):
    rng = np.random.default_rng(seed)
    mean_rr = 60.0 / bpm
    t_beats, t = [], 0.0
    while t < seconds + 2:
        t_beats.append(t)
        t += max(0.35, rng.normal(mean_rr, rr_sd_ms / 1000.0))
    t_beats = np.asarray(t_beats)
    ts = np.arange(0, seconds, 1 / fs)
    sig = np.zeros_like(ts)
    for i in range(len(t_beats) - 1):
        a, b = t_beats[i], t_beats[i + 1]
        m = (ts >= a) & (ts < b)
        sig[m] = beat((ts[m] - a) / (b - a))
    sig += wander * np.sin(2 * np.pi * 0.25 * ts) + rng.normal(0, noise, ts.size)
    sig = 2048 + 700 * sig
    if invert:
        sig = 4096 - sig
    return np.clip(sig, 5, 4090), np.diff(t_beats) * 1000
