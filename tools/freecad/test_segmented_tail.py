"""Checks that the tail preview bends without stretching its members."""
import math
import unittest
from cat_segmented_tail import joint_points, LENGTH, COUNT
from cat_tail_motion import MODES

class SegmentedTailTests(unittest.TestCase):
    def test_lengths_and_attachment_across_activities(self):
        for mode in MODES:
            for step in range(101):
                points=joint_points(mode,step*.05)
                self.assertEqual(points[0],(-132.,0.,72.))
                self.assertEqual(len(points),COUNT+1)
                for a,b in zip(points,points[1:]):
                    self.assertAlmostEqual(math.dist(a,b),LENGTH,places=9)

    def test_no_sharp_kinks_in_sampled_poses(self):
        for mode in MODES:
            for step in range(101):
                points=joint_points(mode,step*.05)
                vectors=[tuple(y-x for x,y in zip(a,b)) for a,b in zip(points,points[1:])]
                for a,b in zip(vectors,vectors[1:]):
                    angle=math.degrees(math.acos(max(-1,min(1,sum(x*y for x,y in zip(a,b))/LENGTH**2))))
                    self.assertLess(angle,16)

if __name__=='__main__': unittest.main()
