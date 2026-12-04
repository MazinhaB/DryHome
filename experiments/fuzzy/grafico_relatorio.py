import os
import matplotlib.pyplot as plt

from controlador_fuzzy import REGRAS_REVISADAS, LIMITES_ERRO_REVISADOS, LIMITES_DELTA_ERRO_INCREMENTAL_2
from validacao_fuzzy import simular_planta, RESULTS_DIR

plt.figure(figsize=(12, 4.5))

for sp in [40, 50, 55]:
    resultado = simular_planta(
        setpoint=sp,
        umidade_externa=70,
        perturbacao_inicial=0.2,
        duracao=600,
        evaporacao_variavel=True,
        regras=REGRAS_REVISADAS,
        limites_erro=LIMITES_ERRO_REVISADOS,
        limites_delta_erro=LIMITES_DELTA_ERRO_INCREMENTAL_2,
        limite_incremento=10.0,
    )

    linha, = plt.plot(resultado["tempo"], resultado["umidade"], label=f"SP = {sp}%",)

    plt.axhline(sp, linestyle="--", color=linha.get_color(), alpha=0.5,)

plt.xlabel("Tempo simulado (min)")
plt.ylabel("Umidade interna (%)")
plt.title("Resposta do controlador Fuzzy incremental")
plt.grid(alpha=0.3)
plt.legend()
plt.tight_layout()

plt.savefig(os.path.join(RESULTS_DIR, "18_resposta_tres_setpoints.png"), dpi=300, bbox_inches="tight",)

plt.show()