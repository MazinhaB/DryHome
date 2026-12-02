import numpy as np
from funcoes_pertinencia import funcao_pertinencia_triangular, funcao_pertinencia_trapezoidal

# Matriz de regras Fuzzy
# Linhas: erro
# Colunas: variação do erro
REGRAS_INICIAIS = {
    "MN": {"MN": "MB", "PN": "MB", "ZE": "B",  "PP": "ME", "MP": "ME"},
    "PN": {"MN": "MB", "PN": "B",  "ZE": "B",  "PP": "A",  "MP": "A"},
    "ZE": {"MN": "MB", "PN": "B",  "ZE": "ME", "PP": "A",  "MP": "MA"},
    "PP": {"MN": "B",  "PN": "B",  "ZE": "ME", "PP": "A",  "MP": "MA"},
    "MP": {"MN": "ME", "PN": "ME", "ZE": "A",  "PP": "MA", "MP": "MA"}
}

REGRAS_REVISADAS = {
    "MN": {"MN": "MB", "PN": "MB", "ZE": "MB", "PP": "MB", "MP": "B"},
    "PN": {"MN": "MB", "PN": "MB", "ZE": "B",  "PP": "ME", "MP": "ME"},
    "ZE": {"MN": "MB", "PN": "B",  "ZE": "ME", "PP": "A",  "MP": "MA"},
    "PP": {"MN": "B",  "PN": "ME", "ZE": "A",  "PP": "A",  "MP": "MA"},
    "MP": {"MN": "ME", "PN": "A",  "ZE": "MA", "PP": "MA", "MP": "MA"}
}

LIMITES_ERRO_INICIAIS = (5.0, 15.0)
LIMITES_ERRO_REVISADOS = (1.0, 5.0)

LIMITES_DELTA_ERRO_INICIAIS = (0.35, 0.8)
LIMITES_DELTA_ERRO_REVISADOS = (1.0, 2.0)

LIMITES_DELTA_ERRO_INCREMENTAL_1 = (0.25, 0.6)
LIMITES_DELTA_ERRO_INCREMENTAL_2 = (0.2, 0.5)

def fuzzificar_erro(erro_atual, limites=LIMITES_ERRO_INICIAIS):
    '''
    Fuzzifica o erro de umidade utilizando limites parametrizáveis.
    '''
    erro_atual = np.clip(erro_atual, -45, 65)

    pequeno, grande = limites

    erro_mn = funcao_pertinencia_trapezoidal(erro_atual, -45, -45, -grande, -pequeno)
    erro_pn = funcao_pertinencia_triangular(erro_atual, -grande, -pequeno, 0)
    erro_ze = funcao_pertinencia_triangular(erro_atual, -pequeno, 0, pequeno)
    erro_pp = funcao_pertinencia_triangular(erro_atual, 0, pequeno, grande)
    erro_mp = funcao_pertinencia_trapezoidal(erro_atual, pequeno, grande, 65, 65)

    return {
        "MN": erro_mn,
        "PN": erro_pn,
        "ZE": erro_ze,
        "PP": erro_pp,
        "MP": erro_mp
    }

def fuzzificar_delta_erro(delta_erro_atual, limites=LIMITES_DELTA_ERRO_INICIAIS):
    '''
    Fuzzifica a variação do erro atual de umidade em graus de pertinência para os conjuntos fuzzy.
    '''
    delta_erro_atual = np.clip(delta_erro_atual, -3, 3)

    pequeno, grande = limites

    delta_erro_mn = funcao_pertinencia_trapezoidal(delta_erro_atual, -3, -3, -grande, -pequeno)
    delta_erro_pn = funcao_pertinencia_triangular(delta_erro_atual, -grande, -pequeno, 0)
    delta_erro_ze = funcao_pertinencia_triangular(delta_erro_atual, -pequeno, 0, pequeno)
    delta_erro_pp = funcao_pertinencia_triangular(delta_erro_atual, 0, pequeno, grande)
    delta_erro_mp = funcao_pertinencia_trapezoidal(delta_erro_atual, pequeno, grande, 3, 3)

    return {
        "MN": delta_erro_mn,
        "PN": delta_erro_pn,
        "ZE": delta_erro_ze,
        "PP": delta_erro_pp,
        "MP": delta_erro_mp
    }

def inferencia_mamdani(pertinencias_erro, pertinencias_delta_erro, regras=REGRAS_INICIAIS):
    '''
    Calcula os graus de ativação dos conjuntos fuzzy de saída.

    Utiliza o operador mínimo para a ativação das regras e o operador máximo para combinar regras com o mesmo consequente.
    '''
    ativacoes = {
        "MB": 0.0,
        "B": 0.0,
        "ME": 0.0,
        "A": 0.0,
        "MA": 0.0
    }

    for conjunto_erro, grau_erro in pertinencias_erro.items():
        for conjunto_delta, grau_delta in pertinencias_delta_erro.items():
            # Grau de ativação da regra (AND)
            grau_ativacao = min(grau_erro, grau_delta)

            # Identificação do conjunto de saída
            conjunto_saida = regras[conjunto_erro][conjunto_delta]

            # Combinação das regras com o mesmo consequente
            ativacoes[conjunto_saida] = max(ativacoes[conjunto_saida], grau_ativacao)

    return ativacoes

def agregar_saida(ativacoes):
    '''
    Realiza o corte das funções de pertinência da saída e a agregação utilizando o operador máximo.
    '''
    universo_atuacao = np.linspace(0, 100, 1001)
    saida_agregada = []

    for u in universo_atuacao:
        # Graus de pertinência da saída
        pertinencias = {
            "MB": funcao_pertinencia_trapezoidal(u, 0, 0, 5, 25),
            "B": funcao_pertinencia_triangular(u, 5, 25, 50),
            "ME": funcao_pertinencia_triangular(u, 25, 50, 75),
            "A": funcao_pertinencia_triangular(u, 50, 75, 95),
            "MA": funcao_pertinencia_trapezoidal(u, 75, 95, 100, 100)
        }

        # Corte das funções de pertinência
        cortes = []

        for conjunto, grau in pertinencias.items():
            cortes.append(min(grau, ativacoes[conjunto]))

        # Agregação pelo operador máximo
        saida_agregada.append(max(cortes))

    return universo_atuacao, np.array(saida_agregada)

def defuzzificar_centroide(universo, saida_agregada):
    '''
    Calcula a saída numérica pelo método do centroide, utilizando integração numérica pela regra dos trapézios.
    '''
    momento = universo * saida_agregada

    numerador = np.sum((momento[:-1] + momento[1:]) / 2 * np.diff(universo))
    denominador = np.sum((saida_agregada[:-1] + saida_agregada[1:]) / 2 * np.diff(universo))

    # Proteção contra divisão por zero
    if denominador == 0:
        return 0.0

    return numerador / denominador

def controlador_fuzzy(erro, delta_erro, regras=REGRAS_INICIAIS,
                      limites_erro=LIMITES_ERRO_INICIAIS, limites_delta_erro=LIMITES_DELTA_ERRO_INICIAIS):
    '''
    Calcula a intensidade do desumidificador utilizando um controlador Fuzzy Mamdani com defuzzificação pelo centroide.
    '''
    # Fuzzificação
    pertinencias_erro = fuzzificar_erro(erro, limites_erro)
    pertinencias_delta_erro = fuzzificar_delta_erro(delta_erro, limites_delta_erro)

    # Inferência Mamdani
    ativacoes = inferencia_mamdani(pertinencias_erro, pertinencias_delta_erro, regras)

    # Corte e agregação
    universo, saida_agregada = agregar_saida(ativacoes)

    # Defuzzificação
    atuacao = defuzzificar_centroide(universo, saida_agregada)

    return atuacao

def controlador_fuzzy_incremental(erro, delta_erro, limite_incremento=10.0, limites_delta_erro=LIMITES_DELTA_ERRO_REVISADOS):
    '''
    Calcula a variação da intensidade do desumidificador utilizando o controlador Fuzzy Mamdani incremental.
    '''

    saida_fuzzy = controlador_fuzzy(erro, delta_erro, regras=REGRAS_REVISADAS, limites_erro=LIMITES_ERRO_REVISADOS,
                                    limites_delta_erro=limites_delta_erro)

    # Transformação para o universo incremental
    delta_atuacao = ((saida_fuzzy - 50.0) / 50.0) * limite_incremento

    return delta_atuacao

if __name__ == "__main__":

    testes = [
        (-20, -0.8,   8.611),
        (-5,   0,    26.667),
        (0,    0,    50.000),
        (2,   -0.175,39.415),
        (10,   0,    60.585),
        (20,   0,    73.333),
        (20,   0.8,  91.389)
    ]

    print("TESTES DO CONTROLADOR FUZZY")
    print("-" * 60)

    for erro, delta_erro, esperado in testes:
        atuacao = controlador_fuzzy(erro, delta_erro)

        print(f"Erro: {erro} p.p.")
        print(f"Variação do erro: {delta_erro} p.p./min")
        print(f"Atuação esperada: {esperado:.3f}%")
        print(f"Atuação obtida: {atuacao:.3f}%")

        assert 0 <= atuacao <= 100

        assert np.isclose(atuacao, esperado, atol=0.01), (f"Falha no teste: erro={erro}, delta_erro={delta_erro}")

        print("Teste aprovado!")
        print("-" * 60)

    print("\nTodos os testes do controlador Fuzzy passaram!")
    print("\nTESTES DO CONTROLADOR FUZZY INCREMENTAL")

    testes_incrementais = [
        (-20, -2, -8.278),
        (0, 0, 0.0),
        (20, 2, 8.278)
    ]

    for erro, delta_erro, esperado in testes_incrementais:
        resultado = controlador_fuzzy_incremental(erro, delta_erro, limite_incremento=10.0)

        print("-" * 60)
        print(f"Erro: {erro} p.p.")
        print(f"Variação do erro: {delta_erro} p.p./min")
        print(f"Incremento esperado: {esperado:.3f} p.p.")
        print(f"Incremento obtido: {resultado:.3f} p.p.")

        assert -10 <= resultado <= 10
        assert np.isclose(resultado, esperado, atol=0.01)

        print("Teste aprovado!")

    print("\nTodos os testes incrementais passaram!")