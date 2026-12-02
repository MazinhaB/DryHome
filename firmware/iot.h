#ifndef IOT_H
#define IOT_H

// Dados de monitoramento do DryHome
struct IoTData {
  float h_internal;
  float h_ext;
  int setpoint;
  float error;
  float dehumidifier;
  float fan;
  bool rain;

  const char* rack_state;
  const char* window_state;

  int mode;
  bool cycle_active;
  unsigned long indoor_minutes;
  bool humidity_alert;
  bool cycle_complete;

  bool rack_request;
  bool manual_fan;
  bool manual_dehumidifier;
};

// Função responsável pelo tratamento dos comandos
typedef void (*IoTCommandHandler)(const char* name, int value);

// Inicializa a comunicação IoT
void setupIoT(IoTCommandHandler handler);

// Atualiza as conexões
void updateIoT();

// Publica os dados de monitoramento
void publishIoT(const IoTData &data);

// Verifica as conexões
bool isWiFiConnected();
bool isMQTTConnected();

// Recebe a credencial durante a execução
bool handleIoTSerial(char command);

#endif