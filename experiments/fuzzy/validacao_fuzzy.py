import numpy as np
import matplotlib.pyplot as plt
import os

from controlador_fuzzy import (controlador_fuzzy, controlador_fuzzy_incremental, REGRAS_INICIAIS, REGRAS_REVISADAS, LIMITES_ERRO_INICIAIS,
                               LIMITES_ERRO_REVISADOS, LIMITES_DELTA_ERRO_INICIAIS, LIMITES_DELTA_ERRO_REVISADOS)
from controlador_on_off import controlador_on_off

# Parâmetros da planta
A = 0.98
B = 0.01

UMIDADE_INICIAL = 70.0
DURACAO_SECAGEM = 480

RESULTS_DIR = os.path.join(os.path.dirname(__file__), "results")
os.makedirs(RESULTS_DIR, exist_ok=True)


def simular_planta(setpoint, umidade_externa, perturbacao_inicial, duracao=480, evaporacao_variavel=False, 
                   regras=REGRAS_INICIAIS, limites_erro=LIMITES_ERRO_INICIAIS, limites_delta_erro=LIMITES_DELTA_ERRO_INICIAIS,
                   limite_incremento=None, controle_on_off=False, histerese=1.0):
    '''
    Simula a planta de umidade interna em malha fechada utilizando controle Fuzzy absoluto, Fuzzy incremental ou ON/OFF com histerese.
    '''

    tempo = np.arange(duracao + 1)

    # Perfis temporais das entradas
    perfil_setpoint = np.broadcast_to(np.asarray(setpoint, dtype=float), (duracao + 1,))
    perfil_umidade_externa = np.broadcast_to(np.asarray(umidade_externa, dtype=float), (duracao + 1,))
    perfil_evaporacao = np.broadcast_to(np.asarray(perturbacao_inicial, dtype=float), (duracao + 1,))

    umidade = np.zeros(duracao + 1)
    erro = np.zeros(duracao + 1)
    delta_erro = np.zeros(duracao)
    atuacao = np.zeros(duracao)
    perturbacao = np.zeros(duracao)

    umidade[0] = UMIDADE_INICIAL
    erro[0] = umidade[0] - perfil_setpoint[0]

    for k in range(duracao):
        # Variação do erro
        if k == 0:
            delta_erro[k] = 0.0
        else:
            delta_erro[k] = erro[k] - erro[k - 1]

        # Recuperação da atuação anterior
        if k == 0:
            atuacao_anterior = 0.0
        else:
            atuacao_anterior = atuacao[k - 1]

        # Controlador ON/OFF
        if controle_on_off:
            atuacao[k] = controlador_on_off(erro[k], atuacao_anterior, histerese)

        # Controlador Fuzzy com saída absoluta
        elif limite_incremento is None:
            atuacao[k] = controlador_fuzzy(erro[k], delta_erro[k], regras, limites_erro, limites_delta_erro)

        # Controlador Fuzzy com saída incremental
        else:
            delta_atuacao = controlador_fuzzy_incremental(erro[k], delta_erro[k], limite_incremento, limites_delta_erro)

            # Atualização e saturação da atuação
            atuacao[k] = np.clip(atuacao_anterior + delta_atuacao, 0, 100)

        # Perturbação de evaporação
        if evaporacao_variavel:
            fator = max(0.0, 1 - k / DURACAO_SECAGEM)
            perturbacao[k] = perfil_evaporacao[k] * fator
        else:
            perturbacao[k] = perfil_evaporacao[k]

        # Atualização da planta
        umidade[k + 1] = np.clip(A * umidade[k] - B * atuacao[k] + (1 - A) * perfil_umidade_externa[k] + perturbacao[k], 0, 100)

        # Atualização do erro
        erro[k + 1] = umidade[k + 1] - perfil_setpoint[k + 1]

    return {
        "tempo": tempo,
        "umidade": umidade,
        "erro": erro,
        "delta_erro": delta_erro,
        "atuacao": atuacao,
        "perturbacao": perturbacao,
        "setpoint": setpoint,
        "umidade_externa": umidade_externa,
        "perfil_setpoint": perfil_setpoint,
        "perfil_umidade_externa": perfil_umidade_externa,
        "perfil_evaporacao": perfil_evaporacao
    }

def plotar_resultados(resultados, titulo, nome_arquivo):
    '''
    Gera e salva os gráficos da simulação em malha fechada.
    '''

    tempo = resultados["tempo"]
    setpoint = resultados["setpoint"]

    fig, axs = plt.subplots(4, 1, figsize=(12, 11), sharex=True)

    fig.suptitle(titulo, fontsize=14)

    # Umidade interna
    axs[0].plot(tempo, resultados["umidade"], label="Umidade interna")
    axs[0].axhline(setpoint, linestyle="--", color="red", label="Setpoint")
    axs[0].set_ylabel("Umidade (%)")
    axs[0].legend()

    # Intensidade do desumidificador
    axs[1].plot(tempo[:-1], resultados["atuacao"], color="orange")
    axs[1].set_ylabel("Atuação (%)")
    axs[1].set_ylim(0, 100)

    # Erro
    axs[2].plot(tempo, resultados["erro"], color="green")
    axs[2].axhline(0, color="gray", linestyle="--")
    axs[2].set_ylabel("Erro (p.p.)")

    # Variação do erro
    axs[3].plot(tempo[:-1], resultados["delta_erro"], color="purple")
    axs[3].axhline(0, color="gray", linestyle="--")
    axs[3].set_ylabel("Δe (p.p./min)")
    axs[3].set_xlabel("Tempo simulado (min)")

    for ax in axs:
        ax.grid(True, alpha=0.3)

    fig.tight_layout()
    fig.savefig(os.path.join(RESULTS_DIR, nome_arquivo), dpi=300, bbox_inches="tight")

def plotar_comparacao(inicial, revisada, nome_arquivo, nome_inicial="Matriz inicial",
                      nome_revisada="Matriz revisada", titulo="Comparação das matrizes de regras"):
    '''
    Compara o desempenho das duas matrizes de regras
    nas mesmas condições de operação.
    '''
    sp = inicial["setpoint"]

    fig, axs = plt.subplots(4, 1, figsize=(12, 11), sharex=True)

    fig.suptitle(f"{titulo} - Setpoint de {sp}%", fontsize=14)

    for resultados, nome, cor in [(inicial, nome_inicial, "tab:blue"), (revisada, nome_revisada, "tab:orange")]:
        tempo = resultados["tempo"]

        axs[0].plot(tempo, resultados["umidade"], label=nome, color=cor)
        axs[1].plot(tempo[:-1], resultados["atuacao"], label=nome, color=cor)
        axs[2].plot(tempo, resultados["erro"], label=nome, color=cor)
        axs[3].plot(tempo[:-1], resultados["delta_erro"], label=nome, color=cor)

    axs[0].axhline(sp, color="red", linestyle="--", label="Setpoint")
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

    fig.savefig(os.path.join(RESULTS_DIR, nome_arquivo), dpi=300, bbox_inches="tight")
    # Ampliação do comportamento transitório
    for ax in axs:
        ax.set_xlim(0, 20)

    nome_zoom = nome_arquivo.replace(".png", "_zoom.png")

    fig.savefig(os.path.join(RESULTS_DIR, nome_zoom), dpi=300, bbox_inches="tight")

    # Restaurar a visualização completa
    for ax in axs:
        ax.set_xlim(0, inicial["tempo"][-1])

def calcular_metricas(resultados, tolerancia=1.0):
    '''
    Calcula indicadores de desempenho do controlador.
    '''
    erro = resultados["erro"]
    atuacao = resultados["atuacao"]
    tempo = resultados["tempo"]

    # Erro final
    erro_final = erro[-1]

    # Erro absoluto médio
    mae = np.mean(np.abs(erro))

    # Raiz do erro quadrático médio
    rmse = np.sqrt(np.mean(erro ** 2))

    # Tempo de acomodação
    fora_tolerancia = np.where(np.abs(erro) > tolerancia)[0]

    if len(fora_tolerancia) == 0:
        tempo_acomodacao = 0
    elif fora_tolerancia[-1] == len(erro) - 1:
        tempo_acomodacao = None
    else:
        tempo_acomodacao = tempo[fora_tolerancia[-1] + 1]

    return {
        "erro_final": erro_final,
        "mae": mae,
        "rmse": rmse,
        "tempo_acomodacao": tempo_acomodacao,
        "atuacao_media": np.mean(atuacao),
        "atuacao_maxima": np.max(atuacao),
        "variacao_total_atuacao": np.sum(np.abs(np.diff(atuacao))),
        "variacao_maxima_atuacao": np.max(np.abs(np.diff(atuacao))),
        "undershoot": max(0.0, -np.min(erro)),
        "tempo_dentro_tolerancia": 100 * np.mean(np.abs(erro[:-1]) <= tolerancia),
        "atuacao_acumulada": np.sum(atuacao)
    }

if __name__ == "__main__":

    setpoints = [40, 50, 55]

    for sp in setpoints:
        inicial = simular_planta(setpoint=sp, umidade_externa=70, perturbacao_inicial=0.1, duracao=480,
                                 evaporacao_variavel=False, regras=REGRAS_REVISADAS, limites_erro=LIMITES_ERRO_REVISADOS,
                                 limites_delta_erro=LIMITES_DELTA_ERRO_INICIAIS)
        revisada = simular_planta(setpoint=sp, umidade_externa=70, perturbacao_inicial=0.1, duracao=480,
                                  evaporacao_variavel=False, regras=REGRAS_REVISADAS, limites_erro=LIMITES_ERRO_REVISADOS,
                                  limites_delta_erro=LIMITES_DELTA_ERRO_REVISADOS)

        print("=" * 60)
        print(f"SETPOINT: {sp}%")
        print("=" * 60)

        for nome, resultados in [("Pertinências iniciais", inicial), ("Pertinências ajustadas", revisada)]:
            metricas = calcular_metricas(resultados)

            print(f"\n{nome}")
            print("-" * 60)

            print(f"Umidade final: {resultados['umidade'][-1]:.3f}%")
            print(f"Erro final: {metricas['erro_final']:.3f} p.p.")
            print(f"MAE: {metricas['mae']:.3f} p.p.")
            print(f"RMSE: {metricas['rmse']:.3f} p.p.")
            print(f"Atuação média: {metricas['atuacao_media']:.3f}%")
            print(f"Atuação máxima: {metricas['atuacao_maxima']:.3f}%")

            if metricas["tempo_acomodacao"] is None:
                print("Tempo de acomodação: não atingido")
            else:
                print(f"Tempo de acomodação: {metricas['tempo_acomodacao']} min")
            
            print(f"Variação total da atuação: {metricas['variacao_total_atuacao']:.3f} p.p.")
            print(f"Variação máxima da atuação: {metricas['variacao_maxima_atuacao']:.3f} p.p.")

        plotar_comparacao(inicial, revisada, f"07_comparacao_pertinencias_delta_erro_sp_{sp}.png",
                          nome_inicial="Pertinências de Δe iniciais", nome_revisada="Pertinências de Δe ajustadas",
                          titulo="Comparação das funções de pertinência da variação do erro")

    plt.show()