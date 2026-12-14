import unittest
import numpy as np
from noise_canceller import APNCConfig, cancel_ecg

class TestAPNC(unittest.TestCase):
    def test_constant_tone_is_reduced(self):
        fs=500; t=np.arange(2500)/fs
        x=.2*np.sin(2*np.pi*50*t)
        r=cancel_ecg(x,APNCConfig(fs=fs,mu=.002,beta=1e-9))
        self.assertLess(np.sqrt(np.mean(r.cleaned[1000:]**2)),.04)
    def test_reject_invalid_nyquist(self):
        with self.assertRaises(ValueError):
            cancel_ecg(np.zeros(500),APNCConfig(fs=100))
    def test_shapes(self):
        r=cancel_ecg(np.zeros(100),APNCConfig(fs=500))
        self.assertEqual(len(r.cleaned),100)
        self.assertTrue(np.all(np.isfinite(r.frequency_hz)))
if __name__=="__main__": unittest.main()
