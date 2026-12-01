#include <ESP32Servo.h>
#include <DHTesp.h>

// GPIOs
const int PIN_POT = 34;
const int PIN_RAIN = 35;
const int PIN_START = 25;
const int PIN_SP_UP = 33;
const int PIN_SP_DOWN = 32;
const int PIN_SERVO_RACK = 19;
const int PIN_SERVO_WINDOW = 18;
const int PIN_FAN = 27;
const int PIN_DEHUMIDIFIER = 14;
const int PIN_HUMIDITY_ALERT = 13;
const int PIN_CYCLE_COMPLETE = 12;
const int PIN_DHT = 23;

// Configuração do setpoint
const int MIN_SP = 30;
const int MAX_SP = 60;
const int INITIAL_SP = 50;

// Tolerâncias para atualização do Serial Monitor
const float UR_TOLERANCE = 0.5;
const float D_TOLERANCE = 0.005;

// Amplitude máxima da perturbação de evaporação
const float MAX_DISTURBANCE = 0.4;

// Intervalo entre leituras do DHT22 (ms)
const unsigned long DHT_INTERVAL = 2000;

// Estados das variáveis monitoradas
float UR_STATE = 70.0;
float D_STATE = -1.0;
bool RAIN_STATE = false;
int SP_STATE = INITIAL_SP;
int SP_NOW = INITIAL_SP;

// Configuração do debounce
const unsigned long DEBOUNCE_TIME = 20;

// Última leitura dos botões
bool previous_start = false;
bool previous_sp_up = false;
bool previous_sp_down = false;

// Estados estáveis dos botões
bool stable_start = false;
bool stable_sp_up = false;
bool stable_sp_down = false;

// Instante da última alteração de cada botão
unsigned long last_change_start = 0;
unsigned long last_change_sp_up = 0;
unsigned long last_change_sp_down = 0;

// Estado do ciclo de secagem
bool cycle_active = false;

// Servomotores
Servo servo_rack;
Servo servo_window;

const int RACK_INSIDE = 0;
const int RACK_OUTSIDE = 90;
const int WINDOW_CLOSED = 0;
const int WINDOW_OPEN = 90;

// Sensor de umidade externa
DHTesp dht;

float h_ext = 70.0;
bool dht_valid = false;
unsigned long last_dht_read = 0;

// Detecta quando os botões são pressionados (com debounce)
bool buttonPressed(int pin, bool &previous,
                   bool &stable, unsigned long &last_change) {

  bool current = digitalRead(pin) == LOW;

  if (current != previous) {
    last_change = millis();
    previous = current;
  }

  if (millis() - last_change >= DEBOUNCE_TIME) {
    if (current != stable) {
      stable = current;

      if (stable) {
        return true;
      }
    }
  }

  return false;
}

// Ajusta a intensidade dos atuadores por PWM
void setIntensity(int pin, float intensity) {
  intensity = constrain(intensity, 0.0f, 100.0f);

  int pwm = round(intensity * 255.0 / 100.0);

  analogWrite(pin, pwm);
}

void setup() {
  Serial.begin(115200);

  // Potenciômetro de evaporação
  pinMode(PIN_POT, INPUT);
  analogReadResolution(8);

  // Detector de chuva
  pinMode(PIN_RAIN, INPUT);

  // Botões de comando
  pinMode(PIN_START, INPUT_PULLUP);
  pinMode(PIN_SP_UP, INPUT_PULLUP);
  pinMode(PIN_SP_DOWN, INPUT_PULLUP);

  // Servomotores
  servo_rack.setPeriodHertz(50);
  servo_window.setPeriodHertz(50);

  servo_rack.attach(PIN_SERVO_RACK);
  servo_window.attach(PIN_SERVO_WINDOW);

  servo_rack.write(RACK_INSIDE);
  servo_window.write(WINDOW_CLOSED);

  // Ventoinha e desumidificador
  pinMode(PIN_FAN, OUTPUT);
  pinMode(PIN_DEHUMIDIFIER, OUTPUT);

  // Atuadores inicialmente desligados
  setIntensity(PIN_FAN, 0);
  setIntensity(PIN_DEHUMIDIFIER, 0);

  // LEDs de status
  pinMode(PIN_HUMIDITY_ALERT, OUTPUT);
  pinMode(PIN_CYCLE_COMPLETE, OUTPUT);

  // LEDs de status inicialmente desligados
  digitalWrite(PIN_HUMIDITY_ALERT, LOW);
  digitalWrite(PIN_CYCLE_COMPLETE, LOW);

  // Sensor DHT22
  dht.setup(PIN_DHT, DHTesp::DHT22);
  last_dht_read = millis();
}

void loop() {
  // Leitura da amplitude da perturbação de evaporação
  int adcValue = analogRead(PIN_POT);
  float d_initial = adcValue * MAX_DISTURBANCE / 255.0;

  // Leitura periódica da umidade externa
  bool first_dht_read = false;

  if (millis() - last_dht_read >= DHT_INTERVAL) {
    last_dht_read = millis();

    float humidity = dht.getHumidity();

    if (!isnan(humidity) && humidity >= 0 && humidity <= 100) {
      h_ext = humidity;

      first_dht_read = !dht_valid;
      dht_valid = true;
    }
  }

  // Leitura do detector de chuva
  bool rain = digitalRead(PIN_RAIN) == HIGH;

  // Leitura dos botões com debounce
  bool start = buttonPressed(PIN_START, previous_start, stable_start, last_change_start);
  bool sp_up = buttonPressed(PIN_SP_UP, previous_sp_up, stable_sp_up, last_change_sp_up);
  bool sp_down = buttonPressed(PIN_SP_DOWN, previous_sp_down, stable_sp_down, last_change_sp_down);

  // Ajuste do setpoint
  if (sp_up && SP_NOW < MAX_SP) {
    SP_NOW++;
  } else if (sp_down && SP_NOW > MIN_SP) {
    SP_NOW--;
  }

  // Início do ciclo de secagem
  if (start && !cycle_active) {
    cycle_active = true;
    Serial.println("Ciclo de secagem iniciado!");
  }

  // Atualização do Serial Monitor
  if (rain != RAIN_STATE || abs(h_ext - UR_STATE) >= UR_TOLERANCE || 
      abs(d_initial - D_STATE) >= D_TOLERANCE || SP_STATE != SP_NOW || first_dht_read) {
    RAIN_STATE = rain;
    UR_STATE = h_ext;
    D_STATE = d_initial;
    SP_STATE = SP_NOW;

    Serial.print("Umidade externa: ");

    if (dht_valid) {
      Serial.print(h_ext, 2);
      Serial.println("%");
    } else {
      Serial.println("Aguardando leitura do DHT22");
    }

    Serial.print("Amplitude da perturbacao: ");
    Serial.print(d_initial, 3);
    Serial.println(" p.p./amostra");

    Serial.print("Chuva: ");
    Serial.println(rain ? "Sim" : "Nao");

    Serial.print("Setpoint: ");
    Serial.print(SP_NOW);
    Serial.println("%");

    Serial.println("------------------------");
  }
}
