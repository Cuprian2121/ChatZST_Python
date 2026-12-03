#!/usr/bin/env python3
"""Program LEGO EV3 Mini Sumo."""

from time import sleep

from ev3dev2.button import Button
from ev3dev2.motor import LargeMotor
from ev3dev2.sensor.lego import InfraredSensor


DETECTION_LIMIT = 97
FORWARD = -100


def set_motors(motor_b, motor_c, power_b, power_c):
    """Ustawia moc silników bez blokowania programu."""
    motor_b.on(power_b)
    motor_c.on(power_c)


def stop_motors(motor_b, motor_c):
    motor_b.off(brake=True)
    motor_c.off(brake=True)


def read_sensors(ir_left, ir_right):
    """Zwraca: czy lewy i prawy czujnik widzi przeciwnika."""
    left_detected = ir_left.proximity < DETECTION_LIMIT
    right_detected = ir_right.proximity < DETECTION_LIMIT
    return left_detected, right_detected


def search_left(motor_b, motor_c):
    """Obrót w lewo: lewy silnik do tyłu, prawy do przodu."""
    set_motors(motor_b, motor_c, 100, -100)


def search_right(motor_b, motor_c):
    """Obrót w prawo: lewy silnik do przodu, prawy do tyłu."""
    set_motors(motor_b, motor_c, -100, 100)


def choose_start_direction(button, motor_b, motor_c):
    """Góra wybiera lewo, dół wybiera prawo."""
    stop_motors(motor_b, motor_c)

    while True:
        if button.up:
            sleep(3)
            search_left(motor_b, motor_c)
            return "left"

        if button.down:
            sleep(3)
            search_right(motor_b, motor_c)
            return "right"

        sleep(0.05)


def main():
    # B = lewy silnik, C = prawy silnik.
    motor_b = LargeMotor("outB")
    motor_c = LargeMotor("outC")

    # in3 = lewy czujnik IR, in2 = prawy czujnik IR.
    ir_left = InfraredSensor("in3")
    ir_right = InfraredSensor("in2")
    button = Button()

    last_direction = None

    try:
        last_direction = choose_start_direction(button, motor_b, motor_c)

        while True:
            left_detected, right_detected = read_sensors(ir_left, ir_right)

            if left_detected and right_detected:
                # Oba czujniki widzą przeciwnika: jazda prosto na pełnej mocy.
                set_motors(motor_b, motor_c, FORWARD, FORWARD)

            elif left_detected:
                # Lewy widzi: skręt w lewo, prawy 100%, lewy 80%.
                last_direction = "left"
                set_motors(motor_b, motor_c, -80, -100)

            elif right_detected:
                # Prawy widzi: skręt w prawo, lewy 100%, prawy 80%.
                last_direction = "right"
                set_motors(motor_b, motor_c, -100, -80)

            elif last_direction == "left":
                search_left(motor_b, motor_c)

            elif last_direction == "right":
                search_right(motor_b, motor_c)

            sleep(0.02)

    finally:
        stop_motors(motor_b, motor_c)


if __name__ == "__main__":
    main()
