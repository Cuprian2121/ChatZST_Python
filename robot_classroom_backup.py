#!/usr/bin/env python3
"""LEGO EV3 Sumo - program zgodny z EV3 Classroom."""

from time import sleep

from ev3dev2 import DeviceNotFound
from ev3dev2.button import Button
from ev3dev2.display import Display
from ev3dev2.led import Leds
from ev3dev2.motor import LargeMotor
from ev3dev2.sensor.lego import InfraredSensor
from PIL import ImageDraw


PROXIMITY_LIMIT = 97


def show_start_values(display, ir_right, ir_left, motor_b, motor_c):
    """Wyswietla wartosci na tych samych liniach co program Classroom."""
    display.text_grid(
        "\nIR2 proximity: {:>3}\nIR3 proximity: {:>3}\n\n\n\n"
        "B degrees: {:>5}\nC degrees: {:>5}".format(
            ir_right.proximity,
            ir_left.proximity,
            motor_b.position,
            motor_c.position,
        )
    )


def show_evil_eyes(display):
    """Prosta grafika oczu Evil na ekranie kostki."""
    display.clear()
    image = display.image
    draw = ImageDraw.Draw(image)

    draw.ellipse((18, 30, 75, 92), outline="black", width=4)
    draw.ellipse((103, 30, 160, 92), outline="black", width=4)
    draw.ellipse((40, 50, 56, 70), fill="black")
    draw.ellipse((122, 50, 138, 70), fill="black")
    draw.line((15, 25, 72, 12), fill="black", width=5)
    draw.line((106, 12, 163, 25), fill="black", width=5)
    display.update()


def pulse_red(leds):
    """Czerwone pulsowanie przez 5 sekund; silniki w tym czasie stoja."""
    leds.animate_flash(
        "RED",
        groups=("LEFT", "RIGHT"),
        sleeptime=0.5,
        duration=5,
        block=True,
    )


def dyst(ir_left, ir_right):
    """Odpowiednik bloku dyst."""
    lewo_przod = 1 if ir_left.proximity < PROXIMITY_LIMIT else 0
    prawo_przod = 1 if ir_right.proximity < PROXIMITY_LIMIT else 0
    return lewo_przod, prawo_przod


def direction_rem(motor_b, motor_c, ram):
    """Odpowiednik bloku direction rem."""
    if ram == 1:
        motor_b.on(90)
        motor_c.on(-90)
    elif ram == 2:
        motor_b.on(-90)
        motor_c.on(90)


def searching(motor_b, motor_c, lewo_przod, prawo_przod, ram):
    """Odpowiednik bloku searching."""
    if lewo_przod == 1 and prawo_przod == 1:
        motor_b.on(-100)
        motor_c.on(-100)
    elif lewo_przod == 1 and prawo_przod == 0:
        ram = 1
        motor_b.on(-70)
        motor_c.on(-100)
    elif lewo_przod == 0 and prawo_przod == 1:
        ram = 2
        motor_b.on(-100)
        motor_c.on(-70)
    else:
        direction_rem(motor_b, motor_c, ram)
    return ram


def main():
    try:
        # Lewy IR: in3. Prawy IR: in2. Silniki: outB i outC.
        ir_right = InfraredSensor("in2")
        ir_left = InfraredSensor("in3")
        motor_b = LargeMotor("outB")
        motor_c = LargeMotor("outC")
        button = Button()
        display = Display()
        leds = Leds()
    except DeviceNotFound as error:
        print("Nie znaleziono sprzetu EV3: {}".format(error))
        return

    ram = 0
    lewo_przod = 0
    prawo_przod = 0

    motor_b.off(brake=True)
    motor_c.off(brake=True)
    leds.set_color("LEFT", "ORANGE")
    leds.set_color("RIGHT", "ORANGE")
    show_start_values(display, ir_right, ir_left, motor_b, motor_c)

    try:
        while ram not in (1, 2):
            if button.up:
                ram = 2
                pulse_red(leds)
            elif button.down:
                ram = 1
                pulse_red(leds)
            else:
                sleep(0.05)

        show_evil_eyes(display)

        while True:
            lewo_przod, prawo_przod = dyst(ir_left, ir_right)

            if lewo_przod == 1 or prawo_przod == 1:
                ram = searching(
                    motor_b,
                    motor_c,
                    lewo_przod,
                    prawo_przod,
                    ram,
                )
            else:
                direction_rem(motor_b, motor_c, ram)

            sleep(0.02)
    finally:
        motor_b.off(brake=True)
        motor_c.off(brake=True)
        leds.all_off()


if __name__ == "__main__":
    main()
