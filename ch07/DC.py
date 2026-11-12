import RPi.GPIO as gpio
import time
MOTOR_P = 20
MOTOR_M = 21

gpio.setmode(gpio.BCM)
gpio.setup(MOTOR_P, gpio.OUT)
gpio.setup(MOTOR_M, gpio.OUT)

pwm_p = gpio.PWM(MOTOR_P, 100)
pwm_m = gpio.PWM(MOTOR_M, 100)
pwm_p.start(0)
pwm_m.start(0)

while True:
    pwm_m.ChangeDutyCycle(0)
    pwm_p.ChangeDutyCycle(50)
    
    time.sleep(1)