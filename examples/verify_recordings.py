"""Evaluate interference suppression in user-supplied MAT recordings; never distribute recordings."""
import argparse,csv
from pathlib import Path
import numpy as np
from scipy.io import loadmat
from noise_canceller import APNCConfig,cancel_ecg

def load_ecg(path):
    z=loadmat(path)["ekg"][0,0]
    return np.asarray(z["signal"],dtype=float).ravel(),float(np.asarray(z["fvz"]).item())

def evaluate(paths,out,nominal=50):
    rows=[]
    for path in paths:
        x,fs=load_ecg(path)
        scale=max(float(np.quantile(np.abs(x),.99)),1e-9)
        x=x/scale
        t=np.arange(len(x))/fs
        for f in (50.,49.):
            noise=.2*np.sin(2*np.pi*f*t+.4)
            observed=x+noise
            try:
                r=cancel_ecg(observed,APNCConfig(fs=fs,nominal_hz=nominal,mu=.002,beta=1e-6))
                k=int(2*fs)
                pre=float(np.sqrt(np.mean(noise[k:]**2)))
                post=float(np.sqrt(np.mean((r.cleaned[k:]-x[k:])**2)))
                status="ok"
                reduction=float(20*np.log10(pre/post)) if post>0 else float("inf")
                frequency_error=float(np.mean(abs(r.frequency_hz[k:]-f)))
            except FloatingPointError as ex:
                status=str(ex)
                pre=post=reduction=frequency_error=float("nan")
            rows.append(dict(file=Path(path).name,fs_hz=fs,number_of_samples=len(x),
                             added_interference_hz=f,rms_added=pre,rmse_vs_original=post,
                             rmse_reduction_db=reduction,
                             mean_abs_frequency_error_hz=frequency_error,status=status))
    with open(out,"w",newline="",encoding="utf-8") as h:
        w=csv.DictWriter(h,fieldnames=rows[0]);w.writeheader();w.writerows(rows)
    return rows

def main():
    p=argparse.ArgumentParser()
    p.add_argument("mat_files",nargs="+")
    p.add_argument("--out",default="results/real_recordings_metrics.csv")
    args=p.parse_args()
    for row in evaluate(args.mat_files,args.out): print(row)

if __name__=="__main__": main()
