// FSR 4개: A0~A3, 진동 모터 드라이버 입력: D9
// 센서값 CSV 출력: tl,tr,bl,br, vibrationPWM
const int motorPin = 9;
const int fsrPins[4] = {A0,A1,A2,A3};
const unsigned long HOLD_MS = 30000;
unsigned long outsideSince = 0;
const float LIMIT = 0.22;

void setup() {
  Serial.begin(115200);
  pinMode(motorPin, OUTPUT);
}

void loop() {
  int v[4];
  long total = 0;
  for (int i=0;i<4;i++) { v[i] = analogRead(fsrPins[i]); total += v[i]; }
  float x = 0, y = 0;
  if (total > 0) {
    x = (-v[0] + v[1] - v[2] + v[3]) / (float)total;
    y = ( v[0] + v[1] - v[2] - v[3]) / (float)total;
  }
  float radius = sqrt(x*x + y*y);
  unsigned long now = millis();
  int pwm = 0;
  if (radius > LIMIT) {
    if (outsideSince == 0) outsideSince = now;
    unsigned long elapsed = now - outsideSince;
    if (elapsed >= HOLD_MS) pwm = 100 + (int)min(155UL, (elapsed-HOLD_MS)/1000*5);
  } else {
    outsideSince = 0;
  }
  analogWrite(motorPin, pwm);
  Serial.print(v[0]);Serial.print(",");Serial.print(v[1]);Serial.print(",");
  Serial.print(v[2]);Serial.print(",");Serial.print(v[3]);Serial.print(",");
  Serial.println(pwm);
  delay(20);
}
