def controlador_on_off(erro, atuacao_anterior, histerese=1.0):
    '''
    Calcula a intensidade do desumidificador utilizando controle ON/OFF com histerese.

    Erro positivo: umidade acima do setpoint.
    Erro negativo: umidade abaixo do setpoint.
    '''

    if erro >= histerese:
        return 100.0

    elif erro <= -histerese:
        return 0.0

    else:
        return atuacao_anterior


if __name__ == "__main__":

    testes = [
        (5.0, 0.0, 100.0),
        (1.0, 0.0, 100.0),
        (0.5, 100.0, 100.0),
        (0.0, 100.0, 100.0),
        (-0.5, 100.0, 100.0),
        (-1.0, 100.0, 0.0),
        (-5.0, 100.0, 0.0),
        (-0.5, 0.0, 0.0),
        (0.0, 0.0, 0.0),
        (0.5, 0.0, 0.0)
    ]

    print("TESTES DO CONTROLADOR ON/OFF")
    print("-" * 60)

    for erro, anterior, esperado in testes:
        atuacao = controlador_on_off(erro, anterior)

        print(f"Erro: {erro:.2f} p.p.")
        print(f"Atuação anterior: {anterior:.1f}%")
        print(f"Atuação esperada: {esperado:.1f}%")
        print(f"Atuação obtida: {atuacao:.1f}%")

        assert atuacao == esperado

        print("Teste aprovado!")
        print("-" * 60)

    print("\nTodos os testes do controlador ON/OFF passaram!")