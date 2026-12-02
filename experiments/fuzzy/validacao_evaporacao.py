import matplotlib.pyplot as plt
import os
import csv

from controlador_fuzzy import REGRAS_REVISADAS, LIMITES_ERRO_REVISADOS, LIMITES_DELTA_ERRO_REVISADOS, LIMITES_DELTA_ERRO_INCREMENTAL_2
from validacao_fuzzy import simular_planta, calcular_metricas, RESULTS_DIR
from validacao_incremental import plotar_comparacao_incremental


if __name__ == "__main__":

    setpoints = [40, 50, 55]
    evaporacoes = [0.1, 0.2, 0.4]

    configuracoes = {
        "V4 - Absoluto": (
            LIMITES_DELTA_ERRO_REVISADOS,
            None
        ),
        "V5 - Incremental": (
            LIMITES_DELTA_ERRO_INCREMENTAL_2,
            10.0
        )
    }

    dados_experimentos = []

    for sp in setpoints:
        for d0 in evaporacoes:
            experimentos = {}

            print("=" * 60)
            print(f"Setpoint: {sp}%")
            print(f"Evaporação inicial: {d0}")
            print("=" * 60)

            for nome, (limites, incremento) in configuracoes.items():
                resultados = simular_planta(setpoint=sp, umidade_externa=70, perturbacao_inicial=d0, duracao=600, evaporacao_variavel=True,
                                            regras=REGRAS_REVISADAS, limites_erro=LIMITES_ERRO_REVISADOS, limites_delta_erro=limites,
                                            limite_incremento=incremento)

                experimentos[nome] = resultados

                metricas = calcular_metricas(resultados)

                dados = {
                    "configuracao": nome,
                    "setpoint": sp,
                    "evaporacao_inicial": d0,
                    "umidade_final": resultados["umidade"][-1],
                    "atuacao_inicial": resultados["atuacao"][0],
                    "atuacao_480_min": resultados["atuacao"][480],
                    "atuacao_final": resultados["atuacao"][-1],
                    **metricas
                }

                dados_experimentos.append(dados)

                print(f"\n{nome}")
                print("-" * 60)

                for indicador, valor in dados.items():
                    if indicador == "configuracao":
                        continue

                    if valor is None:
                        print(f"{indicador}: não atingido")
                    else:
                        print(f"{indicador}: {valor:.3f}")

                # Validação da evaporação
                assert resultados["perturbacao"][0] == d0
                assert all(resultados["perturbacao"][480:] == 0)

            plotar_comparacao_incremental(experimentos, sp, prefixo=f"12_evaporacao_variavel_d_{d0}", titulo=f"Evaporação variável - d0={d0}")

    # Salvamento dos resultados
    caminho_csv = os.path.join(RESULTS_DIR, "12_resultados_evaporacao_variavel.csv")

    with open(caminho_csv, "w", newline="", encoding="utf-8") as arquivo:
        writer = csv.DictWriter(arquivo, fieldnames=dados_experimentos[0].keys(), delimiter=";")
        writer.writeheader()
        writer.writerows(dados_experimentos)

    print("\nResultados salvos em:", caminho_csv)

    plt.show()