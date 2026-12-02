#ifndef AUTOMATION_H
#define AUTOMATION_H

#include <ESP32Servo.h>

// Modos de operação
enum class OperationMode {
    AUTOMATIC,
    MANUAL
};

// Estados da movimentação do varal e da janela
enum class RackState {
    INSIDE,
    OPENING_WINDOW,
    EXTENDING_RACK,
    OUTSIDE,
    RETRACTING_RACK,
    CLOSING_WINDOW
};

// Determina a posição desejada no modo automático
bool automaticRackRequest(bool cycle_active, bool rain, bool dht_valid, float h_ext, bool previous_request);

// Atualiza a sequência de movimentação
void updateRackWindow(Servo &rack, Servo &window, bool request_outside, unsigned long now);

// Retorna o estado atual do sistema
RackState getRackState();

// Retorna a descrição textual do estado
const char* getRackStateName();

// Determina a posição desejada considerando o modo de operação
bool determineRackRequest(OperationMode mode, bool cycle_active, bool rain, bool dht_valid, 
                          float h_ext, bool previous_request, bool manual_request);

// Retorna a descrição do modo de operação
const char* getOperationModeName(OperationMode mode);

// Calcula a intensidade automática da ventoinha
float automaticFanIntensity(bool cycle_active, bool rack_inside, unsigned long indoor_minutes,
                          float h_internal, float setpoint);

// Verifica a conclusão da assistência interna
bool dryingAssistanceComplete(bool cycle_active, bool rack_inside, unsigned long indoor_minutes,
                              float h_internal, float setpoint);

// Verifica a condição de umidade elevada
bool humidityAlert(float h_internal);

#endif