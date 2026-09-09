import unittest
from cat_tail_motion import MODES, target_angles, advance_angles
class TailMotionTests(unittest.TestCase):
    def test_pose_envelope_for_all_activities(self):
        for mode in MODES:
            for i in range(501):
                yaw,lift=target_angles(mode,i/20)
                self.assertLessEqual(abs(yaw),25.0001)
                self.assertGreaterEqual(lift,-65)
                self.assertLessEqual(lift,11.0001)
    def test_activity_change_is_speed_limited(self):
        current=target_angles('Sen',0)
        target=target_angles('Zaciekawienie',0)
        for _ in range(100):
            following=advance_angles(current,target,.04)
            self.assertTrue(all(abs(a-b)<=2.400001 for a,b in zip(current,following)))
            current=following
        self.assertEqual(current,target)
    def test_sleep_and_play_have_distinct_motion(self):
        sleep=[target_angles('Sen',i/50)[0] for i in range(100)]
        play=[target_angles('Zabawa',i/50)[0] for i in range(100)]
        self.assertLessEqual(max(map(abs,sleep)),1)
        self.assertGreater(max(map(abs,play)),24)
    def test_pause_has_no_jump(self):
        self.assertEqual(advance_angles((0,0),(25,10),0),(0,0))
        self.assertEqual(advance_angles((0,0),(25,10),10),(6,6))
if __name__=='__main__': unittest.main()
