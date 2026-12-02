import numpy as np
import matplotlib.pyplot as plt
import os

def funcao_pertinencia_triangular(x, a, b, c):
    '''
    Função de pertinência triangular.
    x: valor de entrada
    a: ponto inicial da função triangular
    b: pico da função triangular
    c: ponto final da função triangular
    Retorna o valor de pertinência correspondente a x.
    '''
    if x <= a or x >= c:
        return 0
    elif a < x < b:
        return (x - a) / (b - a)
    elif b <= x < c:
        return (c - x) / (c - b)
    return 0

def funcao_pertinencia_trapezoidal(x, a, b, c, d):
    '''
    Função de pertinência trapezoidal.
    x: valor de entrada
    a: ponto inicial da função trapezoidal
    b: início do platô da função trapezoidal
    c: fim do platô da função trapezoidal
    d: ponto final da função trapezoidal
    Retorna o valor de pertinência correspondente a x.
    '''
    if x < a or x > d:
        return 0
    elif a <= x < b:
        return (x - a) / (b - a)
    elif b <= x <= c:
        return 1
    elif c < x <= d:
        return (d - x) / (d - c)
    return 0

def plotar_funcoes_pertinencia(universo, conjuntos, titulo, xlabel, xticks, nome_arquivo):
    '''
    Gera e salva um gráfico de funções de pertinência.
    '''
    plt.figure(figsize=(12, 5))

    for nome, pertinencias in conjuntos.items():
        plt.plot(universo, pertinencias, label=nome)

    plt.title(titulo)
    plt.xlabel(xlabel)
    plt.ylabel("Grau de pertinência")

    plt.xlim(universo[0], universo[-1])
    plt.ylim(0, 1.05)
    plt.xticks(xticks)

    plt.grid(True, alpha=0.3)
    plt.legend(loc="lower left")
    plt.tight_layout()

    results_dir = os.path.join(os.path.dirname(__file__), "results")
    os.makedirs(results_dir, exist_ok=True)

    plt.savefig(os.path.join(results_dir, nome_arquivo), dpi=300, bbox_inches="tight")

if __name__ == "__main__":
    # Definição dos universos de discurso
    # Erro
    erro = np.linspace(-45, 65, 1101)

    erro_mn = []
    erro_pn = []
    erro_ze = []
    erro_pp = []
    erro_mp = []

    conjuntos_erro = {
        "MN - Muito negativo": erro_mn,
        "PN - Pouco negativo": erro_pn,
        "ZE - Zero": erro_ze,
        "PP - Pouco positivo": erro_pp,
        "MP - Muito positivo": erro_mp
    }

    # Variação do erro
    delta_erro = np.linspace(-3, 3, 601)

    delta_erro_mn = []
    delta_erro_pn = []
    delta_erro_ze = []
    delta_erro_pp = []
    delta_erro_mp = []

    conjuntos_delta_erro = {
        "MN - Muito negativo": delta_erro_mn,
        "PN - Pouco negativo": delta_erro_pn,
        "ZE - Zero": delta_erro_ze,
        "PP - Pouco positivo": delta_erro_pp,
        "MP - Muito positivo": delta_erro_mp
    }

    # Atuação do desumidificador
    atuacao = np.linspace(0, 100, 1001)

    atuacao_mb = []
    atuacao_b = []
    atuacao_me = []
    atuacao_a = []
    atuacao_ma = []

    conjuntos_atuacao = {
        "MB - Muito baixo": atuacao_mb,
        "B - Baixo": atuacao_b,
        "ME - Médio": atuacao_me,
        "A - Alto": atuacao_a,
        "MA - Muito alto": atuacao_ma
    }

    for x in erro:
        erro_mn.append(funcao_pertinencia_trapezoidal(x, -45, -45, -15, -5))
        erro_pn.append(funcao_pertinencia_triangular(x, -15, -5, 0))
        erro_ze.append(funcao_pertinencia_triangular(x, -5, 0, 5))
        erro_pp.append(funcao_pertinencia_triangular(x, 0, 5, 15))
        erro_mp.append(funcao_pertinencia_trapezoidal(x, 5, 15, 65, 65))

    for y in delta_erro:
        delta_erro_mn.append(funcao_pertinencia_trapezoidal(y, -3, -3, -0.8, -0.35))
        delta_erro_pn.append(funcao_pertinencia_triangular(y, -0.8, -0.35, 0))
        delta_erro_ze.append(funcao_pertinencia_triangular(y, -0.35, 0, 0.35))
        delta_erro_pp.append(funcao_pertinencia_triangular(y, 0, 0.35, 0.8))
        delta_erro_mp.append(funcao_pertinencia_trapezoidal(y, 0.35, 0.8, 3, 3))

    for k in atuacao:
        atuacao_mb.append(funcao_pertinencia_trapezoidal(k, 0, 0, 5, 25))
        atuacao_b.append(funcao_pertinencia_triangular(k, 5, 25, 50))
        atuacao_me.append(funcao_pertinencia_triangular(k, 25, 50, 75))
        atuacao_a.append(funcao_pertinencia_triangular(k, 50, 75, 95))
        atuacao_ma.append(funcao_pertinencia_trapezoidal(k, 75, 95, 100, 100))

    plotar_funcoes_pertinencia(erro, conjuntos_erro, "Funções de pertinência do erro", "Erro de umidade (p.p.)",
                               [-45, -30, -15, -5, 0, 5, 15, 30, 45, 65], "01_funcoes_erro.png")

    plotar_funcoes_pertinencia(delta_erro, conjuntos_delta_erro, "Funções de pertinência da variação de erro",
                               "Variação de erro de umidade (p.p./min)", [-3, -2, -0.8, -0.35, 0, 0.35, 0.8, 2, 3],
                               "02_funcoes_variacao_erro.png")

    plotar_funcoes_pertinencia(atuacao, conjuntos_atuacao, "Funções de pertinência da atuação", "Intensidade do desumidificador (%)",
                               [0, 5, 25, 50, 75, 95, 100], "03_funcoes_atuacao.png")

    # Funções de pertinência definitivas do erro (V5)
    conjuntos_erro_final = {
        "MN - Muito negativo": [
            funcao_pertinencia_trapezoidal(x, -45, -45, -5, -1)
            for x in erro
        ],
        "PN - Pouco negativo": [
            funcao_pertinencia_triangular(x, -5, -1, 0)
            for x in erro
        ],
        "ZE - Zero": [
            funcao_pertinencia_triangular(x, -1, 0, 1)
            for x in erro
        ],
        "PP - Pouco positivo": [
            funcao_pertinencia_triangular(x, 0, 1, 5)
            for x in erro
        ],
        "MP - Muito positivo": [
            funcao_pertinencia_trapezoidal(x, 1, 5, 65, 65)
            for x in erro
        ]
    }

    plotar_funcoes_pertinencia(erro, conjuntos_erro_final, "Funções de pertinência definitivas do erro", "Erro de umidade (p.p.)",
                               [-45, -30, -15, -5, -1, 0, 1, 5, 15, 30, 45, 65], "15_funcoes_erro_final.png")

    # Funções de pertinência definitivas da variação do erro (V5)
    conjuntos_delta_erro_final = {
        "MN - Muito negativo": [
            funcao_pertinencia_trapezoidal(y, -3, -3, -0.5, -0.2)
            for y in delta_erro
        ],
        "PN - Pouco negativo": [
            funcao_pertinencia_triangular(y, -0.5, -0.2, 0)
            for y in delta_erro
        ],
        "ZE - Zero": [
            funcao_pertinencia_triangular(y, -0.2, 0, 0.2)
            for y in delta_erro
        ],
        "PP - Pouco positivo": [
            funcao_pertinencia_triangular(y, 0, 0.2, 0.5)
            for y in delta_erro
        ],
        "MP - Muito positivo": [
            funcao_pertinencia_trapezoidal(y, 0.2, 0.5, 3, 3)
            for y in delta_erro
        ]
    }

    plotar_funcoes_pertinencia(delta_erro, conjuntos_delta_erro_final, "Funções de pertinência definitivas da variação do erro",
                               "Variação de erro de umidade (p.p./min)", [-3, -2, -1, -0.5, -0.2, 0, 0.2, 0.5, 1, 2, 3],
                               "16_funcoes_variacao_erro_final.png")

    # Funções de pertinência da saída incremental (V5)
    limite_incremento = 10.0

    delta_atuacao = ((atuacao - 50) / 50) * limite_incremento

    conjuntos_delta_atuacao = {
        "MN - Muito negativo": atuacao_mb,
        "PN - Pouco negativo": atuacao_b,
        "ZE - Zero": atuacao_me,
        "PP - Pouco positivo": atuacao_a,
        "MP - Muito positivo": atuacao_ma
    }

    plotar_funcoes_pertinencia(delta_atuacao, conjuntos_delta_atuacao, "Funções de pertinência da saída incremental",
                               "Incremento da atuação (p.p./amostra)", [-10, -9, -5, 0, 5, 9, 10], "17_funcoes_saida_incremental.png")
    plt.show()
    print("Validação da cobertura dos universos:")

    for nome, conjuntos in [
        ("Erro inicial", conjuntos_erro),
        ("Variação do erro inicial", conjuntos_delta_erro),
        ("Atuação absoluta", conjuntos_atuacao),
        ("Erro definitivo", conjuntos_erro_final),
        ("Variação do erro definitiva", conjuntos_delta_erro_final),
        ("Saída incremental", conjuntos_delta_atuacao)
    ]:
        soma = np.sum(list(conjuntos.values()), axis=0)
        valido = np.allclose(soma, 1.0)
        print(f"{nome}: {valido}")
        assert valido, f"Falha na cobertura: {nome}"

    plt.show()