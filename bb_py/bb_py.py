"""Python port of the Webots BB-8 C controller."""

import math

from controller import Keyboard, Node, Robot

AUTOPILOT = "AUTOPILOT"
MANUAL = "MANUAL"


def clamp(value, min_value, max_value):
    return max(min_value, min(max_value, value))


def usage():
    print("Sample controller of the Sphero's BB-8 robot.")
    print()
    print("The auto-pilot feature is enabled.")
    print("You can pilot the robot by selecting it, and using the computer keyboard:")
    print("- 'up/down' arrow keys:    move the BB-8 forward or backwards.")
    print("- 'left/right' arrow keys: spin the BB-8 to the left or to the right.")
    print("- 'space' key:             stop the BB-8 motors.")
    print("- 'A' key:                 toggle on/off the auto-pilot mode.")


def main():
    robot = Robot()
    usage()

    time_step = int(robot.getBasicTimeStep())

    # Init motors in velocity-control mode.
    body_yaw_motor = robot.getDevice("body yaw motor")
    body_yaw_motor.setPosition(float("inf"))
    body_yaw_motor.setVelocity(0.0)

    body_pitch_motor = robot.getDevice("body pitch motor")
    body_pitch_motor.setPosition(float("inf"))
    body_pitch_motor.setVelocity(0.0)

    head_yaw_motor = robot.getDevice("head yaw motor")
    head_yaw_motor.setPosition(float("inf"))
    head_yaw_motor.setVelocity(0.0)

    # Enable any camera device present on the robot.
    for i in range(robot.getNumberOfDevices()):
        device = robot.getDeviceByIndex(i)
        if hasattr(device, "getNodeType") and device.getNodeType() == Node.CAMERA:
            device.enable(time_step)

    keyboard = Keyboard()
    keyboard.enable(time_step)

    mode = AUTOPILOT
    yaw_speed = 0.0
    pitch_speed = 0.0
    max_speed = 4.0
    attenuation = 0.9

    while robot.step(time_step) != -1:
        while True:
            key = keyboard.getKey()
            if key == -1:
                break

            if mode == AUTOPILOT:
                yaw_speed = 0.0
                pitch_speed = 0.0
            mode = MANUAL

            if key == ord("A"):
                mode = AUTOPILOT
            elif key == Keyboard.UP:
                pitch_speed += attenuation
            elif key == Keyboard.DOWN:
                pitch_speed -= attenuation
            elif key == Keyboard.RIGHT:
                yaw_speed -= attenuation
            elif key == Keyboard.LEFT:
                yaw_speed += attenuation
            elif key == ord(" "):
                yaw_speed = 0.0
                pitch_speed = 0.0

        # Speed attenuation and clamping.
        pitch_speed = clamp(attenuation * pitch_speed, -max_speed, max_speed)
        yaw_speed = clamp(attenuation * yaw_speed, -max_speed, max_speed)

        if mode == AUTOPILOT:
            t = robot.getTime()
            if t > 1.0:
                yaw_speed = math.sin(5.0 * t / 6.24)
                pitch_speed = 4.0

        body_yaw_motor.setVelocity(yaw_speed)
        head_yaw_motor.setVelocity(yaw_speed)
        body_pitch_motor.setVelocity(pitch_speed)


if __name__ == "__main__":
    main()
