# !/usr/bin/env python3
# coding: utf-8
# --------------------------------------------------------------------------------

import sys
from time import sleep

sys.path.append("../")

from time import sleep
from Common.qarm_interface_wrapper import *

GRIPPER_IMPLEMENTATION = 1
arm = QArmInterface(GRIPPER_IMPLEMENTATION)
scan_barcode = BarcodeScanner.scan_barcode

# --------------------------------------------------------------------------------
# STUDENT CODE BEGINS
# ---------------------------------------------------------------------------------



def grab_product(base_angle, shoulder_angle, elbow_angle, gripper_angle):
    """
    Helper function with coordinate system processing for pack_products function
    Parameters:
    - base_angle: int
    - shoulder_angle: int
    - elbow_angle: int
    - gripper_angle: int
    Outputs: None
    Returns: None
    """
    # Name: Justin Wang
    # MacID: wang1522
    
    #Origin
    arm.home()

    #Opening claw
    if (gripper_angle == 40): #Opening up for the bowl
        arm.rotate_gripper(gripper_angle*1.75)
    else:
        arm.rotate_gripper(gripper_angle)
    
    arm.set_led_colour([1, 0, 0]) # Indicating the arm is moving (Red) [red,green,blue]

    #Picking object up process
    arm.rotate_base(base_angle) # Base Motor Command
    arm.rotate_elbow(elbow_angle) # Elbow Motor Command
    arm.rotate_shoulder(shoulder_angle) # Shoulder Motor Command
    arm.rotate_gripper(-150) # Closing claw to MAX

    # Locking process
    if (gripper_angle == 40): # Locking bowl special case
        sleep(1)
        arm.rotate_gripper(-10)
    else:
        arm.rotate_gripper(-3.5)

    #Reset to home
    arm.rotate_shoulder(-shoulder_angle)
    arm.rotate_elbow(-elbow_angle)

    #Move to drop box process
    arm.rotate_base(-90 - base_angle)
    arm.rotate_elbow(30)
    arm.rotate_shoulder(10)
    arm.rotate_gripper(gripper_angle)

    #Resetting the claw to a standard point
    sleep(1)

    arm.rotate_gripper(-150)
    arm.set_led_colour([1, 0.3, 0]) #Indicating the arm is done and awaiting (Orange) [red,green,blue]
    return


arm.home()
arm.rotate_gripper(-150) 


### USE THIS WORKFLOW ON THE DAY OF THE INTERVIEW TO GET THE COORDINATES
 
#base_angle, shoulder_angle, elbow_angle, gripper_angle
# grab_product(27, 60, -25, 25) # sponge
# grab_product(20, 53, -25, 30) # bottle
# grab_product(14, 53, -20, 25) # rook
# grab_product(8.5, 55, -18, 30) # dice
# grab_product(-2.5, 55.5, -20, 12) # witch hat
# grab_product(-8, 56.5, -19, 40) # bowl


# ---------------------------------------------------------------------------------
# STUDENT CODE ENDS
# ---------------------------------------------------------------------------------

arm.end_arm_connection()
