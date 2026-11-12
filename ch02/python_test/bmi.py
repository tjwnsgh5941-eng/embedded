name = "구임수"
height = 200
weight = 100

height_m = height / 100
bmi = weight / (height_m * height_m)

print(f"{name}님의 키는 {height} cm이고 몸무게는 {weight} kg 입니다.")
print(f"BMI 지수는 {bmi:.1f} 입니다.")