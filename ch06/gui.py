import RPi.GPIO as GPIO
import time
from tkinter import *

GPIO.setmode(GPIO.BCM)

trig = 23
echo = 24

GPIO.setup(trig, GPIO.OUT)
GPIO.setup(echo, GPIO.IN)

class Gui(Tk):
    def __init__(self):
        super().__init__()
        self.geometry("300x100")
        
        self.button = Button(self, text="click", command=self.measure)
        self.button.pack(side="left", padx=30)
        
        self.label = Label(self, text="0.0 cm")
        self.label.pack(side="left", padx=30)
        
    def measure(self):
        GPIO.output(trig, False)
        time.sleep(0.01) 
        
        GPIO.output(trig, True)
        time.sleep(0.00001)
        GPIO.output(trig, False)
        
        while GPIO.input(echo) == 0:
            pulse_start = time.time()
            
        while GPIO.input(echo) == 1:
            pulse_end = time.time()
            
        pulse_duration = pulse_end - pulse_start
        distance = pulse_duration * (340*100)/2
        distance = round(distance, 2)
        
        self.label.config(text=f"{distance} cm")

    def run(self):
        self.mainloop()

if __name__ == "__main__":
    try:
        app = Gui()
        app.run()
    finally:
        GPIO.cleanup()