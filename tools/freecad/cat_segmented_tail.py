"""Kinematic concept: twelve passive vertebrae, not independent servo commands."""
import math
from cat_tail_motion import target_angles
COUNT=12
LENGTH=15.0

def joint_points(activity, seconds):
    yaw,lift=target_angles(activity,seconds)
    points=[(-132.,0.,72.)]
    for i in range(COUNT):
        u=i/(COUNT-1)
        amplitude=9 if activity=='Zabawa' else 4 if activity=='Spacer' else .6 if activity=='Sen' else 2
        wave=amplitude*math.sin(seconds*(5 if activity=='Zabawa' else 2)-u*2.5)
        azimuth=math.radians(yaw*(.3+.7*u)+wave)
        elevation=math.radians(25+lift+95*u)
        x,y,z=points[-1]
        points.append((x-LENGTH*math.cos(elevation)*math.cos(azimuth), y+LENGTH*math.cos(elevation)*math.sin(azimuth), z+LENGTH*math.sin(elevation)))
    return points
