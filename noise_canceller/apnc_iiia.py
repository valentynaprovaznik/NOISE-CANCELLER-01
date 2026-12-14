"""Mathematically reconstructed APNC IIIa, with forced sensitivity recurrences.

The sensitivity is a derivative under a common additive perturbation of the
coefficient history, with initial states fixed, rather than a full gradient of
the closed-loop adaptive system. Experimental research only; not clinical.
APNC IIIb 2 is intentionally absent.
"""
from dataclasses import dataclass
import numpy as np


@dataclass(frozen=True)
class APNCConfig:
    fs: float
    nominal_hz: float = 50.0
    mu: float = 0.002
    beta: float = 1e-6
    track_span_hz: float = 3.0
    max_state: float = 1e6

    def validate(self):
        if not (self.fs > 2 * (self.nominal_hz + self.track_span_hz)
                and self.nominal_hz > self.track_span_hz > 0):
            raise ValueError("Sampling frequency must exceed Nyquist")
        if self.mu < 0 or self.beta < 0:
            raise ValueError("mu and beta must be nonnegative")


@dataclass
class APNCResult:
    cleaned: np.ndarray
    estimated_interference: np.ndarray
    frequency_hz: np.ndarray
    error_rms: float
    converged_samples: int


def cancel_ecg(input_signal, config: APNCConfig) -> APNCResult:
    """Process a finite 1D signal. No diagnostic/clinical claims are made.

    A bounded frequency coefficient is a practical implementation extension;
    bounded coefficients alone DO NOT prove time-varying resonator stability.
    """
    config.validate()
    x = np.asarray(input_signal, dtype=float)
    if x.ndim != 1 or x.size < 4 or not np.isfinite(x).all():
        raise ValueError("Input must be finite 1D with >= 4 samples")
    cleaned = np.empty(x.size)
    estimate = np.empty(x.size)
    f_est = np.empty(x.size)
    omega = 2*np.pi*config.nominal_hz/config.fs
    c = 2*np.cos(omega)
    c_min = 2*np.cos(2*np.pi*(config.nominal_hz+config.track_span_hz)/config.fs)
    c_max = 2*np.cos(2*np.pi*(config.nominal_hz-config.track_span_hz)/config.fs)
    yc1,yc2 = np.cos(-omega),np.cos(-2*omega)
    ys1,ys2 = np.sin(-omega),np.sin(-2*omega)
    pc1=pc2=ps1=ps2=0.0
    w0=w1=0.0
    for n in range(x.size):
        yc = c*yc1-yc2
        ys = c*ys1-ys2
        est = w0*yc+w1*ys
        err = x[n]-est
        pc = yc1+c*pc1-pc2
        ps = ys1+c*ps1-ps2
        g = w0*pc+w1*ps
        next_c = float(np.clip(c+2*config.beta*err*g,c_min,c_max))
        next_w0 = w0+2*config.mu*err*yc
        next_w1 = w1+2*config.mu*err*ys
        state = (yc,ys,pc,ps,next_w0,next_w1,next_c)
        if not all(np.isfinite(z) and abs(z) < config.max_state for z in state):
            raise FloatingPointError(f"Unstable state at sample {n}")
        cleaned[n]=err
        estimate[n]=est
        f_est[n]=config.fs/(2*np.pi)*np.arccos(np.clip(next_c/2,-1,1))
        yc2,yc1=yc1,yc
        ys2,ys1=ys1,ys
        pc2,pc1=pc1,pc
        ps2,ps1=ps1,ps
        w0,w1=next_w0,next_w1
        c=next_c
    return APNCResult(cleaned,estimate,f_est,
                      float(np.sqrt(np.mean(cleaned**2))),x.size)
