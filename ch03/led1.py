import RPi.GPIO

LED = 4

RPi.GPIO.setmode(RPi.GPIO.BCM)

RPi.GPIO.setup(LED, RPi.GPIO.OUT, initial=RPi.GPIO.LOW) #LOW