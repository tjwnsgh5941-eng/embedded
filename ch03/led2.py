import RPi.GPIO as gpio
import time

LED = 4
gpio.setmode(gpio.BCM)

gpio.setup(LED, gpio.OUT, initial=gpio.LOW)

for i in range(1, 20):
    gpio.output(LED, gpio.HIGH)
    time.sleep(1)
    gpio.output(LED, gpio.LOW)
    time.sleep(1)

gpio.cleanup()