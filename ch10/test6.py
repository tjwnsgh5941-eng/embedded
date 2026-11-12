import os
import sys
from pathlib import Path

import cv2
import dlib

BASE = Path(__file__).resolve().parent
PREDICTOR_PATH = BASE / "shape_predictor_68_face_landmarks.dat"
IMAGE_PATH = Path("/home/junho/picture1.png") #입력파일
OUTPUT_PATH = BASE / "output.jpg" #출력파일

if not PREDICTOR_PATH.exists():
    sys.exit(f"랜드마크 모델 파일이 없습니다: {PREDICTOR_PATH}")

detector = dlib.get_frontal_face_detector()
predictor = dlib.shape_predictor(str(PREDICTOR_PATH))

image = cv2.imread(str(IMAGE_PATH))
if image is None:
    sys.exit(f"이미지를 읽을 수 없습니다: {IMAGE_PATH}")
gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)

rects = detector(gray, 0)
print(f"검출된 얼굴 수: {len(rects)}")

for rect in rects:
    shape = predictor(gray, rect)
    for p in shape.parts():
        cv2.circle(image, (p.x, p.y), 2, (0, 255, 0), -1)

cv2.imwrite(str(OUTPUT_PATH), image)
print(f"결과 저장: {OUTPUT_PATH}")

if os.environ.get("DISPLAY") or os.environ.get("WAYLAND_DISPLAY"):
    # 사진 크기를 더 작게 조절 (예: 가로 500픽셀 기준)
    height, width = image.shape[:2]
    new_width = 500
    new_height = int(height * (new_width / width))
    resized_image = cv2.resize(image, (new_width, new_height))
    
    # 창 크기를 마우스로 조절할 수 있도록 설정
    cv2.namedWindow("Output", cv2.WINDOW_NORMAL)
    
    cv2.imshow("Output", resized_image)
    cv2.waitKey(0)
    cv2.destroyAllWindows()