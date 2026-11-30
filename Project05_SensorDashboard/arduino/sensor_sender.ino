// Arduino Uno: A0=온도(서미스터 모듈 출력), A1=조도(CdS 분압), A2=압력 센서 출력
// 100Hz 주기로 "timestamp,temp,light,pressure" CSV 문자열 전송
const unsigned long PERIOD_MS = 10;
unsigned long lastSend = 0;

void setup() {
  Serial.begin(115200);
}

void loop() {
  unsigned long now = millis();
  if (now - lastSend >= PERIOD_MS) {
    lastSend = now;
    int temperatureRaw = analogRead(A0);
    int lightRaw = analogRead(A1);
    int pressureRaw = analogRead(A2);
    Serial.print(now); Serial.print(",");
    Serial.print(temperatureRaw); Serial.print(",");
    Serial.print(lightRaw); Serial.print(",");
    Serial.println(pressureRaw);
  }
}
