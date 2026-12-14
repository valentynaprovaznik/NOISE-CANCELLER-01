"""Deterministic synthetic ECG-like demonstration and CSV export."""
import argparse
import csv
from pathlib import Path
import numpy as np
from noise_canceller import APNCConfig, cancel_ecg

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("--fs",type=float,default=500)
    parser.add_argument("--duration",type=float,default=10)
    parser.add_argument("--noise-hz",type=float,default=50)
    parser.add_argument("--out",default="results/demo.csv")
    args=parser.parse_args()
    t=np.arange(int(args.fs*args.duration))/args.fs
    phase=np.mod(t,1.0)
    # A model waveform for demonstration only; NOT a real ECG record.
    clean=(.6*np.exp(-((phase-.22)/.018)**2)
           -.12*np.exp(-((phase-.18)/.018)**2)
           +.15*np.exp(-((phase-.5)/.08)**2))
    noise=.2*np.sin(2*np.pi*args.noise_hz*t+.4)
    signal=clean+noise
    result=cancel_ecg(signal,APNCConfig(fs=args.fs))
    path=Path(args.out)
    path.parent.mkdir(parents=True,exist_ok=True)
    with path.open("w",newline="",encoding="utf-8") as fh:
        writer=csv.writer(fh)
        writer.writerow(["time_s","clean_reference","ecg_with_noise",
                         "filtered_ecg","estimated_noise","estimated_hz"])
        writer.writerows(zip(t,clean,signal,result.cleaned,
                             result.estimated_interference,result.frequency_hz))
    rms_before=float(np.sqrt(np.mean((signal-clean)**2)))
    rms_after=float(np.sqrt(np.mean((result.cleaned-clean)**2)))
    improvement=20*np.log10(rms_before/rms_after) if rms_after>0 else np.inf
    print(f"CSV: {path}")
    print(f"RMS error before: {rms_before:.6g}")
    print(f"RMS error after:  {rms_after:.6g}")
    print(f"RMS improvement: {improvement:.2f} dB")

if __name__=="__main__":
    main()
