#include "automation.h"

namespace {
    // Posições dos servomotores
    const int RACK_INSIDE = 0;
    const int RACK_OUTSIDE = 90;

    const int WINDOW_CLOSED = 0;
    const int WINDOW_OPEN = 90;

    // Parâmetros da assistência interna
    const unsigned long ASSISTANCE_MINUTES = 480;

    const float DRYING_TOLERANCE = 3.0f;
    const float HUMIDITY_ALERT_LIMIT = 60.0f;

    const float FAN_HIGH = 100.0f;
    const float FAN_MEDIUM = 60.0f;

    // Tempo de movimentação dos servomotores (ms)
    const unsigned long MOVEMENT_TIME = 1000;

    // Limites de umidade externa com histerese
    const float UR_EXT_RETRACT = 80.0f;
    const float UR_EXT_EXTEND = 70.0f;

    // Estado inicial do sistema
    RackState current_state = RackState::INSIDE;

    // Instante de início do movimento
    unsigned long movement_start = 0;

    // Altera o estado da máquina de estados
    void changeState(RackState new_state, unsigned long now) {
        current_state = new_state;
        movement_start = now;
    }
}

// Posicionamento automático

bool automaticRackRequest(bool cycle_active, bool rain, bool dht_valid, float h_ext, bool previous_request) {
    // Condições que exigem o recolhimento
    if (!cycle_active || rain || !dht_valid) {
        return false;
    }

    // Umidade externa elevada
    if (h_ext >= UR_EXT_RETRACT) {
        return false;
    }

    // Condição favorável à secagem externa
    if (h_ext < UR_EXT_EXTEND) {
        return true;
    }

    // Faixa de histerese: mantém a posição desejada anterior
    return previous_request;
}


// Máquina de estados do varal e da janela

void updateRackWindow(Servo &rack, Servo &window, bool request_outside, unsigned long now) {

    bool movement_finished = now - movement_start >= MOVEMENT_TIME;

    switch (current_state) {
        // Varal recolhido e janela fechada
        case RackState::INSIDE:
            if (request_outside) {
                window.write(WINDOW_OPEN);

                changeState(RackState::OPENING_WINDOW, now);
            }

            break;


        // Janela abrindo
        case RackState::OPENING_WINDOW:
            // Cancela a extensão caso a condição mude
            if (!request_outside) {
                window.write(WINDOW_CLOSED);

                changeState(RackState::CLOSING_WINDOW, now);

            } else if (movement_finished) {
                rack.write(RACK_OUTSIDE);

                changeState(RackState::EXTENDING_RACK, now);
            }

            break;


        // Varal sendo estendido
        case RackState::EXTENDING_RACK:
            // Permite recolhimento imediato em caso de chuva
            if (!request_outside) {
                rack.write(RACK_INSIDE);

                changeState(RackState::RETRACTING_RACK, now);

            } else if (movement_finished) {
                changeState(RackState::OUTSIDE, now);
            }

            break;


        // Varal estendido e janela aberta
        case RackState::OUTSIDE:
            if (!request_outside) {
                rack.write(RACK_INSIDE);

                changeState(RackState::RETRACTING_RACK, now);
            }

            break;


        // Varal sendo recolhido
        case RackState::RETRACTING_RACK:
            if (movement_finished) {
                window.write(WINDOW_CLOSED);

                changeState(RackState::CLOSING_WINDOW, now);
            }

            break;


        // Janela fechando
        case RackState::CLOSING_WINDOW:
            if (movement_finished) {
                changeState(RackState::INSIDE, now);
            }

            break;
    }
}

// Consulta do estado atual

RackState getRackState() {
    return current_state;
}


const char* getRackStateName() {

    switch (current_state) {
        case RackState::INSIDE:
            return "Varal recolhido";

        case RackState::OPENING_WINDOW:
            return "Abrindo janela";

        case RackState::EXTENDING_RACK:
            return "Estendendo varal";

        case RackState::OUTSIDE:
            return "Varal estendido";

        case RackState::RETRACTING_RACK:
            return "Recolhendo varal";

        case RackState::CLOSING_WINDOW:
            return "Fechando janela";

        default:
            return "Estado desconhecido";
    }
}

// Determina a posição desejada do varal
bool determineRackRequest(OperationMode mode, bool cycle_active, bool rain, bool dht_valid,
                          float h_ext, bool previous_request, bool manual_request) {

    // Prioridade de segurança em ambos os modos
    if (rain) {
        return false;
    }

    // Modo automático
    if (mode == OperationMode::AUTOMATIC) {
        return automaticRackRequest(cycle_active, rain, dht_valid, h_ext, previous_request);
    }

    // Modo manual
    return manual_request;
}


// Retorna a descrição do modo de operação
const char* getOperationModeName(OperationMode mode) {

    switch (mode) {
        case OperationMode::AUTOMATIC:
            return "Automatico";

        case OperationMode::MANUAL:
            return "Manual";

        default:
            return "Desconhecido";
    }
}

// Controle adaptativo da ventoinha
float automaticFanIntensity(bool cycle_active, bool rack_inside, unsigned long indoor_minutes,
                            float h_internal, float setpoint) {
    // Sem assistência interna
    if (!cycle_active || !rack_inside) {
        return 0.0f;
    }

    bool high_humidity = h_internal > setpoint + DRYING_TOLERANCE;

    // Período mínimo de assistência
    if (indoor_minutes < ASSISTANCE_MINUTES) {
        if (high_humidity) {
            return FAN_HIGH;
        }

        return FAN_MEDIUM;
    }

    // Prolongamento da assistência
    if (high_humidity) {
        return FAN_MEDIUM;
    }

    return 0.0f;
}


// Verifica a conclusão da assistência interna
bool dryingAssistanceComplete(bool cycle_active, bool rack_inside, unsigned long indoor_minutes,
                              float h_internal, float setpoint) {
                                
    return cycle_active && rack_inside && indoor_minutes >= ASSISTANCE_MINUTES && h_internal <= setpoint + DRYING_TOLERANCE;
}


// Verifica a condição de umidade elevada
bool humidityAlert(float h_internal) {

    return h_internal >= HUMIDITY_ALERT_LIMIT;
}