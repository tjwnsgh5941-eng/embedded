#include <stdio.h>
int main() 
{
    char name[] = "구임수";
    int height = 200;
    int weight = 100;
    float height_m;
    float bmi;

    height_m = height / 100.0;
    bmi = weight / (height_m * height_m);

    printf("%s님의 키는 %d cm이고 몸무게는 %d kg 입니다.\n", name, height, weight);
    printf("BMI 지수는 %.1f 입니다.\n", bmi);

    return 0;
}