import numpy as np
import matplotlib.pyplot as plt
import os
import csv

from controlador_fuzzy import REGRAS_REVISADAS, LIMITES_ERRO_REVISADOS, LIMITES_DELTA_ERRO_REVISADOS, LIMITES_DELTA_ERRO_INCREMENTAL_2
from validacao_fuzzy import simular_planta, calcular_metricas, RESULTS_DIR

DURACAO = 600
INTERVALO = 150

CONFIGURACOES = {
    "V4 - Absoluto": (
        LIMITES_DELTA_ERRO_REVISADOS,
        None
    ),
    "V5 - Incremental": (
        LIMITES_DELTA_ERRO_INCREMENTAL_2,
        10.0
    )
}

def criar_perfil(valores):
    '''
    Cria um perfil temporal dividido em quatro intervalos de 150 minutos.
    '''
    perfil = np.zeros(DURACAO + 1)

    for i, valor in enumerate(valores):
        inicio = i * INTERVALO
        fim = (i + 1) * INTERVALO

        perfil[inicio:fim] = valor

    perfil[-1] = valores[-1]

    return perfil

CENARIOS = {
    "umidade_externa": {
        "titulo": "Mudanças de umidade externa",
        "setpoint": criar_perfil([50, 50, 50, 50]),
        "umidade_externa": criar_perfil([70, 90, 60, 70]),
        "evaporacao": criar_perfil([0.1, 0.1, 0.1, 0.1])
    },

    "evaporacao": {
        "titulo": "Mudanças de evaporação",
        "setpoint": criar_perfil([50, 50, 50, 50]),
        "umidade_externa": criar_perfil([70, 70, 70, 70]),
        "evaporacao": criar_perfil([0.1, 0.4, 0.0, 0.2])
    },

    "setpoint": {
        "titulo": "Mudanças de setpoint",
        "setpoint": criar_perfil([50, 40, 55, 50]),
        "umidade_externa": criar_perfil([70, 70, 70, 70]),
        "evaporacao": criar_perfil([0.1, 0.1, 0.1, 0.1])
    }
}

def plotar_validacao_dinamica(nome, cenario, experimentos, prefixo="13_validacao_dinamica"):
    '''
    Compara o comportamento dos controladores diante de alterações durante a operação.
    '''

    fig, axs = plt.subplots(5, 1, figsize=(12, 13), sharex=True)
    fig.suptitle(cenario["titulo"], fontsize=14)

    tempo = np.arange(DURACAO + 1)

    # Variável modificada durante o experimento
    axs[0].step(tempo, cenario[nome], where="post", color="purple")

    rotulos = {
        "umidade_externa": "UR externa (%)",
        "evaporacao": "Evaporação (p.p./min)",
        "setpoint": "Setpoint (%)"
    }

    axs[0].set_ylabel(rotulos[nome])

    for controlador, resultados in experimentos.items():
        axs[1].plot(tempo, resultados["umidade"], label=controlador)
        axs[2].plot(tempo[:-1], resultados["atuacao"], label=controlador)
        axs[3].plot(tempo, resultados["erro"], label=controlador)
        axs[4].plot(tempo[:-1], resultados["delta_erro"], label=controlador)

    # Referência e tolerância
    axs[1].step(tempo, cenario["setpoint"], where="post", color="red", linestyle="--", label="Setpoint")
    axs[1].fill_between(tempo, cenario["setpoint"] - 1, cenario["setpoint"] + 1, step="post", color="green", alpha=0.08, label="Tolerância")
    axs[1].set_ylabel("Umidade interna (%)")

    axs[2].set_ylabel("Atuação (%)")
    axs[2].set_ylim(0, 100)

    axs[3].set_ylabel("Erro (p.p.)")
    axs[3].axhline(0, color="gray", linestyle="--")

    axs[4].set_ylabel("Δe (p.p./min)")
    axs[4].axhline(0, color="gray", linestyle="--")
    axs[4].set_xlabel("Tempo simulado (min)")

    for ax in axs:
        # Instantes das alterações
        for instante in [150, 300, 450]:
            ax.axvline(instante, color="gray", linestyle=":", alpha=0.7)

        ax.grid(True, alpha=0.3)
        ax.set_xlim(0, DURACAO)

    for ax in axs[1:]:
        ax.legend()

    fig.tight_layout()
    fig.savefig(os.path.join(RESULTS_DIR, f"{prefixo}_{nome}.png"), dpi=300, bbox_inches="tight")

def calcular_metricas_intervalos(resultados, cenario):
    '''
    Avalia o desempenho após cada alteraçãodas condições de operação.
    '''

    dados_intervalos = []

    for i in range(4):
        inicio = i * INTERVALO
        fim = (i + 1) * INTERVALO

        sp = cenario["setpoint"][inicio]
        ur_ext = cenario["umidade_externa"][inicio]
        evaporacao = cenario["evaporacao"][inicio]

        umidade = resultados["umidade"][inicio:fim + 1]

        trecho = {
            "tempo": np.arange(INTERVALO + 1),
            "umidade": umidade,
            "erro": umidade - sp,
            "atuacao": resultados["atuacao"][inicio:fim]
        }

        metricas = calcular_metricas(trecho)

        dados_intervalos.append({
            "intervalo": i + 1,
            "tempo_inicio": inicio,
            "tempo_fim": fim,
            "setpoint": sp,
            "umidade_externa": ur_ext,
            "evaporacao": evaporacao,
            "umidade_inicial": umidade[0],
            "umidade_final": umidade[-1],
            "atuacao_final": trecho["atuacao"][-1],
            "dentro_tolerancia": abs(metricas["erro_final"]) <= 1.0,
            **metricas
        })

    return dados_intervalos

if __name__ == "__main__":

    dados_experimentos = []

    for nome, cenario in CENARIOS.items():
        experimentos = {}

        print("\n" + "=" * 60)
        print(cenario["titulo"].upper())
        print("=" * 60)

        for controlador, (limites, incremento) in CONFIGURACOES.items():
            resultados = simular_planta(setpoint=cenario["setpoint"], umidade_externa=cenario["umidade_externa"],
                                        perturbacao_inicial=cenario["evaporacao"], duracao=DURACAO, evaporacao_variavel=False,
                                        regras=REGRAS_REVISADAS, limites_erro=LIMITES_ERRO_REVISADOS, limites_delta_erro=limites,
                                        limite_incremento=incremento)
            experimentos[controlador] = resultados

            # Validação dos limites físicos
            assert np.all(np.isfinite(resultados["umidade"]))
            assert np.all(np.isfinite(resultados["atuacao"]))
            assert np.all(resultados["atuacao"] >= 0)
            assert np.all(resultados["atuacao"] <= 100)

            if incremento is not None:
                incrementos = np.diff(resultados["atuacao"], prepend=0.0)
                assert np.all(np.abs(incrementos) <= incremento + 1e-6)

            intervalos = calcular_metricas_intervalos(resultados, cenario)

            print(f"\n{controlador}")

            for dados in intervalos:
                dados_experimentos.append({"cenario": nome, "controlador": controlador, **dados})

                print("-" * 60)
                print(f"Intervalo: {dados['intervalo']}")
                print(f"Setpoint: {dados['setpoint']:.1f}%")
                print(f"UR externa: {dados['umidade_externa']:.1f}%")
                print(f"Evaporação: {dados['evaporacao']:.2f}")

                print(f"Umidade final: {dados['umidade_final']:.3f}%")
                print(f"Erro final: {dados['erro_final']:.3f} p.p.")

                print(f"Atuação final: {dados['atuacao_final']:.3f}%")
                print(f"Dentro da tolerância: {dados['dentro_tolerancia']}")

                if dados["tempo_acomodacao"] is None:
                    print("Tempo de acomodação: não atingido")
                else:
                    print(f"Tempo de acomodação: {dados['tempo_acomodacao']} min")

        plotar_validacao_dinamica(nome, cenario, experimentos)

    # Salvamento dos resultados
    caminho_csv = os.path.join(RESULTS_DIR, "13_resultados_validacao_dinamica.csv")

    with open(caminho_csv, "w", newline="", encoding="utf-8") as arquivo:
        writer = csv.DictWriter(arquivo, fieldnames=dados_experimentos[0].keys(), delimiter=";")
        writer.writeheader()
        writer.writerows(dados_experimentos)

    print("\nResultados salvos em:", caminho_csv)

    plt.show()