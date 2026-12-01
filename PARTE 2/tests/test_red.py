import math
import unittest
from src.red_desde_cero import MLP, sigmoid, bce_logit, gradient_check
from src.comun import binary_metrics


class MathematicalTests(unittest.TestCase):
    def test_extreme_logits(self):
        for z in (-1000.,0.,1000.):
            self.assertTrue(math.isfinite(bce_logit(z,0)))
            self.assertTrue(math.isfinite(bce_logit(z,1)))
            self.assertTrue(0<=sigmoid(z)<=1)

    def test_all_gradients(self):
        self.assertTrue(gradient_check()["passed"])

    def test_reference_metrics(self):
        y=[0]*9+[1]*6
        p=[0]*7+[1]*2+[0]+[1]*5
        m=binary_metrics(y,p)
        self.assertEqual(m["confusion_matrix"],[[7,2],[1,5]])
        self.assertAlmostEqual(m["f1"],10/13)

    def test_validation_and_dimensions(self):
        with self.assertRaises(ValueError):MLP(d=0)
        with self.assertRaises(ValueError):MLP().forward([1,2])
        with self.assertRaises(ValueError):MLP().loss([[1,2,3,4]],[3])

    def test_simultaneous_update_reduces_small_case_loss(self):
        m=MLP(d=2,h=3,learning_rate=.1,seed=5)
        X,y=[[.2,-.4],[.7,.1]],[0,1]
        before=m.loss(X,y)
        m.step(m.gradients(X,y))
        self.assertLess(m.loss(X,y),before)


if __name__=="__main__": unittest.main()
