import RPi.GPIO as GPIO
import time

BUTTON_PIN = 16
LED = 4

GPIO.setmode(GPIO.BCM)
GPIO.setup(BUTTON_PIN, GPIO.IN, pull_up_down=GPIO.PUD_UP)
GPIO.setup(LED, GPIO.OUT, initial=GPIO.LOW)

led_state = False          
prev_button_state = GPIO.HIGH  

try:
    while True:
        button_state = GPIO.input(BUTTON_PIN)
        
        if button_state == GPIO.LOW and prev_button_state == GPIO.HIGH:
            led_state = not led_state        
            GPIO.output(LED, led_state)      
            
        prev_button_state = button_state     
        
        time.sleep(0.1)

except KeyboardInterrupt:
    print("\nExiting...")
    GPIO.cleanup()