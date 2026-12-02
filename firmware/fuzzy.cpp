#include "fuzzy.h"
#include <algorithm>

namespace{
  const int NUM_SETS = 5;
  const int OUTPUT_STEPS = 1000;
  const float INCREMENT_LIMIT = 10.0f;

  // Matriz de regras
  enum OutputSet{
    MB,
    B,
    ME,
    A,
    MA
  };
  // Linhas: erro
  // Colunas: variação do erro
  // Ordem das entradas: MN, PN, ZE, PP, MP
  const int RULES[NUM_SETS][NUM_SETS] = {
      {MB, MB, MB, MB, B},
      {MB, MB, B,  ME, ME},
      {MB, B,  ME, A,  MA},
      {B,  ME, A,  A,  MA},
      {ME, A,  MA, MA, MA}
  };

  // Limita um valor a um intervalo
  float limitValue(float x, float lower, float upper){
    return std::max(lower, std::min(x, upper));
  }

  // Função de pertinência triangular
  float triangular(float x, float a, float b, float c) {

    if (x <= a || x >= c) {
        return 0.0f;
    }

    if (x < b) {
        return (x - a) / (b - a);
    }

    return (c - x) / (c - b);
  }

  // Função de pertinência trapezoidal
  float trapezoidal(float x, float a, float b, float c, float d) {

      if (x < a || x > d) {
          return 0.0f;
      }

      if (x < b) {
          return (x - a) / (b - a);
      }

      if (x <= c) {
          return 1.0f;
      }

      return (d - x) / (d - c);
  }

  // Fuzzificação do erro
  void fuzzifyError(float error, float mu[]) {

    error = limitValue(error, -45.0f, 65.0f);

    // MN
    mu[0] = trapezoidal(error, -45, -45, -5, -1);
    // PN
    mu[1] = triangular(error, -5, -1, 0);
    // ZE
    mu[2] = triangular(error, -1, 0, 1);
    // PP
    mu[3] = triangular(error, 0, 1, 5);
    // MP
    mu[4] = trapezoidal(error, 1, 5, 65, 65);
  }

  // Fuzificação da variação do erro
  void fuzzifyDeltaError(float delta_error, float mu[]) {

    delta_error = limitValue(delta_error, -3.0f, 3.0f);

    // MN
    mu[0] = trapezoidal(delta_error, -3, -3, -0.5f, -0.2f);
    // PN
    mu[1] = triangular(delta_error, -0.5f, -0.2f, 0);
    // ZE
    mu[2] = triangular(delta_error, -0.2f, 0, 0.2f);
    // PP
    mu[3] = triangular(delta_error, 0, 0.2f, 0.5f);
    // MP
    mu[4] = trapezoidal(delta_error, 0.2f, 0.5f, 3, 3);
  }

  // Inferência MAMDANI
  void inferMamdani(const float error_mu[], const float delta_mu[], float activation[]) {

    for (int i = 0; i < NUM_SETS; i++) {
        for (int j = 0; j < NUM_SETS; j++) {
            // Grau de ativação da regra (AND)
            float strength = std::min(error_mu[i], delta_mu[j]);

            // Identificação do conjunto de saída
            int output = RULES[i][j];

            // Combinação das regras com o mesmo consequente
            activation[output] = std::max(activation[output], strength);
        }
    }
  }

  // Agregação da saída
  float aggregateOutput(float u, const float activation[]) {

    // Funções de pertinência da saída
    float mu[NUM_SETS] = {
        trapezoidal(u, 0, 0, 5, 25),
        triangular(u, 5, 25, 50),
        triangular(u, 25, 50, 75),
        triangular(u, 50, 75, 95),
        trapezoidal(u, 75, 95, 100, 100)
    };

    float aggregated = 0.0f;

    for (int i = 0; i < NUM_SETS; i++) {
        // Corte da função de pertinência
        float clipped = std::min(mu[i], activation[i]);

        // Agregação pelo operador máximo
        aggregated = std::max(aggregated, clipped);
    }

    return aggregated;
  }

  // Defuzzificação pelo método do centroide
  float defuzzifyCentroid(const float activation[]) {

    double numerator = 0.0;
    double denominator = 0.0;

    // Integração numérica pela regra dos trapézios
    for (int i = 0; i <= OUTPUT_STEPS; i++) {
        float u = 100.0f * i / OUTPUT_STEPS;
        float mu = aggregateOutput(u, activation);

        // Os extremos recebem metade do peso
        double weight = (i == 0 || i == OUTPUT_STEPS) ? 0.5 : 1.0;

        numerator += weight * u * mu;
        denominator += weight * mu;
    }

    // Proteção contra divisão por zero
    if (denominator == 0.0) {
        return 50.0f;
    }

    return static_cast<float>(numerator / denominator);
  }
}

// Controlador Fuzzy incremental

float calculateFuzzyIncrement(float error, float delta_error) {

    float error_mu[NUM_SETS];
    float delta_mu[NUM_SETS];

    // Inicialização dos graus de ativação em zero
    float activation[NUM_SETS] = {};

    // Fuzzificação
    fuzzifyError(error, error_mu);
    fuzzifyDeltaError(delta_error, delta_mu);

    // Inferência Mamdani
    inferMamdani(error_mu, delta_mu, activation);

    // Agregação e defuzzificação
    float fuzzy_output = defuzzifyCentroid(activation);

    // Transformação para o universo incremental
    return ((fuzzy_output - 50.0f) / 50.0f) * INCREMENT_LIMIT;
}

// Atualização da atuação
float calculateFuzzyControl(float error, float delta_error, float previous_u) {

    // Incremento calculado pelo controlador
    float delta_u = calculateFuzzyIncrement(error, delta_error);

    // Atualização incremental e saturação
    return limitValue(previous_u + delta_u, 0.0f, 100.0f);
}