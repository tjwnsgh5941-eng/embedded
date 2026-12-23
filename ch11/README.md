# 11주차 · Flask 웹 화면에서 LED와 서보모터 제어

[LED 제어](led_control/led_control.py)는 웹 요청의 `led` 값에 따라 GPIO 출력을 바꾼다. [SG90 제어](sg_control/sg90_control.py)는 좌우 버튼을 누를 때마다 목표 각도를 10°씩 변경하고 0~180° 범위에서 PWM 듀티비로 변환한다.

[전체 실습 목차](../README.md)
