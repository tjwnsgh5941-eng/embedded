"""
Catapult Term Project Firmware for Raspberry Pi (VNC Tkinter GUI)
- Motor 1 (Servo A): Cam / Variable Stopper (direct angle control + start angle)
- Motor 2 (Servo B): Trigger / Latch (direct angle control + lock/release + fire)
- Ultrasonic Sensor (HC-SR04): 3-second continuous measurement -> average (cm)
- Config (start/lock/release angles) auto-saved to catapult_config.json

Run on Raspberry Pi (VNC terminal):
    python3 catapult_firmware.py
"""

import csv
import json
import os
import threading
import time
import tkinter as tk
from tkinter import messagebox, ttk

# Auto fallback to mock GPIO when testing on a PC without RPi.GPIO
try:
    import RPi.GPIO as GPIO

    SIMULATION_MODE = False
except ImportError:
    SIMULATION_MODE = True

    class MockPWM:
        def __init__(self, pin, freq):
            self.pin = pin
            self.freq = freq

        def start(self, duty):
            pass

        def ChangeDutyCycle(self, duty):
            pass

        def stop(self):
            pass

    class MockGPIO:
        BCM = "BCM"
        OUT = "OUT"
        IN = "IN"
        LOW = 0
        HIGH = 1

        def setmode(self, mode):
            pass

        def setwarnings(self, flag):
            pass

        def setup(self, pin, mode, initial=None):
            pass

        def output(self, pin, val):
            pass

        def input(self, pin):
            return 0

        def PWM(self, pin, freq):
            return MockPWM(pin, freq)

        def cleanup(self):
            pass

    GPIO = MockGPIO()


# =============================================================================
# 1. Pin & Hardware Configuration (BCM numbering, Monkey Board HAT 5V ports)
# =============================================================================
SERVO1_PIN = 18  # Motor 1 (Cam / Stopper) - VCC: 5V, GND: GND, SIG: BCM 18
SERVO2_PIN = 19  # Motor 2 (Trigger)       - VCC: 5V, GND: GND, SIG: BCM 19
TRIG_PIN = 23    # HC-SR04 TRIG            - VCC: 5V, GND: GND, TRIG: BCM 23
ECHO_PIN = 24    # HC-SR04 ECHO            - ECHO: BCM 24 (use HAT level shifter)

# Servo PWM settings (50 Hz, 0 deg = 3% duty, 180 deg = 12% duty)
PWM_FREQ = 50
SERVO_MIN_DUTY = 3.0
SERVO_MAX_DUTY = 12.0
SERVO_MOVE_DELAY = 0.25  # seconds before cutting PWM signal (reduces jitter)

# Ultrasonic settings
SOUND_SPEED_CM = 34300.0  # cm/s (~20 C)
US_TIMEOUT = 0.04         # 40 ms timeout
US_DURATION_SEC = 3.0     # averaging window (seconds)
US_INTERVAL_SEC = 0.065   # delay between pings (>= 60 ms)

# Config and log paths (same folder as this script)
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
CONFIG_PATH = os.path.join(BASE_DIR, "catapult_config.json")
LOG_PATH = os.path.join(BASE_DIR, "catapult_log.csv")

DEFAULT_CONFIG = {
    "servo1_start": 90.0,
    "servo2_start": 90.0,
    "servo2_lock": 90.0,
    "servo2_release": 115.0,
    "release_hold_sec": 0.6,
    "auto_relock": True,
}


# =============================================================================
# 2. Hardware Controller
# =============================================================================
class CatapultHardware:
    def __init__(self):
        self.lock = threading.Lock()
        GPIO.setwarnings(False)
        GPIO.setmode(GPIO.BCM)

        # Servos
        GPIO.setup(SERVO1_PIN, GPIO.OUT)
        GPIO.setup(SERVO2_PIN, GPIO.OUT)
        self.pwm1 = GPIO.PWM(SERVO1_PIN, PWM_FREQ)
        self.pwm2 = GPIO.PWM(SERVO2_PIN, PWM_FREQ)
        self.pwm1.start(0)
        self.pwm2.start(0)

        # Ultrasonic
        GPIO.setup(TRIG_PIN, GPIO.OUT, initial=GPIO.LOW)
        GPIO.setup(ECHO_PIN, GPIO.IN)

    @staticmethod
    def _angle_to_duty(angle: float) -> float:
        angle = max(0.0, min(180.0, float(angle)))
        return SERVO_MIN_DUTY + (angle * (SERVO_MAX_DUTY - SERVO_MIN_DUTY) / 180.0)

    def move_servo(self, motor_idx: int, angle: float, delay: float = SERVO_MOVE_DELAY):
        """Move servo (1 or 2) to angle (0-180 deg) and stop PWM pulse."""
        pwm = self.pwm1 if motor_idx == 1 else self.pwm2
        duty = self._angle_to_duty(angle)
        with self.lock:
            pwm.ChangeDutyCycle(duty)
            time.sleep(delay)
            pwm.ChangeDutyCycle(0)

    def measure_once(self):
        """Single HC-SR04 reading in cm, or None on timeout/out-of-range."""
        if SIMULATION_MODE:
            import random
            time.sleep(0.01)
            return round(55.0 + random.uniform(-0.8, 0.8), 2)

        GPIO.output(TRIG_PIN, GPIO.HIGH)
        time.sleep(0.00001)  # 10 us pulse
        GPIO.output(TRIG_PIN, GPIO.LOW)

        t0 = time.perf_counter()
        pulse_start = t0
        while GPIO.input(ECHO_PIN) == 0:
            pulse_start = time.perf_counter()
            if pulse_start - t0 > US_TIMEOUT:
                return None

        pulse_end = pulse_start
        while GPIO.input(ECHO_PIN) == 1:
            pulse_end = time.perf_counter()
            if pulse_end - pulse_start > US_TIMEOUT:
                return None

        dist_cm = (pulse_end - pulse_start) * SOUND_SPEED_CM / 2.0
        if 2.0 <= dist_cm <= 400.0:
            return round(dist_cm, 2)
        return None

    def cleanup(self):
        with self.lock:
            self.pwm1.stop()
            self.pwm2.stop()
            GPIO.cleanup()


# =============================================================================
# 3. Tkinter GUI Application (VNC)
# =============================================================================
class CatapultApp(tk.Tk):
    def __init__(self):
        super().__init__()
        title = "Catapult Control Firmware (Raspberry Pi)"
        if SIMULATION_MODE:
            title += " [PC MOCK MODE]"
        self.title(title)
        self.geometry("860x660")
        self.minsize(800, 620)

        self.config_data = self._load_config()
        self.hw = CatapultHardware()

        self.measuring = False
        self.busy_fire = False
        self.last_distance_cm = None

        # Tk variables
        self.s1_var = tk.DoubleVar(value=self.config_data["servo1_start"])
        self.s2_var = tk.DoubleVar(value=self.config_data["servo2_start"])
        self.s1_entry_var = tk.StringVar(value=f"{self.config_data['servo1_start']:.1f}")
        self.s2_entry_var = tk.StringVar(value=f"{self.config_data['servo2_start']:.1f}")

        self.lock_var = tk.StringVar(value=f"{self.config_data['servo2_lock']:.1f}")
        self.release_var = tk.StringVar(value=f"{self.config_data['servo2_release']:.1f}")
        self.hold_var = tk.StringVar(value=f"{self.config_data['release_hold_sec']:.2f}")
        self.relock_var = tk.BooleanVar(value=self.config_data["auto_relock"])
        self.actual_land_var = tk.StringVar(value="")

        self._build_ui()
        self.protocol("WM_DELETE_WINDOW", self.on_close)

        # Move both motors to saved start angles on startup
        self._move_servo_async(1, self.config_data["servo1_start"])
        self._move_servo_async(2, self.config_data["servo2_start"])

    # ---------- Config Load / Save ----------
    def _load_config(self):
        data = dict(DEFAULT_CONFIG)
        if os.path.exists(CONFIG_PATH):
            try:
                with open(CONFIG_PATH, "r", encoding="utf-8") as f:
                    loaded = json.load(f)
                data.update(loaded)
            except Exception:
                pass
        return data

    def _save_config(self):
        try:
            with open(CONFIG_PATH, "w", encoding="utf-8") as f:
                json.dump(self.config_data, f, indent=2)
        except Exception as e:
            self._set_status(f"Failed to save config: {e}")

    # ---------- Build UI ----------
    def _build_ui(self):
        pad = {"padx": 10, "pady": 6}

        pin_text = (
            f"Pins (BCM, 5V HAT)  |  "
            f"Motor 1 (Cam): GPIO {SERVO1_PIN}  |  "
            f"Motor 2 (Trigger): GPIO {SERVO2_PIN}  |  "
            f"Ultrasonic: TRIG {TRIG_PIN} / ECHO {ECHO_PIN}"
        )
        top_bar = ttk.Label(self, text=pin_text, font=("TkDefaultFont", 9))
        top_bar.pack(fill="x", padx=12, pady=(8, 2))

        main = ttk.Frame(self)
        main.pack(fill="both", expand=True, padx=10, pady=4)
        main.columnconfigure(0, weight=3)
        main.columnconfigure(1, weight=2)
        main.rowconfigure(0, weight=1)

        left = ttk.Frame(main)
        left.grid(row=0, column=0, sticky="nsew", padx=(0, 6))

        right = ttk.Frame(main)
        right.grid(row=0, column=1, sticky="nsew", padx=(6, 0))

        # Motor 1 (Cam / Stopper)
        self._build_motor_panel(
            left,
            motor_idx=1,
            title=f"Motor 1 - Cam / Stopper (GPIO {SERVO1_PIN})",
            angle_var=self.s1_var,
            entry_var=self.s1_entry_var,
            start_key="servo1_start",
        )

        # Motor 2 (Trigger / Latch)
        self._build_motor_panel(
            left,
            motor_idx=2,
            title=f"Motor 2 - Trigger / Latch (GPIO {SERVO2_PIN})",
            angle_var=self.s2_var,
            entry_var=self.s2_entry_var,
            start_key="servo2_start",
        )

        # Fire Sequence (Motor 2 Lock / Release)
        fire_box = ttk.LabelFrame(left, text="Fire Control (Motor 2 Lock / Release)")
        fire_box.pack(fill="x", pady=(6, 0))

        row1 = ttk.Frame(fire_box)
        row1.pack(fill="x", **pad)
        ttk.Label(row1, text="Lock (deg):").pack(side="left")
        ttk.Entry(row1, textvariable=self.lock_var, width=6).pack(side="left", padx=(4, 10))
        ttk.Label(row1, text="Release (deg):").pack(side="left")
        ttk.Entry(row1, textvariable=self.release_var, width=6).pack(side="left", padx=(4, 10))
        ttk.Label(row1, text="Hold (s):").pack(side="left")
        ttk.Entry(row1, textvariable=self.hold_var, width=5).pack(side="left", padx=4)

        row2 = ttk.Frame(fire_box)
        row2.pack(fill="x", padx=10, pady=(0, 6))
        ttk.Checkbutton(
            row2,
            text="Auto return to Lock after fire",
            variable=self.relock_var,
            command=self._apply_trigger_cfg,
        ).pack(side="left")
        ttk.Button(row2, text="Save Trigger Cfg", command=self._apply_trigger_cfg).pack(side="right")

        row3 = ttk.Frame(fire_box)
        row3.pack(fill="x", padx=10, pady=(0, 10))
        ttk.Button(row3, text="Set M2 -> Lock", command=self._set_lock_from_current).pack(side="left", padx=(0, 4))
        ttk.Button(row3, text="Set M2 -> Release", command=self._set_release_from_current).pack(side="left", padx=4)
        ttk.Button(row3, text="Go Lock", command=self._go_lock).pack(side="left", padx=4)
        self.fire_btn = ttk.Button(row3, text="[ FIRE ]", command=self._fire_trigger)
        self.fire_btn.pack(side="right")

        # Ultrasonic Sensor (3-second average)
        us_box = ttk.LabelFrame(right, text=f"Ultrasonic HC-SR04 (TRIG {TRIG_PIN} / ECHO {ECHO_PIN})")
        us_box.pack(fill="x", pady=(0, 8))

        self.dist_label = ttk.Label(us_box, text="--- cm", font=("TkDefaultFont", 26, "bold"), anchor="center")
        self.dist_label.pack(fill="x", padx=10, pady=(12, 4))

        self.us_detail_label = ttk.Label(
            us_box,
            text="Press Measure to average distance over 3 seconds.",
            anchor="center",
        )
        self.us_detail_label.pack(fill="x", padx=10, pady=(0, 6))

        self.us_progress = ttk.Progressbar(us_box, maximum=100, mode="determinate")
        self.us_progress.pack(fill="x", padx=12, pady=(0, 8))

        self.measure_btn = ttk.Button(
            us_box,
            text="Measure Distance (3s Avg)",
            command=self.start_ultrasonic_measure,
        )
        self.measure_btn.pack(fill="x", padx=12, pady=(0, 10))

        # Tuning Log
        log_box = ttk.LabelFrame(right, text="Tuning Log (saved to catapult_log.csv)")
        log_box.pack(fill="both", expand=True)

        lrow = ttk.Frame(log_box)
        lrow.pack(fill="x", padx=8, pady=6)
        ttk.Label(lrow, text="Landing (cm):").pack(side="left")
        ttk.Entry(lrow, textvariable=self.actual_land_var, width=8).pack(side="left", padx=4)
        ttk.Button(lrow, text="Log Trial", command=self._record_trial).pack(side="right")

        cols = ("m1", "us", "land")
        self.log_tree = ttk.Treeview(log_box, columns=cols, show="headings", height=10)
        self.log_tree.heading("m1", text="M1 (deg)")
        self.log_tree.heading("us", text="US (cm)")
        self.log_tree.heading("land", text="Land (cm)")
        self.log_tree.column("m1", width=75, anchor="center")
        self.log_tree.column("us", width=85, anchor="center")
        self.log_tree.column("land", width=85, anchor="center")
        self.log_tree.pack(fill="both", expand=True, padx=8, pady=(0, 8))

        self.status_var = tk.StringVar(value="Ready. Motors moved to start angles.")
        status_bar = ttk.Label(self, textvariable=self.status_var, relief="sunken", anchor="w", padding=(8, 4))
        status_bar.pack(fill="x", side="bottom")

    def _build_motor_panel(self, parent, motor_idx, title, angle_var, entry_var, start_key):
        box = ttk.LabelFrame(parent, text=title)
        box.pack(fill="x", pady=(0, 8))

        top = ttk.Frame(box)
        top.pack(fill="x", padx=10, pady=(6, 2))
        cur_lbl = ttk.Label(top, text=f"{angle_var.get():.1f} deg", font=("TkDefaultFont", 14, "bold"))
        cur_lbl.pack(side="left")
        start_lbl = ttk.Label(top, text=f"Start: {self.config_data[start_key]:.1f} deg")
        start_lbl.pack(side="right")

        if motor_idx == 1:
            self.s1_cur_lbl, self.s1_start_lbl = cur_lbl, start_lbl
        else:
            self.s2_cur_lbl, self.s2_start_lbl = cur_lbl, start_lbl

        scale = ttk.Scale(
            box,
            from_=0,
            to=180,
            orient="horizontal",
            variable=angle_var,
            command=lambda val, m=motor_idx: self._on_slider_drag(m, float(val)),
        )
        scale.pack(fill="x", padx=10, pady=4)
        scale.bind("<ButtonRelease-1>", lambda _e, m=motor_idx: self._on_slider_release(m))

        btn_row = ttk.Frame(box)
        btn_row.pack(fill="x", padx=10, pady=2)
        for delta in (-10, -5, -1, +1, +5, +10):
            sign = "+" if delta > 0 else ""
            ttk.Button(
                btn_row,
                text=f"{sign}{delta}",
                width=5,
                command=lambda d=delta, m=motor_idx: self._nudge_motor(m, d),
            ).pack(side="left", padx=2)

        bot = ttk.Frame(box)
        bot.pack(fill="x", padx=10, pady=(4, 8))
        ttk.Label(bot, text="Angle:").pack(side="left")
        ent = ttk.Entry(bot, textvariable=entry_var, width=7)
        ent.pack(side="left", padx=4)
        ent.bind("<Return>", lambda _e, m=motor_idx: self._move_from_entry(m))
        ttk.Button(bot, text="Move", width=6, command=lambda m=motor_idx: self._move_from_entry(m)).pack(side="left", padx=(0, 10))

        ttk.Button(
            bot,
            text="Go Start",
            command=lambda m=motor_idx, k=start_key: self._go_start(m, k),
        ).pack(side="right", padx=(4, 0))
        ttk.Button(
            bot,
            text="Save as Start",
            command=lambda m=motor_idx, k=start_key: self._save_start(m, k),
        ).pack(side="right")

    # ---------- Motor Control ----------
    def _set_status(self, msg: str):
        self.status_var.set(msg)

    def _update_motor_display(self, motor_idx: int, angle: float):
        angle = round(max(0.0, min(180.0, angle)), 1)
        if motor_idx == 1:
            self.s1_var.set(angle)
            self.s1_entry_var.set(f"{angle:.1f}")
            self.s1_cur_lbl.config(text=f"{angle:.1f} deg")
        else:
            self.s2_var.set(angle)
            self.s2_entry_var.set(f"{angle:.1f}")
            self.s2_cur_lbl.config(text=f"{angle:.1f} deg")

    def _move_servo_async(self, motor_idx: int, angle: float):
        angle = round(max(0.0, min(180.0, angle)), 1)
        self._update_motor_display(motor_idx, angle)
        self._set_status(f"Moving Motor {motor_idx} to {angle:.1f} deg...")

        def worker():
            self.hw.move_servo(motor_idx, angle)
            self.after(0, lambda: self._set_status(f"Motor {motor_idx} moved to {angle:.1f} deg"))

        threading.Thread(target=worker, daemon=True).start()

    def _on_slider_drag(self, motor_idx: int, val: float):
        val = round(val, 1)
        if motor_idx == 1:
            self.s1_entry_var.set(f"{val:.1f}")
            self.s1_cur_lbl.config(text=f"{val:.1f} deg")
        else:
            self.s2_entry_var.set(f"{val:.1f}")
            self.s2_cur_lbl.config(text=f"{val:.1f} deg")

    def _on_slider_release(self, motor_idx: int):
        angle = self.s1_var.get() if motor_idx == 1 else self.s2_var.get()
        self._move_servo_async(motor_idx, angle)

    def _nudge_motor(self, motor_idx: int, delta: float):
        cur = self.s1_var.get() if motor_idx == 1 else self.s2_var.get()
        self._move_servo_async(motor_idx, cur + delta)

    def _move_from_entry(self, motor_idx: int):
        raw = self.s1_entry_var.get() if motor_idx == 1 else self.s2_entry_var.get()
        try:
            angle = float(raw)
        except ValueError:
            messagebox.showwarning("Input Error", "Enter a number between 0 and 180.")
            return
        self._move_servo_async(motor_idx, angle)

    def _save_start(self, motor_idx: int, key: str):
        angle = round(self.s1_var.get() if motor_idx == 1 else self.s2_var.get(), 1)
        self.config_data[key] = angle
        self._save_config()
        lbl = self.s1_start_lbl if motor_idx == 1 else self.s2_start_lbl
        lbl.config(text=f"Start: {angle:.1f} deg")
        self._set_status(f"Saved Motor {motor_idx} start angle: {angle:.1f} deg")

    def _go_start(self, motor_idx: int, key: str):
        self._move_servo_async(motor_idx, self.config_data[key])

    # ---------- Trigger (Motor 2) Fire ----------
    def _apply_trigger_cfg(self):
        try:
            lock_a = max(0.0, min(180.0, float(self.lock_var.get())))
            rel_a = max(0.0, min(180.0, float(self.release_var.get())))
            hold_s = max(0.1, min(5.0, float(self.hold_var.get())))
        except ValueError:
            messagebox.showwarning("Input Error", "Lock, Release, and Hold must be numbers.")
            return False
        self.config_data["servo2_lock"] = round(lock_a, 1)
        self.config_data["servo2_release"] = round(rel_a, 1)
        self.config_data["release_hold_sec"] = round(hold_s, 2)
        self.config_data["auto_relock"] = bool(self.relock_var.get())
        self.lock_var.set(f"{lock_a:.1f}")
        self.release_var.set(f"{rel_a:.1f}")
        self.hold_var.set(f"{hold_s:.2f}")
        self._save_config()
        self._set_status("Trigger settings saved.")
        return True

    def _set_lock_from_current(self):
        self.lock_var.set(f"{self.s2_var.get():.1f}")
        self._apply_trigger_cfg()

    def _set_release_from_current(self):
        self.release_var.set(f"{self.s2_var.get():.1f}")
        self._apply_trigger_cfg()

    def _go_lock(self):
        if self._apply_trigger_cfg():
            self._move_servo_async(2, self.config_data["servo2_lock"])

    def _fire_trigger(self):
        if self.busy_fire:
            return
        if not self._apply_trigger_cfg():
            return

        self.busy_fire = True
        self.fire_btn.config(state="disabled")
        rel_a = self.config_data["servo2_release"]
        lock_a = self.config_data["servo2_lock"]
        hold_s = self.config_data["release_hold_sec"]
        auto_relock = self.config_data["auto_relock"]

        def worker():
            try:
                self.after(0, lambda: self._update_motor_display(2, rel_a))
                self.after(0, lambda: self._set_status(f"FIRE! Motor 2 Release ({rel_a:.1f} deg)"))
                self.hw.move_servo(2, rel_a, delay=SERVO_MOVE_DELAY)
                time.sleep(hold_s)
                if auto_relock:
                    self.after(0, lambda: self._update_motor_display(2, lock_a))
                    self.after(0, lambda: self._set_status(f"Motor 2 return to Lock ({lock_a:.1f} deg)"))
                    self.hw.move_servo(2, lock_a, delay=SERVO_MOVE_DELAY)
                self.after(0, lambda: self._set_status("Fire sequence complete."))
            finally:
                self.busy_fire = False
                self.after(0, lambda: self.fire_btn.config(state="normal"))

        threading.Thread(target=worker, daemon=True).start()

    # ---------- Ultrasonic 3-Second Average ----------
    def start_ultrasonic_measure(self):
        if self.measuring:
            return
        self.measuring = True
        self.measure_btn.config(state="disabled")
        self.us_progress["value"] = 0
        self.dist_label.config(text="Measuring...")
        self.us_detail_label.config(text="Sampling for 3.0 seconds...")
        self._set_status("Ultrasonic 3s average measurement started.")

        def worker():
            samples = []
            start_t = time.perf_counter()
            while True:
                elapsed = time.perf_counter() - start_t
                if elapsed >= US_DURATION_SEC:
                    break
                d = self.hw.measure_once()
                if d is not None:
                    samples.append(d)

                pct = min(100.0, (elapsed / US_DURATION_SEC) * 100.0)
                remain = max(0.0, US_DURATION_SEC - elapsed)
                self.after(
                    0,
                    lambda p=pct, r=remain, n=len(samples): self._update_us_progress(p, r, n),
                )
                time.sleep(US_INTERVAL_SEC)

            self.after(0, lambda: self._finish_us_measure(samples))

        threading.Thread(target=worker, daemon=True).start()

    def _update_us_progress(self, pct: float, remain: float, count: int):
        self.us_progress["value"] = pct
        self.us_detail_label.config(text=f"Measuring... {remain:.1f}s left ({count} samples)")

    def _finish_us_measure(self, samples):
        self.measuring = False
        self.measure_btn.config(state="normal")
        self.us_progress["value"] = 100

        if not samples:
            self.last_distance_cm = None
            self.dist_label.config(text="FAILED")
            self.us_detail_label.config(text="No valid echo. Check wiring/target.")
            self._set_status("Ultrasonic measurement failed.")
            return

        avg_cm = sum(samples) / len(samples)
        self.last_distance_cm = round(avg_cm, 2)
        self.dist_label.config(text=f"{avg_cm:.2f} cm")
        self.us_detail_label.config(
            text=f"3s Avg | n={len(samples)} | min {min(samples):.1f} - max {max(samples):.1f} cm"
        )
        self._set_status(f"Ultrasonic 3s avg: {avg_cm:.2f} cm ({len(samples)} samples)")

    # ---------- Tuning Log ----------
    def _record_trial(self):
        m1 = round(self.s1_var.get(), 1)
        us_str = f"{self.last_distance_cm:.2f}" if self.last_distance_cm is not None else "-"
        land_str = self.actual_land_var.get().strip() or "-"

        self.log_tree.insert("", 0, values=(f"{m1:.1f}", us_str, land_str))

        write_header = not os.path.exists(LOG_PATH)
        try:
            with open(LOG_PATH, "a", newline="", encoding="utf-8") as f:
                w = csv.writer(f)
                if write_header:
                    w.writerow(["timestamp", "motor1_deg", "ultrasonic_avg_cm", "actual_land_cm"])
                w.writerow([time.strftime("%Y-%m-%d %H:%M:%S"), f"{m1:.1f}", us_str, land_str])
            self._set_status(f"Logged: M1={m1:.1f} deg, US={us_str} cm, Land={land_str} cm")
        except Exception as e:
            self._set_status(f"CSV save failed: {e}")

    # ---------- Cleanup ----------
    def on_close(self):
        self.hw.cleanup()
        self.destroy()


if __name__ == "__main__":
    app = CatapultApp()
    app.mainloop()