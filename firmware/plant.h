#ifndef PLANT_H
#define PLANT_H

float updatePlant(float h_int, float h_ext, float u, float d);
float calculateDisturbance(float d_initial, unsigned long drying_min);
#endif