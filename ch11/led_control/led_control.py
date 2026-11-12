import os
import RPi.GPIO as gpio
from flask import Flask, request, render_template

LED = 4


gpio.setmode(gpio.BCM)
gpio.setup(LED, gpio.OUT)

app = Flask(__name__)

@app.route('/')
def hello():
    return 'junho'

@app.route('/led_control')
def led_control():
    return render_template('led_control.html')

@app.route('/led_control_act', methods=['GET'])
def led_control_act():
    if request.method == 'GET':
        status = ''
        led = request.args.get("led", "")
        if led == '1':
            gpio.output(LED, True)
            status = 'ON'
        else:
            gpio.output(LED, False)
            status = 'OFF'
            
        return render_template('led_control.html', ret=status)

if __name__ == '__main__':
    
    app.run(debug=True, port=80, host='0.0.0.0', use_reloader=False)
    #sudo 로 실행해야한다.