import numpy as np
import matplotlib.pyplot as plt
import os
import csv

from controlador_fuzzy import (REGRAS_REVISADAS, LIMITES_ERRO_REVISADOS, LIMITES_DELTA_ERRO_INICIAIS,
                               LIMITES_DELTA_ERRO_REVISADOS, LIMITES_DELTA_ERRO_INCREMENTAL_1, LIMITES_DELTA_ERRO_INCREMENTAL_2)
from validacao_fuzzy import simular_planta, calcular_metricas, RESULTS_DIR
from validacao_incremental import plotar_comparacao_incremental


if __name__ == "__main__":

    setpoints = [40, 50, 55]

    configuracoes = {
        "V5 - Inicial": LIMITES_DELTA_ERRO_REVISADOS,
        "V5 - Teste 1": LIMITES_DELTA_ERRO_INICIAIS,
        "V5 - Teste 2": LIMITES_DELTA_ERRO_INCREMENTAL_1,
        "V5 - Teste 3": LIMITES_DELTA_ERRO_INCREMENTAL_2
    }

    dados_experimentos = []

    for sp in setpoints:
        experimentos = {}

        print("=" * 60)
        print(f"SETPOINT: {sp}%")
        print("=" * 60)

        for nome, limites in configuracoes.items():
            resultados = simular_planta(setpoint=sp, umidade_externa=70, perturbacao_inicial=0.1, duracao=480, evaporacao_variavel=False,
                                        regras=REGRAS_REVISADAS, limites_erro=LIMITES_ERRO_REVISADOS, limites_delta_erro=limites,
                                        limite_incremento=10.0)

            experimentos[nome] = resultados
            metricas = calcular_metricas(resultados)

            dados = {
                "configuracao": nome,
                "setpoint": sp,
                "limite_delta_erro_pequeno": limites[0],
                "limite_delta_erro_grande": limites[1],
                "limite_incremento": 10.0,
                "umidade_final": resultados["umidade"][-1],
                "atuacao_final": resultados["atuacao"][-1],
                **metricas
            }

            dados_experimentos.append(dados)

            print(f"\n{nome}")
            print(f"Limites de Δe: {limites}")
            print("-" * 60)

            for indicador, valor in metricas.items():
                if valor is None:
                    print(f"{indicador}: não atingido")
                else:
                    print(f"{indicador}: {valor:.3f}")

            # Validação dos limites da atuação
            atuacao = resultados["atuacao"]

            assert np.all(atuacao >= 0)
            assert np.all(atuacao <= 100)

            # Validação dos incrementos
            incrementos = np.diff(atuacao, prepend=0.0)

            assert np.all(np.abs(incrementos) <= 10.0 + 1e-6)

        plotar_comparacao_incremental(experimentos, sp, prefixo="10_sintonia_incremental",
                                      titulo="Sintonia da variação do erro - Fuzzy incremental")

    caminho_csv = os.path.join(RESULTS_DIR, "10_resultados_sintonia_incremental.csv")

    with open(caminho_csv, "w", newline="", encoding="utf-8") as arquivo:
        writer = csv.DictWriter(arquivo, fieldnames=dados_experimentos[0].keys(), delimiter=";")
        writer.writeheader()
        writer.writerows(dados_experimentos)

    print("\nResultados salvos em:", caminho_csv)

    plt.show()