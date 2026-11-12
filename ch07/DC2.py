import RPi.GPIO as gpio
import time

class MotorControl:
    def __init__(self):
        self.init_gpio()

    def init_gpio(self):
        self.MOTOR_P = 20
        self.MOTOR_M = 21
        self.KEY = 5
        
        gpio.setmode(gpio.BCM)
        gpio.setup(self.KEY, gpio.IN, pull_up_down=gpio.PUD_UP) 
        gpio.setup(self.MOTOR_P, gpio.OUT)
        gpio.setup(self.MOTOR_M, gpio.OUT)

    def run(self):
        pwm_p = gpio.PWM(self.MOTOR_P, 100)
        pwm_m = gpio.PWM(self.MOTOR_M, 100)
        
        pwm_p.start(0)
        pwm_m.start(0)

        while True:
            
            if gpio.input(self.KEY) == True: 
                print("gpio button clicked - CW 회전")
                pwm_m.ChangeDutyCycle(0)
                pwm_p.ChangeDutyCycle(50)  
                time.sleep(1)
                
            
            else:
                pwm_m.ChangeDutyCycle(50) 
                pwm_p.ChangeDutyCycle(0)

if __name__ == "__main__":
    motor = MotorControl()
    motor.run()