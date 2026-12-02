import numpy as np
import matplotlib.pyplot as plt
import os
import csv

from controlador_fuzzy import REGRAS_REVISADAS, LIMITES_ERRO_REVISADOS, LIMITES_DELTA_ERRO_REVISADOS
from validacao_fuzzy import simular_planta, calcular_metricas, RESULTS_DIR

def plotar_comparacao_incremental(experimentos, sp, prefixo="09_comparacao_incremental",
                                  titulo="Comparação do controle absoluto e incremental"):
    '''
    Compara o controlador absoluto com diferentes configurações do controlador incremental.
    '''
    fig, axs = plt.subplots(4, 1, figsize=(12, 11), sharex=True)
    fig.suptitle(f"{titulo} - SP {sp}%", fontsize=14)

    for nome, resultados in experimentos.items():
        tempo = resultados["tempo"]

        axs[0].plot(tempo, resultados["umidade"], label=nome)
        axs[1].plot(tempo[:-1], resultados["atuacao"], label=nome)
        axs[2].plot(tempo, resultados["erro"], label=nome)
        axs[3].plot(tempo[:-1], resultados["delta_erro"], label=nome)

    axs[0].axhline(sp, color="red", linestyle="--", label="Setpoint")

    # Faixa de tolerância
    axs[0].axhspan(sp - 1, sp + 1, color="green", alpha=0.08, label="Tolerância")
    axs[0].set_ylabel("Umidade (%)")

    axs[1].set_ylabel("Atuação (%)")
    axs[1].set_ylim(0, 100)

    axs[2].axhline(0, color="gray", linestyle="--")
    axs[2].set_ylabel("Erro (p.p.)")

    axs[3].axhline(0, color="gray", linestyle="--")
    axs[3].set_ylabel("Δe (p.p./min)")
    axs[3].set_xlabel("Tempo simulado (min)")

    for ax in axs:
        ax.grid(True, alpha=0.3)
        ax.legend()

    fig.tight_layout()

    fig.savefig(os.path.join(RESULTS_DIR, f"{prefixo}_sp_{sp}.png"), dpi=300, bbox_inches="tight")

if __name__ == "__main__":

    setpoints = [40, 50, 55]

    configuracoes = {
        "V4 - Absoluto": None,
        "V5 - Incremental ±2": 2.0,
        "V5 - Incremental ±5": 5.0,
        "V5 - Incremental ±10": 10.0
    }

    dados_experimentos = []

    for sp in setpoints:
        experimentos = {}

        print("=" * 60)
        print(f"SETPOINT: {sp}%")
        print("=" * 60)

        for nome, limite in configuracoes.items():
            resultados = simular_planta(setpoint=sp, umidade_externa=70, perturbacao_inicial=0.1, duracao=480, evaporacao_variavel=False,
                                        regras=REGRAS_REVISADAS, limites_erro=LIMITES_ERRO_REVISADOS,
                                        limites_delta_erro=LIMITES_DELTA_ERRO_REVISADOS, limite_incremento=limite)

            experimentos[nome] = resultados

            metricas = calcular_metricas(resultados)

            dados = {
                "configuracao": nome,
                "setpoint": sp,
                "limite_incremento": limite,
                "umidade_final": resultados["umidade"][-1],
                "atuacao_final": resultados["atuacao"][-1],
                **metricas
            }

            dados_experimentos.append(dados)

            print(f"\n{nome}")
            print("-" * 60)

            print(f"Umidade final: {dados['umidade_final']:.3f}%")
            print(f"Erro final: {dados['erro_final']:.3f} p.p.")
            print(f"MAE: {dados['mae']:.3f} p.p.")
            print(f"RMSE: {dados['rmse']:.3f} p.p.")
            print(f"Atuação média: {dados['atuacao_media']:.3f}%")
            print(f"Atuação máxima: {dados['atuacao_maxima']:.3f}%")
            print(f"Atuação final: {dados['atuacao_final']:.3f}%")

            if dados["tempo_acomodacao"] is None:
                print("Tempo de acomodação: não atingido")
            else:
                print(f"Tempo de acomodação: {dados['tempo_acomodacao']} min")

            print(f"Variação total da atuação: {dados['variacao_total_atuacao']:.3f} p.p.")
            print(f"Variação máxima da atuação: {dados['variacao_maxima_atuacao']:.3f} p.p.")

            # Validação dos limites da atuação
            assert np.all(resultados["atuacao"] >= 0)
            assert np.all(resultados["atuacao"] <= 100)

            # Validação dos limites do incremento
            if limite is not None:
                incrementos = np.diff(resultados["atuacao"], prepend=0.0)
                assert np.all(np.abs(incrementos) <= limite + 1e-6)

        plotar_comparacao_incremental(experimentos, sp)

    # Salvamento dos resultados
    caminho_csv = os.path.join(RESULTS_DIR, "09_resultados_incremental.csv")

    with open(caminho_csv, "w", newline="", encoding="utf-8") as arquivo:
        writer = csv.DictWriter(arquivo, fieldnames=dados_experimentos[0].keys(), delimiter=";")
        writer.writeheader()
        writer.writerows(dados_experimentos)

    print("\nResultados salvos em:", caminho_csv)

    plt.show()