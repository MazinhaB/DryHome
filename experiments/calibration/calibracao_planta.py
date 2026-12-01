import matplotlib.pyplot as plt

def update_humidity(h, h_ext, u, d, a, b):
    '''
    h: Umidade interna anterior
    h_ext: Umidade externa
    u: Intensidade do desumidificador (0 - 100%)
    d: Perturbação causada pela evaporação da água presente nas roupas
    a: Coeficiente de inércia
    b: Ganho do desumidificador
    h_next: Nova umidade interna calculada
    '''
    h_next = a * h - b * u + (1 - a) * h_ext + d

    return max(0, min(100, h_next))  # Garantir que a umidade esteja entre [0, 100]

def calculate_gain(a, h_ext, sp, d, u):
    '''
    Calcula o ganho do desumidificador necessário para atingir o setpoint de umidade desejado.
    '''
    return ((h_ext - sp) * (1 - a) + d) / u

def calculate_control_signal(a, b, h_ext, sp, d):
    '''
    Calcula a atuação do desumidificador necessário para atingir o setpoint de umidade desejado em regime permanente.
    '''
    return ((h_ext - sp) * (1 - a) + d) / b

def simulate_humidity(h, h_ext, u, d, a, b, duration):
    humidity_history = [h]

    for k in range(duration):
        h = update_humidity(h, h_ext, u, d, a, b)
        humidity_history.append(h)

    return humidity_history

def calculate_response_time(humidity_history, sp):
    initial_humidity = humidity_history[0]

    tolerance = 0.05 * abs(initial_humidity - sp)

    for k, h in enumerate(humidity_history):
        if abs(h - sp) <= tolerance:
            return k

    return None

# Parâmetros iniciais da simulação
# a = 0.98
# b = 0.01

# Testar valores diferentes de inércia
a_values = [0.90, 0.95, 0.98, 0.99]
sp = 50.0
h = 70.0
h_ext = 70.0
u = 50.0
d = 0.1

# Duração da simulação (minutos)
duration = 480

# Comparação dos coeficientes de inércia
for a in a_values:
    b = calculate_gain(a, h_ext, sp, d, u)

    humidity_history = simulate_humidity(h, h_ext, u, d, a, b, duration)

    print(f"a = {a:.2f} | b = {b:.4f}")
    print(f"Umidade inicial: {humidity_history[0]:.2f}%")
    print(f"Umidade final: {humidity_history[-1]:.2f}%")

    response_time = calculate_response_time(humidity_history, sp)
    print(f"Tempo de resposta (95%): {response_time} min\n")

    plt.plot(range(duration + 1), humidity_history, label=f"a = {a}")

plt.axhline(y=sp, color="black", linestyle="--", label="Equilíbrio desejado")
plt.xlabel("Tempo (min)")
plt.ylabel("Umidade relativa interna (%)")
plt.title("Comparação dos coeficientes de inércia")
plt.grid(True)
plt.legend()

plt.tight_layout()
plt.savefig("experiments/calibration/results/01_inertia.png", dpi=300)

# Testar valores diferentes de ganho
a = 0.98
b_values = [0.006, 0.008, 0.010, 0.012, 0.014]

plt.figure()

# Comparação dos ganhos do desumidificador
for b in b_values:
    humidity_history = simulate_humidity(h, h_ext, u, d, a, b, duration)

    print(f"b = {b:.4f}")
    print(f"Umidade inicial: {humidity_history[0]:.2f}%")
    print(f"Umidade final: {humidity_history[-1]:.2f}%\n")

    plt.plot(range(duration + 1), humidity_history, label=f"b = {b:.3f}")

plt.axhline(y=sp, color="black", linestyle="--", label="Equilíbrio desejado")
plt.xlabel("Tempo (min)")
plt.ylabel("Umidade relativa interna (%)")
plt.title("Comparação dos ganhos do desumidificador")
plt.grid(True)
plt.legend()

plt.tight_layout()
plt.savefig("experiments/calibration/results/02_gain.png", dpi=300)

# Verificação da autoridade de controle
a = 0.98
b = 0.01

sp_values = [40.0, 50.0, 55.0]

plt.figure()

for sp in sp_values:
    u_required = calculate_control_signal(a, b, h_ext, sp, d)

    humidity_history = simulate_humidity(h, h_ext, u_required, d, a, b, duration)

    print(f"Setpoint: {sp:.2f}%")
    print(f"Atuação necessária: {u_required:.2f}%")
    print(f"Umidade final: {humidity_history[-1]:.2f}%")
    print(f"Setpoint alcançável: {0 <= u_required <= 100}\n")

    plt.plot(range(duration + 1), humidity_history, label=f"SP = {sp:.0f}% | u = {u_required:.0f}%")

# Verificação dos limites de atuação
for u_limit in [0, 100]:
    humidity_history = simulate_humidity(h, h_ext, u_limit, d, a, b, duration)

    print(f"Atuação limite: {u_limit}%")
    print(f"Umidade final: {humidity_history[-1]:.2f}%\n")

    plt.plot(range(duration + 1), humidity_history, linestyle="--", label=f"Limite: u = {u_limit}%")

plt.xlabel("Tempo (min)")
plt.ylabel("Umidade relativa interna (%)")
plt.title("Verificação da autoridade de controle")
plt.grid(True)
plt.legend()

plt.tight_layout()
plt.savefig("experiments/calibration/results/03_authority.png", dpi=300)

plt.show()