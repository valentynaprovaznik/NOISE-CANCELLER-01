"""Independent finite-difference check for common-shift sensitivity."""
import unittest
import numpy as np
class TestSensitivity(unittest.TestCase):
    def test_common_shift_derivative(self):
        fs=500; N=80; c0=2*np.cos(2*np.pi*50/fs)
        coefs=c0+1e-5*np.sin(np.arange(N)*.03)
        omega=2*np.pi*50/fs
        initial=(np.cos(-omega),np.cos(-2*omega))
        def signal(theta):
            a,b=initial; out=[]
            for coeff in coefs:
                y=(coeff+theta)*a-b; out.append(y); b,a=a,y
            return np.array(out)
        a,b=initial; p1=p2=0.; estimates=[]
        for coeff in coefs:
            y=coeff*a-b
            p=a+coeff*p1-p2
            estimates.append(p); b,a=a,y; p2,p1=p1,p
        h=1e-7
        numeric=(signal(h)-signal(-h))/(2*h)
        self.assertLess(np.max(np.abs(np.array(estimates)-numeric)),2e-6)
if __name__=="__main__": unittest.main()
