import RPi.GPIO as GPIO
import time
import tkinter as tk

GPIO.setmode(GPIO.BCM)
buzzer_pin = 4
GPIO.setup(buzzer_pin, GPIO.OUT)

scale = [262, 294, 330, 349, 392, 440, 494, 523]
melody = [4, 4, 5, 5, 4, 4, 2, 4, 4, 2, 2, 1, 4, 4, 5, 5, 4, 4, 2, 4, 2, 1, 2, 0]
term = [0.4, 0.4, 0.4, 0.4, 0.4, 0.4, 0.8, 0.4, 0.4, 0.4, 0.4, 0.8, 0.4, 0.4, 0.4, 0.4, 0.4, 0.4, 0.8, 0.4, 0.4, 0.4, 0.4, 0.8]

def play_song():
    p = GPIO.PWM(buzzer_pin, 100)
    p.start(90)
    
    for i in range(len(melody)):
        p.ChangeFrequency(scale[melody[i]])
        time.sleep(term[i])
        
    p.stop()

def on_closing():
    GPIO.cleanup()
    root.destroy()

root = tk.Tk()
root.title("Buzzer Controller")
root.geometry("200x150")

play_btn = tk.Button(root, text="Play", font=("Arial", 16), command=play_song)
play_btn.pack(expand=True, fill='both', padx=20, pady=20)

root.protocol("WM_DELETE_WINDOW", on_closing)
root.mainloop()