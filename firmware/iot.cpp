#include "iot.h"
#include "blynk_ca.h"

#include <Arduino.h>
#include <WiFi.h>
#include <WiFiClientSecure.h>
#include <PubSubClient.h>
#include <time.h>
#include <cstring>

namespace {
  // Configurações Wi-Fi
  const char* WIFI_SSID = "Wokwi-GUEST";
  const char* WIFI_PASSWORD = "";

  // Configurações MQTT
  const char* MQTT_SERVER = "ny3.blynk.cloud";
  const int MQTT_PORT = 8883;

  const char* MQTT_CLIENT_ID = "DryHomeESP32";
  const char* MQTT_USERNAME = "device";

  String auth_token = "";
  bool receiving_token = false;

  // Intervalos de comunicação (ms)
  const unsigned long WIFI_RETRY_INTERVAL = 10000;
  const unsigned long MQTT_RETRY_INTERVAL = 10000;
  const unsigned long PUBLISH_INTERVAL = 2000;

  unsigned long last_wifi_attempt = 0;
  unsigned long last_mqtt_attempt = 0;
  unsigned long last_publish = 0;

  bool previous_wifi_connected = false;

  // Clientes de comunicação
  WiFiClientSecure secure_client;
  PubSubClient mqtt_client(secure_client);

  IoTCommandHandler command_handler = nullptr;

  // Inicia uma tentativa de conexão Wi-Fi
  void connectWiFi() {
    last_wifi_attempt = millis();

    Serial.println("Conectando ao Wi-Fi...");

    WiFi.begin(WIFI_SSID, WIFI_PASSWORD, 6);
  }

  // Recebe mensagens MQTT
  void mqttCallback(char* topic, byte* payload, unsigned int length) {
    const char* prefix = "downlink/ds/";

    // Processa somente mensagens dos Datastreams
    if (strncmp(topic, prefix, strlen(prefix)) != 0) {
      return;
    }

    const char* name = topic + strlen(prefix);

    // Todos os comandos utilizam valores inteiros
    if (length == 0 || length > 3) {
      return;
    }

    int value = 0;

    for (unsigned int i = 0; i < length; i++) {
      if (payload[i] < '0' || payload[i] > '9') {
        return;
      }

      value = value * 10 + (payload[i] - '0');
    }

    Serial.print("Comando MQTT: ");
    Serial.print(name);
    Serial.print(" = ");
    Serial.println(value);

    if (command_handler != nullptr) {
      command_handler(name, value);
    }
  }

  // Inicia uma tentativa de conexão MQTT
  void connectMQTT() {
    last_mqtt_attempt = millis();

    Serial.println("Conectando ao Blynk via MQTT...");

    if (mqtt_client.connect(MQTT_CLIENT_ID, MQTT_USERNAME, auth_token.c_str())) {
      Serial.println("MQTT conectado!");

      mqtt_client.subscribe("downlink/#");
    } else {
      Serial.print("Falha na conexao MQTT. Codigo: ");
      Serial.println(mqtt_client.state());

      // Diagnóstico da conexão TLS
      char error_buffer[256] = {};

      int tls_error = secure_client.lastError(error_buffer, sizeof(error_buffer));

      Serial.print("Codigo TLS: ");
      Serial.println(tls_error);

      Serial.print("Detalhes TLS: ");
      Serial.println(error_buffer);
    }
  }
}

// Inicializa a comunicação IoT
void setupIoT(IoTCommandHandler handler) {
  command_handler = handler;
  WiFi.mode(WIFI_STA);

  // Configuração da conexão TLS
  secure_client.setCACert(BLYNK_CA_CERT);
  secure_client.setHandshakeTimeout(15);

  // Configuração MQTT
  mqtt_client.setServer(MQTT_SERVER, MQTT_PORT);
  mqtt_client.setCallback(mqttCallback);

  mqtt_client.setKeepAlive(45);
  mqtt_client.setSocketTimeout(3);
  mqtt_client.setBufferSize(1024);

  connectWiFi();
}

// Verifica a conexão Wi-Fi
bool isWiFiConnected() {

  return WiFi.status() == WL_CONNECTED;
}

// Verifica a conexão MQTT
bool isMQTTConnected() {

  return mqtt_client.connected();
}

// Recebe o Auth Token durante a execução
bool handleIoTSerial(char command) {

  if (!receiving_token && command == 't') {
    receiving_token = true;
    auth_token = "";

    return true;
  }

  if (!receiving_token) {
    return false;
  }

  if (command == '!') {
    receiving_token = false;

    if (auth_token.length() > 0) {
      Serial.println("Auth Token recebido.");
    }

    return true;
  }

  if (command != '\r' && command != '\n') {
    if (auth_token.length() < 80) {
      auth_token += command;
    }
  }

  return true;
}

// Atualiza a comunicação IoT
void updateIoT() {

  bool wifi_connected = isWiFiConnected();

  // Monitora a conexão Wi-Fi
  if (wifi_connected != previous_wifi_connected) {
    previous_wifi_connected = wifi_connected;

    if (wifi_connected) {
      Serial.println("Wi-Fi conectado!");

      Serial.print("Endereco IP: ");
      Serial.println(WiFi.localIP());

      // Sincroniza o relógio para validação TLS
      configTime(0, 0, "pool.ntp.org");

    } else {
      Serial.println("Wi-Fi desconectado!");
    }
  }

  // Reconexão Wi-Fi
  if (!wifi_connected) {
    if (millis() - last_wifi_attempt >= WIFI_RETRY_INTERVAL) {
      connectWiFi();
    }

    return;
  }

  // Aguarda o token e a sincronização do relógio
  if (auth_token.length() == 0 || receiving_token || time(nullptr) < 1700000000) {
    return;
  }

  // Reconexão MQTT
  if (!isMQTTConnected()) {
    if (millis() - last_mqtt_attempt >= MQTT_RETRY_INTERVAL) {
      connectMQTT();
    }

    return;
  }

  // Processa as mensagens MQTT
  mqtt_client.loop();
}
// Publica todos os Datastreams em uma única mensagem
void publishIoT(const IoTData &data) {

  if (!isMQTTConnected()) {
    return;
  }

  if (millis() - last_publish < PUBLISH_INTERVAL) {
    return;
  }

  last_publish = millis();

  char payload[768];

  int length = snprintf(
    payload,
    sizeof(payload),
    "{"
      "\"UmidadeInterna\":%.2f,"
      "\"UmidadeExterna\":%.2f,"
      "\"Setpoint\":%d,"
      "\"Erro\":%.2f,"
      "\"Desumidificador\":%.2f,"
      "\"Ventoinha\":%d,"
      "\"Chuva\":%d,"
      "\"EstadoVaral\":\"%s\","
      "\"EstadoJanela\":\"%s\","
      "\"Modo\":%d,"
      "\"CicloAtivo\":%d,"
      "\"ComandoVaral\":%d,"
      "\"ComandoCiclo\":%d,"
      "\"VentoinhaManual\":%d,"
      "\"DesumidificadorManual\":%d,"
      "\"TempoInterno\":%lu,"
      "\"AlertaUmidade\":%d,"
      "\"CicloConcluido\":%d"
    "}",

    data.h_internal,
    data.h_ext,
    data.setpoint,
    data.error,
    data.dehumidifier,
    static_cast<int>(data.fan),
    data.rain,
    data.rack_state,
    data.window_state,
    data.mode,
    data.cycle_active,
    data.rack_request,
    data.cycle_active,
    data.manual_fan,
    data.manual_dehumidifier,
    data.indoor_minutes,
    data.humidity_alert,
    data.cycle_complete
  );

  // Verifica se a mensagem cabe no buffer
  if (length < 0 || length >= static_cast<int>(sizeof(payload))) {
    Serial.println("Erro no tamanho da mensagem MQTT");
    return;
  }

  if (mqtt_client.publish("batch_ds", payload)) {
    Serial.println("MQTT - Telemetria publicada");
  } else {
    Serial.println("Falha na publicacao MQTT");
  }
}