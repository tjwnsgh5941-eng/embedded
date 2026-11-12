from gpiozero import LED, Button
from signal import pause

pins = [17, 27, 22, 23]
leds = [LED(pin) for pin in pins]
button = Button(16, pull_up=True, bounce_time=0.2)

count = 0

def show_count():
    for bit, led in enumerate(leds):
        led.value = (count >> bit) & 1  

def count_up():
    global count
    count = (count + 1) % 16  
    show_count()

show_count()  
button.when_pressed = count_up

pause()