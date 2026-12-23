# 라즈베리파이 투석기

캠의 설정 각도에 따라 착지 거리가 어떻게 달라지는지 비교하기 위해, 서보모터 제어와 거리 측정, 실험 기록을 하나의 Tkinter 화면에 담았다.

[제어 코드](final.py) · [STL 파일](models/) · [3D 시뮬레이터](simulator/index.html) · [수업 목차](../README.md)

| [베이스](models/base.stl) | [암](models/arm.stl) | [캠](models/cam.stl) | [바구니와 공](models/basket-and-balls.stl) |
| :---: | :---: | :---: | :---: |
| ![베이스](preview/base.png) | ![암](preview/arm.png) | ![캠](preview/cam.png) | ![바구니와 공](preview/basket-and-balls.png) |

## 구현 과정

**서보모터 두 개의 역할 분리**

[11주차 SG90 실습](../ch11/sg_control/sg90_control.py)에서 다룬 각도 변환을 두 서보모터에 적용했다. 한쪽은 캠의 위치를 정하고 다른 쪽은 잠금장치를 제어한다. [모터 제어 함수](final.py#L134)에서 두 모터에 보내는 PWM 제어 신호가 겹치지 않도록 잠금을 사용했다.

**센서 응답이 없을 때의 처리**

[5주차 예제](../ch05/ultrasound.py)는 초음파 센서의 신호가 바뀔 때까지 기다린다. 프로젝트에서는 [에코 신호 대기 시간](final.py#L143)을 구간별로 40ms로 제한했다. 3초 동안 수집한 값 중 2~400cm 범위의 유효한 값만 평균에 반영한다. 유효한 값이 하나도 없으면 `FAILED`를 표시한다.

**화면 갱신과 기록**

[거리 측정](final.py#L544)은 별도 스레드에서 처리하고, Tkinter의 `after()`로 진행률과 결과를 갱신한다. [실험 기록](final.py#L602)에는 마지막으로 측정한 센서 값과 사람이 입력한 착지 거리를 구분해 저장한다.

| CSV 항목 | 기록하는 값 |
| --- | --- |
| `timestamp` | 기록 버튼을 누른 시각 |
| `motor1_deg` | 캠 서보의 설정 각도(°) |
| `ultrasonic_avg_cm` | 마지막 측정에서 3초간 얻은 평균 거리(cm) |
| `actual_land_cm` | 직접 입력한 착지 거리(cm) |

## PC에서 확인하기

### Python 제어 화면

Python 3과 Tkinter가 설치된 PC에서 `catapult` 폴더를 열고 실행한다.

```bash
python final.py
```

`RPi.GPIO`를 불러올 수 없으면 창 제목에 `PC MOCK MODE`가 표시된다. **Measure Distance (3s Avg)**를 누르면 모의 거리의 평균과 표본 수가 나타난다. **Log Trial**을 누르면 같은 폴더에 `catapult_log.csv`가 생성된다. 저장한 시작 각도와 잠금 설정은 `catapult_config.json`에 남는다.

PC에서 모의 입력으로 평균 계산, 유효 표본이 없을 때의 실패 처리, CSV 기록과 설정 저장·복원을 확인했다. 이 검증은 소프트웨어 동작에 한정했다.

### 3D 시뮬레이터

[HTML 파일](simulator/index.html)을 다운로드해 WebGL을 지원하는 브라우저에서 연다. 기본 보정점 7개로 **표적 1개 자동 발사**를 선택하면 표적과 가상 착지 지점의 차이를 볼 수 있다.

시뮬레이터는 별도 모델을 내장한 Three.js 프로그램이다. 위 STL과 형상이 다르며, 라즈베리파이 제어 프로그램과 독립적으로 동작한다.
