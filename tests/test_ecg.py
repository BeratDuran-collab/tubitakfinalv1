import sys; sys.path.insert(0,'.'); sys.path.insert(0,'tests')
import numpy as np
from synth import synth_ecg
from ecg_processing import analyze_ecg_signal
bad=0
for bpm in (50,60,72,90,110,130,150):
    for fs in (100,250):
        for inv in (False,True):
            s,rr = synth_ecg(bpm=bpm, fs=fs, invert=inv, seed=bpm)
            r = analyze_ecg_signal(s, fs)
            exp_bpm = 60000/np.mean(rr[:int(len(rr)*0.95)])
            ok = r["is_valid"] and abs(r["bpm"]-bpm)<3
            if not ok: bad+=1
            print(bpm,fs,inv, r["is_valid"], r["bpm"], r["sdnn_ms"], r["rmssd_ms"], r["hrv_valid"], r["artifact_ratio"], "OK" if ok else "FAIL")
print("bad",bad)
