"""Reproducible screening calculations; no hardware control and no certification."""
import json, math
from pathlib import Path
ROOT=Path(__file__).resolve().parent
SHELL_NAMES={'HeadFront','HeadRear','Muzzle','Nose','EarL','EarR','EarInsetL','EarInsetR','EyeRingL','EyeRingR','EyeLensL','EyeLensR'}

def calculate():
    objects=json.loads((ROOT/'audit-v3-objects.json').read_text())
    shell=[o for o in objects if o['name'] in SHELL_NAMES]
    if {o['name'] for o in shell}!=SHELL_NAMES: raise ValueError('Incomplete shell inventory')
    volume=sum(o['volume_mm3'] for o in shell)
    cx=sum(o['center_mm'][0]*o['volume_mm3'] for o in shell)/volume
    # A uniform reference density does not include electronics, fixings, wires or print settings.
    mass_g=volume*.00124
    return {
      'status':'SCREENING_ONLY_NOT_RELEASED',
      'basis':'CAD v3, shell material volume at reference 1.24 g/cm3; not a measured PETG print',
      'head_shell_reference_g':round(mass_g,3),
      'head_shell_local_center_x_mm':round(cx,3),
      'head_shell_static_pitch_torque_at_x155_Nm':round(mass_g/1000*9.80665*abs(cx-155)/1000,5),
      'old_URDF_whole_head_g':80,
      'shell_to_old_whole_head_mass_ratio':round(mass_g/80,3),
      'ST3215_12V_stall_A_each':2.7,
      'three_leg_servos_simultaneous_stall_A':3*2.7,
      'twelve_leg_servos_simultaneous_stall_A':12*2.7,
      'note_current':'Stall sums are fault/load screening, not operating current or a fuse selection.',
      'battery_nominal_Wh_3S_2200mAh':11.1*2.2,
      'runtime_minutes_example_at_80pct_energy':{str(w):round(11.1*2.2*.8/w*60,1) for w in (30,60,100)},
      'runtime_note':'Illustrative assumed average power and 80% usable energy, not a measured runtime.',
      'six_voltage_audio_branch_allowed':False,
      'source_current':'https://www.waveshare.com/product/modules/st3215-servo.htm',
      'source_audio':'https://cdn-shop.adafruit.com/product-files/3006/MAX98357A-MAX98357B.pdf',
      'production_evidence_missing':['assembled_mass_and_CG','rated_continuous_actuator_torque_or_thermal_test','validated_actuator_and_fastener_drawings','complete_harness_and_protection','full_motion_collision_checks','real_hardware_driver_and_calibration','prototype_fit_test']
    }
if __name__=='__main__':
    result=calculate()
    (ROOT/'calculations.json').write_text(json.dumps(result,indent=2,ensure_ascii=False)+'\n')
    print(json.dumps(result,indent=2,ensure_ascii=False))
