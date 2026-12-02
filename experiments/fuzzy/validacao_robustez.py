import numpy as np
import matplotlib.pyplot as plt
import os
import csv

from controlador_fuzzy import REGRAS_REVISADAS, LIMITES_ERRO_REVISADOS, LIMITES_DELTA_ERRO_REVISADOS
from validacao_fuzzy import simular_planta, calcular_metricas, plotar_resultados, RESULTS_DIR

def avaliar_cenario(setpoint, umidade_externa, evaporacao, limites_delta_erro=LIMITES_DELTA_ERRO_REVISADOS, limite_incremento=None):
    '''
    Avalia o desempenho do controlador Fuzzy sob uma determinada condição ambiental.
    '''

    resultados = simular_planta(setpoint=setpoint, umidade_externa=umidade_externa, perturbacao_inicial=evaporacao, duracao=480,
                                evaporacao_variavel=False, regras=REGRAS_REVISADAS, limites_erro=LIMITES_ERRO_REVISADOS,
                                limites_delta_erro=limites_delta_erro, limite_incremento=limite_incremento)

    metricas = calcular_metricas(resultados)

    # Atuação necessária para manter o setpoint
    atuacao_necessaria = (2 * (umidade_externa - setpoint) + 100 * evaporacao)

    dados = {
        "setpoint": setpoint,
        "umidade_externa": umidade_externa,
        "evaporacao": evaporacao,
        "atuacao_necessaria": atuacao_necessaria,
        "viabilidade_fisica": 0 <= atuacao_necessaria <= 100,
        "umidade_final": resultados["umidade"][-1],
        "atuacao_final": resultados["atuacao"][-1],
        "dentro_tolerancia": abs(metricas["erro_final"]) <= 1,
        **metricas
    }

    return resultados, dados

if __name__ == "__main__":

    setpoints = [40, 50, 55]

    cenarios = []

    # Grupo A - Influência da umidade externa
    for sp in setpoints:
        for ur_ext in [40, 60, 70, 80, 90]:
            cenarios.append((sp, ur_ext, 0.1))

    # Grupo B - Influência da evaporação
    for sp in setpoints:
        for evaporacao in [0, 0.2, 0.3, 0.4]:
            cenarios.append((sp, 70, evaporacao))

    # Grupo C - Condições extremas combinadas
    for sp in setpoints:
        cenarios.append((sp, 90, 0.4))

    dados_experimentos = []

    for sp, ur_ext, evaporacao in cenarios:
        resultados, dados = avaliar_cenario(sp, ur_ext, evaporacao)

        dados_experimentos.append(dados)

        print("=" * 60)
        print(f"Setpoint: {sp}%")
        print(f"Umidade externa: {ur_ext}%")
        print(f"Evaporação: {evaporacao:.2f} p.p./min")
        print("-" * 60)

        print(f"Atuação necessária: {dados['atuacao_necessaria']:.3f}%")
        print(f"Viabilidade física: {dados['viabilidade_fisica']}")
        print(f"Umidade final: {dados['umidade_final']:.3f}%")
        print(f"Erro final: {dados['erro_final']:.3f} p.p.")
        print(f"MAE: {dados['mae']:.3f} p.p.")
        print(f"RMSE: {dados['rmse']:.3f} p.p.")
        print(f"Atuação final: {dados['atuacao_final']:.3f}%")
        print(f"Dentro da tolerância: {dados['dentro_tolerancia']}")

        # Gerar gráficos individuais para condições selecionadas
        if sp == 50 and (evaporacao == 0.1 or ur_ext == 90 or evaporacao == 0.4):
            plotar_resultados(resultados,
                f"Robustez - SP {sp}% | UR externa {ur_ext}% | d={evaporacao}",
                f"08_robustez_sp_{sp}_ext_{ur_ext}_d_{evaporacao}.png"
            )

    # Salvar resultados de todos os experimentos
    caminho_csv = os.path.join(RESULTS_DIR, "08_resultados_robustez.csv")

    with open(caminho_csv, "w", newline="", encoding="utf-8") as arquivo:
        writer = csv.DictWriter(arquivo, fieldnames=dados_experimentos[0].keys(), delimiter=";")
        writer.writeheader()
        writer.writerows(dados_experimentos)

    print("\nResultados salvos em:", caminho_csv)

    plt.show()