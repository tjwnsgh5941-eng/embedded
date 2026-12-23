# 임베디드시스템 실습

Raspberry Pi에서 GPIO 입출력과 센서 통신을 실습하고, Tkinter와 Flask로 하드웨어를 제어하는 화면을 만들었다.

## 주차별 실습

| 주차 | 실습 주제 | 소스 |
| --- | --- | --- |
| 2주차 | [C와 Python으로 BMI 계산](ch02/) | [C](ch02/c_test/bmi.c) · [Python](ch02/python_test/bmi.py) |
| 3주차 | [GPIO 버튼 입력과 4비트 LED 카운터](ch03/) | [버튼](ch03/button.py) · [카운터](ch03/led.py) |
| 5주차 | [버튼 상태 감지와 초음파 거리 측정](ch05/) | [버튼](ch05/buttontoggle.py) · [부저](ch05/buzer.py) · [거리 측정](ch05/ultrasound.py) |
| 6주차 | [Tkinter 거리 표시와 PWM 부저 제어](ch06/) | [거리 표시](ch06/gui.py) · [부저](ch06/PWM2.py) |
| 7주차 | [DC 모터 구동과 UART 명령 처리](ch07/) | [DC 모터](ch07/DC1.py) · [UART](ch07/ONOFF.py) |
| 9주차 | [SPI로 ADC 값 읽기와 전압 환산](ch09/) | [SPI](ch09/test_SPI.py) |
| 10주차 | [카메라 영상 출력과 얼굴 특징점 검출](ch10/) | [카메라](ch10/test5.py) · [특징점](ch10/test6.py) |
| 11주차 | [Flask 웹 화면에서 LED와 서보모터 제어](ch11/) | [LED](ch11/led_control/led_control.py) · [SG90](ch11/sg_control/sg90_control.py) |

## 기말 프로젝트 · [라즈베리파이 투석기](catapult/)

서보모터 두 개로 캠과 잠금장치를 각각 제어하고, 초음파 센서가 측정한 거리와 직접 확인한 착지 거리를 한 줄의 CSV 기록으로 남기는 프로그램을 만들었다.

[프로젝트 소개](catapult/) · [Python 제어 코드](catapult/final.py) · [3D 모델](catapult/models/) · [시뮬레이터](catapult/simulator/index.html)
