#include <Arduino.h>
#include "plant.h"

// Parâmetros da planta matématica
const float PLANT_A = 0.98;
const float PLANT_B = 0.01;
const unsigned long DRYING_DURATION = 480;

// Calcula a umidade interna da próxima amostra
float updatePlant(float h_int, float h_ext, float u, float d){

  float h_next = PLANT_A * h_int - PLANT_B * u + (1.0 - PLANT_A) * h_ext + d;

  return constrain(h_next, 0.0f, 100.0f);
}

// Calcula a perturbação de evaporação das roupas
float calculateDisturbance(float d_initial, unsigned long drying_min) {

  float factor = 1.0 - (float)drying_min / DRYING_DURATION;

  factor = constrain(factor, 0.0f, 1.0f);

  return d_initial * factor;
}