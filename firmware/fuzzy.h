#ifndef FUZZY_H
#define FUZZY_H

float calculateFuzzyIncrement(float error, float delta_error);
float calculateFuzzyControl(float error, float delta_error, float previous_u);

#endif