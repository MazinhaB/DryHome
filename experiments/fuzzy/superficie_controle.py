import numpy as np
import matplotlib.pyplot as plt
import os

from controlador_fuzzy import controlador_fuzzy_incremental

# Configuração definitiva da V5 - Teste 3
LIMITE_INCREMENTO = 10.0
LIMITES_DELTA_ERRO = (0.2, 0.5)

RESULTS_DIR = os.path.join(os.path.dirname(__file__), "results")
os.makedirs(RESULTS_DIR, exist_ok=True)


def calcular_superficie(erros, variacoes_erro):
    '''
    Calcula a superfície de controle do controlador Fuzzy incremental para diferentes combinações de entradas.
    '''
    E, DE = np.meshgrid(erros, variacoes_erro)

    DU = np.zeros_like(E)

    for i in range(E.shape[0]):
        for j in range(E.shape[1]):
            DU[i, j] = controlador_fuzzy_incremental(E[i, j], DE[i, j], LIMITE_INCREMENTO, LIMITES_DELTA_ERRO)

    return E, DE, DU


def plotar_superficie(E, DE, DU, titulo, nome_arquivo):
    '''
    Gera e salva a superfície de controle tridimensional.
    '''
    fig = plt.figure(figsize=(12, 8))

    ax = fig.add_subplot(111, projection="3d")

    superficie = ax.plot_surface(
        E,
        DE,
        DU,
        cmap="coolwarm",
        vmin=-LIMITE_INCREMENTO,
        vmax=LIMITE_INCREMENTO,
        rcount=E.shape[0],
        ccount=E.shape[1],
        edgecolor="none",
        antialiased=True
    )

    ax.set_title(titulo)
    ax.set_xlabel("Erro (p.p.)")
    ax.set_ylabel("Variação do erro (p.p./min)")
    ax.set_zlabel("Incremento da atuação (p.p./amostra)")

    ax.set_zlim(-LIMITE_INCREMENTO, LIMITE_INCREMENTO)

    ax.view_init(elev=30, azim=-135)

    fig.colorbar(superficie, ax=ax, shrink=0.65, pad=0.12, label="Incremento da atuação (p.p./amostra)")
    fig.tight_layout()
    fig.savefig(os.path.join(RESULTS_DIR, nome_arquivo), dpi=300, bbox_inches="tight")


if __name__ == "__main__":

    # Universo completo, com maior resolução próximo de zero
    erros = np.unique(np.round(np.concatenate([
        np.linspace(-45, -7, 20),
        np.linspace(-7, 7, 71),
        np.linspace(7, 65, 30)
    ]), 4))

    variacoes_erro = np.unique(np.round(np.concatenate([
        np.linspace(-3, -1, 11),
        np.linspace(-1, 1, 41),
        np.linspace(1, 3, 11)
    ]), 4))

    E, DE, DU = calcular_superficie(erros, variacoes_erro)

    # Superfície completa
    plotar_superficie(
        E,
        DE,
        DU,
        "Superfície de controle Fuzzy incremental",
        "18_superficie_controle.png"
    )

    # Ampliação da região próxima ao setpoint
    linhas = np.abs(variacoes_erro) <= 1
    colunas = np.abs(erros) <= 7

    plotar_superficie(
        E[np.ix_(linhas, colunas)],
        DE[np.ix_(linhas, colunas)],
        DU[np.ix_(linhas, colunas)],
        "Superfície de controle Fuzzy - Região próxima ao setpoint",
        "18_superficie_controle_zoom.png"
    )

    # Validação da superfície
    print("VALIDAÇÃO DA SUPERFÍCIE DE CONTROLE")
    print("-" * 60)

    print(f"Combinações avaliadas: {DU.size}")
    print(f"Incremento mínimo: {np.min(DU):.4f} p.p.")
    print(f"Incremento máximo: {np.max(DU):.4f} p.p.")

    incremento_zero = controlador_fuzzy_incremental(0, 0, LIMITE_INCREMENTO, LIMITES_DELTA_ERRO)

    print(f"Incremento em e=0 e delta_e=0: {incremento_zero:.4f} p.p.")

    assert np.all(np.isfinite(DU))
    assert np.all(DU >= -LIMITE_INCREMENTO)
    assert np.all(DU <= LIMITE_INCREMENTO)
    assert np.isclose(incremento_zero, 0.0, atol=0.001)

    print("Todos os testes da superfície passaram!")

    plt.show()