"""Which part goes to which folder, with its piece code. args: k n = run every n-th part"""
from slice_bed import *
A='1_parts_for_a_real_build';B='2_display_only_mock_ups'
LIST=[('body_upper_moulding',A+'/U_body_upper','U'),('body_lower_moulding',A+'/L_body_lower','L'),('door_outer',A+'/D_door_outer','D'),('door_inner_card',A+'/C_door_inner_card','C'),('belt_strip',A+'/T_belt_strip','T'),('parcel_shelf',A+'/S_parcel_shelf','S')]
s=A+'/H_small_parts'
LIST+=[(n,A+'/F_bumpers_print_in_TPU',c) for n,c in(('bumper_front_left','FL'),('bumper_front_right','FR'),('bumper_rear_left','RL'),('bumper_rear_right','RR'))]
LIST+=[(n,A+'/G_seals_print_in_TPU',c) for n,c in(('seal_windscreen','GW'),('seal_side_window_right','GS'),('seal_rear_window','GR'),('seal_door_window','GD'),('steering_boot_left','GB1'),('steering_boot_right','GB2'),('handbrake_grip','GH'))]
LIST+=[(n,s,c) for n,c in(('headlight_ring','H1'),('headlight_bucket','H2'),('side_lamp_left_base','H3L'),('side_lamp_right_base','H3R'),('side_lamp_left_lens','H4L'),('side_lamp_right_lens','H4R'),('tail_lamp_left_base','H5L'),('tail_lamp_right_base','H5R'),('tail_lamp_left_lens','H6L'),('tail_lamp_right_lens','H6R'),('door_handle','H7'),('filler_cap','H8'),('badge_front','H9F'),('badge_rear','H9R'),('mirror_arm','H10'),('mirror_housing','H11'),('wiper_arm','H12'),('wiper_knob','H13'),('steering_wheel_cap','H14'),('switch_box','H15'),('gear_knob','H16'),('wheel_front_left_hubcap','H17'))]
C_='chassis_frame chassis_brackets motor_plate front_arm_left front_arm_right front_knuckle_left front_knuckle_right front_damper_left front_damper_right front_spring_left rear_damper rear_spring rear_swing_arm rear_axle rear_sprocket wheel_front_left_tyre wheel_front_left_rim_outer wheel_front_left_rim_inner wheel_front_left_hub wheel_front_left_brake_drum wheel_front_left_brake_shoes_plate wheel_front_left_bolts seat_frame seat_base_cushion seat_back_cushion steering_wheel steering_column steering_column_brace steering_rack steering_rack_bar tie_rod_left tie_rod_right pedal_brake pedal_shaft_and_hangers gear_lever handbrake_lever handbrake_quadrant door_hinge_upper door_hinge_lower door_latch rear_lifting_handle headlight_lens headlight_bulb wiper_blade toggle_switches glass_windscreen glass_side_window_right glass_rear_window glass_door_window floor_mat steering_column_bush mirror_glass wiper_rubber pedal_hoop'.split()
LIST+=[(n,B+('/glass_patterns_or_clear_PETG' if n.startswith('glass') else '/mechanical_and_seat'),f'M{i+1}_' if not n.startswith('glass') else 'W'+n[6].upper()+'_') for i,n in enumerate(C_)]
if __name__=='__main__':
    if sys.argv[1]=="names":
        [do(*a) for a in LIST if a[0] in sys.argv[2:]];sys.exit()
    k,n=int(sys.argv[1]),int(sys.argv[2]);os.makedirs(W+'/slice',exist_ok=True)
    L=LIST[1:2] if k==-1 else LIST[0:1] if k==-2 else LIST[2:][k::n]
    for a in L:
        try:do(*a)
        except Exception as e:print('FAILED',a[0],repr(e)[:200],flush=True)
