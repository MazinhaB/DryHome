import numpy as np
import matplotlib.pyplot as plt
import os
import csv

from controlador_fuzzy import LIMITES_DELTA_ERRO_INCREMENTAL_1, LIMITES_DELTA_ERRO_INCREMENTAL_2
from validacao_fuzzy import RESULTS_DIR
from validacao_robustez import avaliar_cenario
from validacao_incremental import plotar_comparacao_incremental


if __name__ == "__main__":

    setpoints = [40, 50, 55]

    configuracoes = {
        "V5 - Teste 2": LIMITES_DELTA_ERRO_INCREMENTAL_1,
        "V5 - Teste 3": LIMITES_DELTA_ERRO_INCREMENTAL_2
    }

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

        experimentos = {}

        print("=" * 60)
        print(f"Setpoint: {sp}%")
        print(f"Umidade externa: {ur_ext}%")
        print(f"Evaporação: {evaporacao:.2f} p.p./min")

        for nome, limites in configuracoes.items():
            resultados, dados = avaliar_cenario(setpoint=sp, umidade_externa=ur_ext, evaporacao=evaporacao,
                                                limites_delta_erro=limites, limite_incremento=10.0)
            experimentos[nome] = resultados
            dados = {
                "configuracao": nome,
                "limite_delta_erro_pequeno": limites[0],
                "limite_delta_erro_grande": limites[1],
                "limite_incremento": 10.0,
                **dados
            }
            dados_experimentos.append(dados)

            print(f"\n{nome}")
            print("-" * 60)
            print(f"Viabilidade física: {dados['viabilidade_fisica']}")
            print(f"Umidade final: {dados['umidade_final']:.3f}%")
            print(f"Erro final: {dados['erro_final']:.3f} p.p.")
            print(f"Atuação final: {dados['atuacao_final']:.3f}%")
            print(f"Dentro da tolerância: {dados['dentro_tolerancia']}")

            # Validação dos limites
            atuacao = resultados["atuacao"]

            assert np.all(atuacao >= 0)
            assert np.all(atuacao <= 100)

            incrementos = np.diff(atuacao, prepend=0.0)

            assert np.all(np.abs(incrementos) <= 10.0 + 1e-6)

        # Gráficos para condições selecionadas
        if sp == 50 and (evaporacao == 0.1 or ur_ext == 90 or evaporacao == 0.4):
            resultados_v4, _ = avaliar_cenario(sp, ur_ext, evaporacao)
            experimentos = {
                "V4 - Absoluto": resultados_v4,
                **experimentos
            }
            plotar_comparacao_incremental(experimentos, sp, prefixo=f"11_robustez_incremental_ext_{ur_ext}_d_{evaporacao}",
                                          titulo=f"Robustez - UR externa {ur_ext}% | d={evaporacao}")

    # Salvamento dos resultados
    caminho_csv = os.path.join(RESULTS_DIR, "11_resultados_robustez_incremental.csv")

    with open(caminho_csv, "w", newline="", encoding="utf-8") as arquivo:
        writer = csv.DictWriter(arquivo, fieldnames=dados_experimentos[0].keys(), delimiter=";")
        writer.writeheader()
        writer.writerows(dados_experimentos)

    # Resumo dos resultados
    for nome in configuracoes:
        viaveis = [
            dados for dados in dados_experimentos
            if dados["configuracao"] == nome and dados["viabilidade_fisica"]
        ]

        aprovados = [
            dados for dados in viaveis
            if dados["dentro_tolerancia"]
        ]

        print("\n" + "=" * 60)
        print(nome)
        print(f"Cenários aprovados: {len(aprovados)}/{len(viaveis)}")

        for indicador in ["mae", "rmse", "variacao_total_atuacao"]:
            media = np.mean([dados[indicador] for dados in viaveis])
            print(f"{indicador} médio: {media:.3f}")

    print("\nResultados salvos em:", caminho_csv)

    plt.show()