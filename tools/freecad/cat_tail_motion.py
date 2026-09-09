"""Activity-driven tail targets (degrees) shared by the FreeCAD preview.
Coordinates: +Y rotation raises a tail pointing towards -X.
These are concept poses, not calibrated hardware limits.
"""
import math
MODES=('Spacer','Odpoczynek','Zaciekawienie','Zabawa','Sen')

def target_angles(activity, seconds):
    # lift, side amplitude, frequency, small lift modulation
    settings={
        'Spacer':(-15.0,10.0,.65,2.0),
        'Odpoczynek':(-35.0,6.0,.25,1.0),
        'Zaciekawienie':(10.0,3.0,.4,1.0),
        'Zabawa':(0.0,25.0,1.3,4.0),
        'Sen':(-65.0,1.0,.12,0.0),
    }
    lift,amplitude,hz,bob=settings[activity]
    phase=math.tau*hz*seconds
    return amplitude*math.sin(phase),lift+bob*math.sin(phase*.5)

def advance_angles(current,target,dt,max_speed=60.0):
    """Bound every transition, including a changed activity, to degrees/second."""
    max_step=max(0.0,min(float(dt),.1))*max_speed
    return tuple(c+max(-max_step,min(max_step,t-c)) for c,t in zip(current,target))
