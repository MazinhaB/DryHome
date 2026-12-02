#include <ESP32Servo.h>
#include <DHTesp.h>
#include "plant.h"
#include "fuzzy.h"
#include "automation.h"
#include "iot.h"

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

// Gerenciamento do ciclo de secagem
bool cycle_complete = false;

unsigned long indoor_minutes = 0;

// Intensidade atual da ventoinha
float fan_intensity = 0.0f;

// Comandos manuais dos atuadores
bool manual_fan_enabled = false;
bool manual_dehumidifier_enabled = false;

// Variáveis da automação
bool request_outside = false;
RackState previous_rack_state = RackState::INSIDE;
// Modo de operação
OperationMode operation_mode = OperationMode::AUTOMATIC;
// Solicitação manual da posição do varal
bool manual_request_outside = false;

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

// Variáveis da planta matemática
float h_internal = 70.0;
float u = 0.0;
float d = 0.0;

// Variáveis do controlador Fuzzy
float previous_error = 0.0;
float delta_error = 0.0;
bool first_control_update = true;

// Intervalo de atualização da planta (ms)
const unsigned long PLANT_INTERVAL = 1000;
unsigned long last_plant_update = 0;
unsigned long simulated_minutes = 0;

// Modo de coleta de dados experimentais
const bool CSV_MODE = false;

// Detecta quando os botões são pressionados (com debounce)
bool buttonPressed(int pin, bool &previous, bool &stable, unsigned long &last_change) {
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

// Inicia um novo ciclo de secagem
void startDryingCycle() {

  if (cycle_active) {
    return;
  }

  cycle_active = true;
  cycle_complete = false;

  indoor_minutes = 0;

  digitalWrite(PIN_CYCLE_COMPLETE, LOW);

  if (!CSV_MODE) {
    Serial.println("Ciclo de secagem iniciado!");
  }
}


// Encerra o ciclo de secagem
void stopDryingCycle(bool completed) {

  if (!cycle_active) {
    return;
  }

  cycle_active = false;
  cycle_complete = completed;

  manual_fan_enabled = false;
  fan_intensity = 0.0f;

  setIntensity(PIN_FAN, 0);

  digitalWrite(PIN_CYCLE_COMPLETE, completed ? HIGH : LOW);

  if (!CSV_MODE) {
    if (completed) {
      Serial.println("Ciclo de secagem assistida concluido. Verifique suas roupas.");
    } else {
      Serial.println("Ciclo de secagem encerrado manualmente.");
    }
  }
}

// Processa comandos recebidos pelo Blynk
void handleRemoteCommand(const char* name, int value) {

  // Verifica diretamente o detector de chuva
  bool rain = digitalRead(PIN_RAIN) == HIGH;

  // Ajuste remoto do setpoint
  if (strcmp(name, "Setpoint") == 0) {
    SP_NOW = constrain(value, MIN_SP, MAX_SP);

    return;
  }

  // Os demais comandos são binários
  if (value != 0 && value != 1) {
    return;
  }

  // Seleção do modo de operação
  if (strcmp(name, "Modo") == 0) {
    if (value == 0) {
      operation_mode = OperationMode::AUTOMATIC;
    } else if (operation_mode != OperationMode::MANUAL) {
      operation_mode = OperationMode::MANUAL;
      manual_request_outside = request_outside;
    }
  }

  // Comando da posição do varal
  else if (strcmp(name, "ComandoVaral") == 0) {
    if (operation_mode == OperationMode::MANUAL) {
      manual_request_outside = value == 1 && !rain;
    }
  }

  // Início ou encerramento do ciclo
  else if (strcmp(name, "ComandoCiclo") == 0) {
    if (value == 1) {
      startDryingCycle();
    } else {
      stopDryingCycle(false);
    }
  }

  // Controle manual da ventoinha
  else if (strcmp(name, "VentoinhaManual") == 0) {
    if (operation_mode == OperationMode::MANUAL) {
      manual_fan_enabled = value == 1;
    }
  }

  // Controle manual do desumidificador
  else if (strcmp(name, "DesumidificadorManual") == 0) {
    if (operation_mode == OperationMode::MANUAL) {
      manual_dehumidifier_enabled = value == 1;
    }
  }
}

// Retorna a posição ou movimentação do varal
const char* rackStatusName() {

  switch (getRackState()) {
    case RackState::INSIDE:
    case RackState::OPENING_WINDOW:
    case RackState::CLOSING_WINDOW:
      return "Recolhido";

    case RackState::EXTENDING_RACK:
      return "Estendendo";

    case RackState::OUTSIDE:
      return "Estendido";

    case RackState::RETRACTING_RACK:
      return "Recolhendo";

    default:
      return "Desconhecido";
  }
}

// Retorna a posição ou movimentação da janela
const char* windowStatusName() {
  switch (getRackState()) {
    case RackState::INSIDE:
      return "Fechada";

    case RackState::OPENING_WINDOW:
      return "Abrindo";

    case RackState::EXTENDING_RACK:
    case RackState::OUTSIDE:
    case RackState::RETRACTING_RACK:
      return "Aberta";

    case RackState::CLOSING_WINDOW:
      return "Fechando";

    default:
      return "Desconhecido";
  }
}

void setup() {
  Serial.begin(115200);

  // Cabeçalho dos dados experimentais
  if (CSV_MODE) {
    Serial.println("tempo,ur_interna,ur_externa,setpoint,erro,atuacao,evaporacao");
  }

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

  // Inicializa a comunicação IoT
  setupIoT(handleRemoteCommand);
}

void loop() {
  // Processa conexões e comandos remotos
  updateIoT();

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

  // Início do ciclo pelo botão
  if (start) {
    startDryingCycle();
  }

  // Comandos temporários para validação dos modos
  if (Serial.available() > 0) {
    char command = Serial.read();

    if (!handleIoTSerial(command)) {
      switch (command) {
        case 'a':
          operation_mode = OperationMode::AUTOMATIC;
          Serial.println("Modo automatico selecionado");
          break;

        case 'm':
          operation_mode = OperationMode::MANUAL;

          // Preserva a posição desejada durante a troca de modo
          manual_request_outside = request_outside;

          Serial.println("Modo manual selecionado");
          break;

        case 'e':
          if (operation_mode == OperationMode::MANUAL) {
            if (!rain) {
              manual_request_outside = true;
              Serial.println("Extensao solicitada");
            } else {
              Serial.println("Extensao bloqueada: chuva");
            }
          }
          break;

        case 'r':
          if (operation_mode == OperationMode::MANUAL) {
            manual_request_outside = false;
            Serial.println("Recolhimento solicitado");
          }
          break;

        case 's':
          startDryingCycle();
          break;

        case 'x':
          stopDryingCycle(false);
          break;

        case 'f':
          if (operation_mode == OperationMode::MANUAL) {
            manual_fan_enabled = !manual_fan_enabled;

            Serial.print("Ventoinha manual: ");
            Serial.println(manual_fan_enabled ? "Ligada" : "Desligada");
          }
          break;

        case 'd':
          if (operation_mode == OperationMode::MANUAL) {
            manual_dehumidifier_enabled = !manual_dehumidifier_enabled;

            Serial.print("Controle Fuzzy manual: ");
            Serial.println(manual_dehumidifier_enabled ? "Habilitado" : "Desabilitado");
          }
          break;
      }
    }
  }

  // Cancela solicitações manuais de extensão em caso de chuva
  if (rain) {
    manual_request_outside = false;
  }

  // Limpa os comandos manuais no modo automático
  if (operation_mode == OperationMode::AUTOMATIC) {
    manual_request_outside = false;
    manual_fan_enabled = false;
    manual_dehumidifier_enabled = false;
  }

  // Determina a posição desejada do varal
  request_outside = determineRackRequest(operation_mode, cycle_active, rain, dht_valid, h_ext, request_outside, manual_request_outside);

  // Atualiza a movimentação do varal e da janela
  updateRackWindow(servo_rack, servo_window, request_outside, millis());

  // Monitora alterações no estado da automação
  RackState rack_state = getRackState();

  // Verifica se o varal está completamente recolhido
  bool rack_inside = getRackState() == RackState::INSIDE;

  // Verifica a habilitação do controle Fuzzy
  bool fuzzy_enabled;

  if (operation_mode == OperationMode::AUTOMATIC) {
    fuzzy_enabled = rack_inside;
  } else {
    fuzzy_enabled = manual_dehumidifier_enabled;
  }

  // Desabilitação do controlador Fuzzy
  if (!fuzzy_enabled) {
    if (u != 0.0f) {
      u = 0.0f;
      setIntensity(PIN_DEHUMIDIFIER, u);
    }
    previous_error = 0.0f;
    delta_error = 0.0f;
    first_control_update = true;
  }

  if (rack_state != previous_rack_state) {
    previous_rack_state = rack_state;

    if (!CSV_MODE) {
      Serial.print("Status da automacao: ");
      Serial.println(getRackStateName());
      Serial.println("------------------------");
    }
  }
  // Atualização do Serial Monitor
  if (!CSV_MODE && (rain != RAIN_STATE || abs(h_ext - UR_STATE) >= UR_TOLERANCE || abs(d_initial - D_STATE) >= D_TOLERANCE ||
      SP_STATE != SP_NOW || first_dht_read)) {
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

  // Atualização periódica da planta matemática
  if (dht_valid && millis() - last_plant_update >= PLANT_INTERVAL) {
    last_plant_update = millis();

    // Erro de umidade antes da atualização da planta
    float control_error = h_internal - SP_NOW;

    // Controle Fuzzy
    if (fuzzy_enabled) {
      if (first_control_update) {
        delta_error = 0.0f;
        first_control_update = false;
      } else {
        delta_error = control_error - previous_error;
      }

      u = calculateFuzzyControl(control_error, delta_error, u);

      setIntensity(PIN_DEHUMIDIFIER, u);

      previous_error = control_error;
    }

    // Perturbação causada pela evaporação das roupas
    if (cycle_active && rack_inside) {
      d = calculateDisturbance(d_initial, indoor_minutes);
      indoor_minutes++;
    } else {
      d = 0.0f;
    }

    // Atualização da planta
    h_internal = updatePlant(h_internal, h_ext, u, d);

    simulated_minutes++;

    // Erro após a atualização da planta
    float error = h_internal - SP_NOW;

    // Verifica a conclusão automática da assistência
    if (operation_mode == OperationMode::AUTOMATIC &&
        dryingAssistanceComplete(cycle_active, rack_inside, indoor_minutes, h_internal, SP_NOW)) {
      stopDryingCycle(true);
    }

    // Coleta de dados experimentais
    if (CSV_MODE) {
      Serial.print(simulated_minutes);
      Serial.print(",");
      Serial.print(h_internal, 3);
      Serial.print(",");
      Serial.print(h_ext, 3);
      Serial.print(",");
      Serial.print(SP_NOW);
      Serial.print(",");
      Serial.print(error, 3);
      Serial.print(",");
      Serial.print(u, 3);
      Serial.print(",");
      Serial.println(d, 4);
    } else {
      Serial.print("Tempo simulado: ");
      Serial.print(simulated_minutes);
      Serial.println(" min");

      Serial.print("Tempo de secagem interna: ");
      Serial.print(indoor_minutes);
      Serial.println(" min");

      Serial.print("Modo: ");
      Serial.println(getOperationModeName(operation_mode));

      Serial.print("Ciclo ativo: ");
      Serial.println(cycle_active ? "Sim" : "Nao");

      Serial.print("Umidade interna: ");
      Serial.print(h_internal, 3);
      Serial.println("%");

      Serial.print("Erro atual: ");
      Serial.print(error, 3);
      Serial.println(" p.p.");

      Serial.print("Controle Fuzzy: ");
      Serial.println(fuzzy_enabled ? "Habilitado" : "Desabilitado");

      Serial.print("Intensidade do desumidificador: ");
      Serial.print(u, 2);
      Serial.println("%");

      Serial.print("Perturbacao de evaporacao: ");
      Serial.print(d, 4);
      Serial.println(" p.p./amostra");

      Serial.println("------------------------");
    }
  }

  // Determina a intensidade desejada da ventoinha
  float desired_fan = 0.0f;

  if (rack_inside) {
    if (operation_mode == OperationMode::AUTOMATIC) {
      desired_fan = automaticFanIntensity(cycle_active, rack_inside, indoor_minutes, h_internal, SP_NOW);
    } else {
      desired_fan = manual_fan_enabled ? 100.0f : 0.0f;
    }
  }

  // Atualiza a ventoinha somente quando necessário
  if (desired_fan != fan_intensity) {
    fan_intensity = desired_fan;

    setIntensity(PIN_FAN, fan_intensity);

    if (!CSV_MODE) {
      Serial.print("Intensidade da ventoinha: ");
      Serial.print(fan_intensity, 1);
      Serial.println("%");
    }
  }

  // Indicador de umidade elevada
  digitalWrite(PIN_HUMIDITY_ALERT, humidityAlert(h_internal) ? HIGH : LOW);

  // Envia os dados de monitoramento ao Blynk
  if (dht_valid) {
    IoTData data;

    data.h_internal = h_internal;
    data.h_ext = h_ext;
    data.setpoint = SP_NOW;
    data.error = h_internal - SP_NOW;

    data.dehumidifier = u;
    data.fan = fan_intensity;
    data.rain = rain;

    data.rack_state = rackStatusName();
    data.window_state = windowStatusName();

    data.mode = operation_mode == OperationMode::AUTOMATIC ? 0 : 1;

    data.cycle_active = cycle_active;
    data.indoor_minutes = indoor_minutes;

    data.humidity_alert = humidityAlert(h_internal);
    data.cycle_complete = cycle_complete;

    data.rack_request = manual_request_outside;
    data.manual_fan = manual_fan_enabled;
    data.manual_dehumidifier = manual_dehumidifier_enabled;

    publishIoT(data);
  }
}
