import numpy as np
import matplotlib.pyplot as plt
import os
import csv

from controlador_fuzzy import REGRAS_REVISADAS, LIMITES_ERRO_REVISADOS, LIMITES_DELTA_ERRO_INCREMENTAL_2
from validacao_fuzzy import simular_planta, calcular_metricas, RESULTS_DIR
from validacao_incremental import plotar_comparacao_incremental
from validacao_dinamica import CENARIOS, plotar_validacao_dinamica, calcular_metricas_intervalos


DURACAO = 600
HISTERESE = 1.0

CONFIGURACOES = {
    "Fuzzy - Incremental": False,
    "ON/OFF": True
}


def executar_experimento(setpoint, umidade_externa, evaporacao, evaporacao_variavel):
    '''
    Executa os dois controladores nas mesmas condições de operação.
    '''

    experimentos = {}

    for nome, on_off in CONFIGURACOES.items():
        resultados = simular_planta(setpoint=setpoint, umidade_externa=umidade_externa, perturbacao_inicial=evaporacao, duracao=DURACAO,
                                    evaporacao_variavel=evaporacao_variavel, regras=REGRAS_REVISADAS, limites_erro=LIMITES_ERRO_REVISADOS,
                                    limites_delta_erro=LIMITES_DELTA_ERRO_INCREMENTAL_2, limite_incremento=None if on_off else 10.0,
                                    controle_on_off=on_off, histerese=HISTERESE)
        atuacao = resultados["atuacao"]

        assert np.all(np.isfinite(resultados["umidade"]))
        assert np.all(atuacao >= 0)
        assert np.all(atuacao <= 100)

        if on_off:
            # ON/OFF admite apenas dois estados
            assert np.all(np.isin(atuacao, [0, 100]))

        else:
            # Respeito ao limite incremental
            incrementos = np.diff(atuacao, prepend=0.0)
            assert np.all(np.abs(incrementos) <= 10.0 + 1e-6)

        experimentos[nome] = resultados

    return experimentos


def salvar_csv(dados, nome_arquivo):

    caminho = os.path.join(RESULTS_DIR, nome_arquivo)

    with open(caminho, "w", newline="", encoding="utf-8") as arquivo:
        writer = csv.DictWriter(arquivo, fieldnames=dados[0].keys(), delimiter=";")
        writer.writeheader()
        writer.writerows(dados)

    print("\nResultados salvos em:", caminho)


if __name__ == "__main__":

    dados_experimentos = []
    dados_intervalos = []

    # Grupo A - Evaporação decrescente
    for sp in [40, 50, 55]:
        experimentos = executar_experimento(setpoint=sp, umidade_externa=70, evaporacao=0.4, evaporacao_variavel=True)

        for nome, resultados in experimentos.items():
            metricas = calcular_metricas(resultados)

            dados_experimentos.append({"cenario": f"secagem_sp_{sp}", "controlador": nome, **metricas})

        plotar_comparacao_incremental(experimentos, sp, prefixo="14_comparacao_on_off", titulo="Comparação Fuzzy e ON/OFF")

    # Grupo B - Alterações durante a operação
    for nome_cenario, cenario in CENARIOS.items():
        experimentos = executar_experimento(setpoint=cenario["setpoint"], umidade_externa=cenario["umidade_externa"],
                                            evaporacao=cenario["evaporacao"], evaporacao_variavel=False)

        for nome, resultados in experimentos.items():
            metricas = calcular_metricas(resultados)

            # A acomodação deve ser analisada separadamente para cada intervalo.
            metricas["tempo_acomodacao"] = None

            dados_experimentos.append({"cenario": nome_cenario, "controlador": nome, **metricas})

            intervalos = calcular_metricas_intervalos(resultados, cenario)

            for dados in intervalos:
                dados_intervalos.append({"cenario": nome_cenario, "controlador": nome, **dados})

        plotar_validacao_dinamica(nome_cenario, cenario, experimentos, prefixo="14_comparacao_on_off")

    # Exibição dos resultados
    for dados in dados_experimentos:
        print("\n" + "=" * 60)

        for indicador, valor in dados.items():
            if valor is None:
                print(f"{indicador}: -")
            elif isinstance(valor, (str, bool)):
                print(f"{indicador}: {valor}")
            else:
                print(f"{indicador}: {valor:.3f}")

    salvar_csv(dados_experimentos, "14_resultados_comparacao_on_off.csv")
    salvar_csv(dados_intervalos, "14_resultados_on_off_intervalos.csv")

    plt.show()