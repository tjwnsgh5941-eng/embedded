import RPi.GPIO as GPIO
import time

BUTTON_PIN = 5
LED_PIN = 4

def init_gpio():
    GPIO.setmode(GPIO.BCM)
    GPIO.setup(BUTTON_PIN, GPIO.IN, pull_up_down=GPIO.PUD_UP)
    GPIO.setup(LED_PIN, GPIO.OUT, initial=GPIO.LOW)

def button_led():
    led_state = False

    while True:
        if GPIO.input(BUTTON_PIN) == GPIO.LOW:
            led_state = not led_state
            GPIO.output(LED_PIN, led_state)

            if led_state:
                print("LED ON")
            else:
                print("LED OFF")

            while GPIO.input(BUTTON_PIN) == GPIO.LOW:
                time.sleep(0.01)

            time.sleep(0.05)

if __name__ == "__main__":
        init_gpio()
        button_led()

