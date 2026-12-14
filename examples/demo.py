"""Reproducible demonstration with fully synthetic ECG-like waveforms."""
import argparse
import csv
from pathlib import Path
import numpy as np
from noise_canceller import APNCConfig, cancel_ecg

def synthetic_ecg(t,heart_rate=70):
    """Illustrative P/QRS/T Gaussian-beat model; not a physiological simulator."""
    period=60.0/heart_rate
    ph=(t%period)/period
    d=lambda center,width,amp:amp*np.exp(-0.5*((ph-center)/width)**2)
    return d(.20,.045,.12)+d(.39,.014,-.15)+d(.42,.010,1.0)+d(.445,.014,-.23)+d(.66,.09,.3)

def generate(fs=500.0,duration=10.0,noise_hz=50.0,amp=.2):
    t=np.arange(int(fs*duration))/fs
    clean=synthetic_ecg(t)
    noisy=clean+amp*np.sin(2*np.pi*noise_hz*t+.2)
    return t,clean,noisy

def main():
    p=argparse.ArgumentParser()
    p.add_argument("--out",default="results/demo.csv")
    p.add_argument("--fs",type=float,default=500.)
    p.add_argument("--duration",type=float,default=10.)
    p.add_argument("--noise-hz",type=float,default=50.)
    p.add_argument("--mu",type=float,default=.002)
    p.add_argument("--beta",type=float,default=1e-6)
    a=p.parse_args()
    t,clean,noisy=generate(a.fs,a.duration,a.noise_hz)
    result=cancel_ecg(noisy,APNCConfig(fs=a.fs,mu=a.mu,beta=a.beta))
    path=Path(a.out);path.parent.mkdir(parents=True,exist_ok=True)
    with path.open("w",newline="",encoding="utf-8") as file:
        w=csv.writer(file)
        w.writerow(["time_s","clean_reference","ecg_with_noise",
                    "filtered_ecg","estimated_noise","estimated_hz"])
        w.writerows(zip(t,clean,noisy,result.cleaned,result.estimated_interference,
                        result.frequency_hz))
    n0=int(2*a.fs)
    raw=float(np.sqrt(np.mean((noisy[n0:]-clean[n0:])**2)))
    after=float(np.sqrt(np.mean((result.cleaned[n0:]-clean[n0:])**2)))
    print(f"RMSE injected {raw:.6g}, after {after:.6g} arbitrary units; file {path}")
if __name__=="__main__": main()
