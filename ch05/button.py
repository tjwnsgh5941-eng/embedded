import RPi.GPIO as GPIO
import time

BUTTON_PIN = 16
LED = 4

GPIO.setmode(GPIO.BCM)
GPIO.setup(BUTTON_PIN, GPIO.IN, pull_up_down=GPIO.PUD_UP)
GPIO.setup(LED, GPIO.OUT, initial=GPIO.LOW)

try:
    while True:
        button_state = GPIO.input(BUTTON_PIN)
        
        if button_state == GPIO.LOW:  
            GPIO.output(LED, GPIO.HIGH) 
        else:
            GPIO.output(LED, GPIO.LOW)  
            
        time.sleep(0.1)

except KeyboardInterrupt:
    print("\nExiting...")
    GPIO.cleanup()