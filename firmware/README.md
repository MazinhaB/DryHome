# DryHome — Firmware e Circuito Virtual

## 1. Visão geral

O DryHome é um varal inteligente adaptativo que prioriza a secagem natural, automatiza a movimentação do varal e da janela conforme as condições meteorológicas e auxilia a secagem interna. Um controlador Fuzzy incremental regula a intensidade do desumidificador, enquanto uma lógica condicional ajusta a ventoinha. O sistema permite monitoramento e controle remoto pelo Blynk, utilizando MQTT com TLS.

A implementação utiliza um ESP32 DevKit C V4, programado em C/C++ e simulado no Wokwi. A umidade relativa interna é representada por uma planta matemática, e a evaporação das roupas é simulada como uma perturbação. Não há medição direta da umidade dos tecidos.

[Acessar a simulação no Wokwi](https://wokwi.com/projects/482240498310890497)

## 2. Circuito virtual

![Circuito virtual do DryHome](images/circuito.png)

### 2.1. Componentes

| Componente | Quantidade | Função |
| --- | ---: | --- |
| ESP32 DevKit C V4 | 1 | Processamento, controle e comunicação |
| Protoboard | 1 | Distribuição das conexões |
| DHT22 | 1 | Medição simulada da umidade externa |
| Potenciômetro | 1 | Ajuste da amplitude da evaporação |
| Interruptor deslizante | 1 | Simulação de chuva |
| Push button verde | 1 | Início do ciclo de secagem |
| Push button azul | 1 | Incremento do setpoint |
| Push button vermelho | 1 | Decremento do setpoint |
| Servomotor | 2 | Movimentação do varal e da janela |
| LED azul | 1 | Intensidade da ventoinha |
| LED amarelo | 1 | Intensidade do desumidificador |
| LED vermelho | 1 | Alerta de umidade elevada |
| LED verde | 1 | Conclusão da assistência interna |
| Resistor de 220 Ω | 4 | Limitação da corrente dos LEDs |

### 2.2. Distribuição dos GPIOs

| GPIO | Identificação no firmware | Componente | Tipo |
| ---: | --- | --- | --- |
| 34 | `PIN_POT` | Potenciômetro | Entrada analógica |
| 35 | `PIN_RAIN` | Detector de chuva | Entrada digital |
| 23 | `PIN_DHT` | DHT22 | Comunicação digital |
| 25 | `PIN_START` | Botão Start | Entrada digital |
| 33 | `PIN_SP_UP` | Botão SP+ | Entrada digital |
| 32 | `PIN_SP_DOWN` | Botão SP− | Entrada digital |
| 19 | `PIN_SERVO_RACK` | Servo do varal | PWM |
| 18 | `PIN_SERVO_WINDOW` | Servo da janela | PWM |
| 27 | `PIN_FAN` | LED da ventoinha | PWM |
| 14 | `PIN_DEHUMIDIFIER` | LED do desumidificador | PWM |
| 13 | `PIN_HUMIDITY_ALERT` | LED de alerta | Saída digital |
| 12 | `PIN_CYCLE_COMPLETE` | LED de conclusão | Saída digital |

### 2.3. Entradas e atuadores

O potenciômetro utiliza ADC de 8 bits (0–255), mapeado para uma amplitude de evaporação de 0 a 0,4 p.p./amostra. O valor de referência é 0,2 p.p./amostra (aproximadamente 50% do curso). O DHT22 é lido a cada 2 segundos; leituras inválidas não substituem o último valor válido. A temperatura do sensor não é utilizada.

O interruptor de chuva utiliza LOW para ausência de chuva e HIGH para chuva detectada. Os botões utilizam `INPUT_PULLUP` e debounce de 20 ms. SP+ e SP− modificam a referência em passos de 1 p.p., entre 30% e 60%, com valor inicial de 50%.

Os servomotores utilizam PWM de 50 Hz. A posição 0° corresponde ao varal recolhido e à janela fechada; 90° corresponde ao varal estendido e à janela aberta. Os LEDs dos atuadores utilizam PWM de 8 bits (0–255), proporcional à intensidade de atuação entre 0% e 100%.

## 3. Organização do firmware

| Arquivo | Responsabilidade |
| --- | --- |
| `sketch.ino` | Integração dos módulos, entradas, saídas, ciclo de secagem e temporização |
| `plant.h` / `plant.cpp` | Modelo matemático da umidade e da evaporação |
| `fuzzy.h` / `fuzzy.cpp` | Inferência Mamdani, centroide e controle incremental |
| `automation.h` / `automation.cpp` | Máquina de estados, condições meteorológicas e assistência interna |
| `iot.h` / `iot.cpp` | Wi-Fi, MQTT, telemetria e comandos remotos |
| `blynk_ca.h` | Certificado público da autoridade certificadora para TLS |
| `diagram.json` | Circuito virtual e configuração do Wokwi |
| `libraries.txt` | Dependências da simulação |
| `wokwi-project.txt` | Referência ao projeto no Wokwi |

## 4. Planta matemática

A planta utiliza a equação discreta:

$$
H[k+1] = 0{,}98H[k] - 0{,}01u[k] + 0{,}02H_{ext}[k] + d[k]
$$

| Parâmetro | Valor |
| --- | ---: |
| Coeficiente de inércia | 0,98 |
| Ganho do desumidificador | 0,01 |
| Umidade interna inicial | 70% |
| Umidade externa de referência | 70% |
| Amplitude de evaporação | 0–0,4 p.p./amostra |
| Duração de referência da evaporação | 480 min |
| Período de amostragem modelado | 1 min |
| Intervalo nominal de atualização no Wokwi | 1000 ms |

A umidade interna é limitada ao intervalo de 0% a 100%. A função `calculateDisturbance()` calcula a evaporação conforme a amplitude selecionada e o tempo acumulado de assistência interna:

$$
d[k] = d_0\max(0,1-k/480)
$$

A perturbação é considerada apenas durante um ciclo ativo com o varal recolhido. O contador interno pausa durante a movimentação e a secagem externa. A planta continua sendo atualizada mesmo sem ciclo de secagem ativo, após a primeira leitura válida do DHT22.

Os parâmetros foram selecionados por simulação numérica, sem calibração física. Os tempos de resposta representam o modelo adotado, não uma previsão do desempenho de um equipamento real.

## 5. Controlador Fuzzy incremental

O controlador embarcado reproduz a configuração V5 — Teste 3, desenvolvida e validada previamente em Python. Utiliza duas entradas (erro e variação do erro), cinco conjuntos fuzzy por variável, 25 regras Mamdani, operadores mínimo e máximo, funções de pertinência triangulares e trapezoidais e defuzzificação pelo centroide.

| Parâmetro | Configuração |
| --- | --- |
| Erro | UR interna − setpoint |
| Universo do erro | −45 a 65 p.p. |
| Limites das pertinências do erro | ±1 e ±5 p.p. |
| Universo da variação do erro | −3 a 3 p.p./min |
| Limites das pertinências da variação do erro | ±0,2 e ±0,5 p.p./min |
| Universo da saída incremental | −10 a 10 p.p./amostra |
| Integração numérica do centroide | 1000 subdivisões (1001 pontos) |
| Atuação efetiva | 0–100% |

A saída incremental é somada à atuação anterior, com saturação entre 0% e 100%. No modo automático, o Fuzzy permanece habilitado enquanto o varal estiver recolhido, inclusive sem ciclo ativo. No modo manual, o usuário pode habilitar ou desabilitar o controlador. Quando desabilitado, a atuação é zerada e a memória do controlador é reinicializada.

A ventoinha não integra a malha Fuzzy. Sua intensidade é determinada separadamente pela lógica de assistência à secagem.

Os resultados da sintonia, validação dinâmica, robustez e comparação com ON/OFF estão disponíveis em [Experimentos Fuzzy](../experiments/fuzzy/README.md).

## 6. Automação do varal e da secagem

### 6.1. Modos de operação

| Função | Automático | Manual |
| --- | --- | --- |
| Varal | Conforme chuva e umidade externa, durante ciclo ativo | Conforme comando do usuário, respeitando a chuva |
| Ventoinha | 0%, 60% ou 100%, conforme assistência | 0% ou 100%, somente com varal recolhido |
| Desumidificador | Fuzzy habilitado com varal recolhido | Fuzzy habilitado ou desabilitado pelo usuário |

No modo automático, sem chuva e com ciclo ativo, a extensão é solicitada quando a umidade externa está abaixo de 70%; o recolhimento ocorre a partir de 80%. Entre 70% (inclusive) e 80% (exclusive), mantém-se a solicitação anterior. A chuva possui prioridade nos dois modos de operação.

### 6.2. Máquina de estados

A movimentação utiliza seis estados e temporização por `millis()`, com intervalo de 1 segundo por movimento simulado:

- Extensão: varal recolhido → abertura da janela → extensão do varal → varal estendido.
- Recolhimento: varal estendido → recolhimento do varal → fechamento da janela → varal recolhido.

A extensão pode ser cancelada se surgir uma condição desfavorável. O fechamento da janela é comandado após o intervalo destinado ao recolhimento do varal. Os estados representam posições estimadas por temporização, não medições físicas de posição.

### 6.3. Ventilação adaptativa e conclusão

O botão Start ou o comando remoto inicia um ciclo. No modo automático, com o varal recolhido e ciclo ativo, aplicam-se as seguintes condições:

| Tempo interno acumulado | Umidade interna | Ventoinha |
| --- | --- | ---: |
| Inferior a 480 min | Acima de SP + 3 p.p. | 100% |
| Inferior a 480 min | Até SP + 3 p.p. | 60% |
| Igual ou superior a 480 min | Acima de SP + 3 p.p. | 60% |
| Igual ou superior a 480 min | Até SP + 3 p.p. | 0% |

Na última condição, o ciclo é encerrado e o LED verde sinaliza a conclusão da assistência. A ventoinha permanece desligada durante movimentações ou secagem externa. O LED vermelho sinaliza umidade interna igual ou superior a 60%, independentemente do ciclo.

O ciclo também pode ser encerrado manualmente pelo Blynk. A conclusão automática da assistência não confirma que as roupas estejam secas; o usuário deve verificá-las.

## 7. Comunicação IoT

A comunicação utiliza a rede virtual `Wokwi-GUEST` e a Device MQTT API do Blynk.Cloud, sem broker intermediário. O cliente MQTT utiliza o servidor regional do Blynk, porta 8883, TLS com certificado de CA e autenticação por Auth Token do dispositivo. O certificado público fica no arquivo `blynk_ca.h`.

A telemetria é publicada em lote, no tópico `batch_ds`, com intervalo nominal de 2 segundos. Os comandos remotos são recebidos em `downlink/ds/<nome do Datastream>`. O firmware trata os comandos de acordo com o modo de operação e a proteção contra chuva.

### 7.1. Datastreams

| Pin | Nome | Finalidade |
| --- | --- | --- |
| V0 | `UmidadeInterna` | Umidade interna (%) |
| V1 | `UmidadeExterna` | Umidade externa (%) |
| V2 | `Setpoint` | Referência (30–60%) e ajuste remoto |
| V3 | `Erro` | Erro real da planta (p.p.) |
| V4 | `Desumidificador` | Intensidade de atuação (%) |
| V5 | `Ventoinha` | Intensidade de atuação (%) |
| V6 | `Chuva` | 0: Não; 1: Sim |
| V7 | `EstadoVaral` | Estado textual do varal |
| V8 | `EstadoJanela` | Estado textual da janela |
| V9 | `Modo` | 0: Automático; 1: Manual |
| V10 | `CicloAtivo` | Estado do ciclo |
| V11 | `ComandoVaral` | 0: Recolher; 1: Estender |
| V12 | `ComandoCiclo` | 0: Encerrar; 1: Iniciar |
| V13 | `VentoinhaManual` | 0: Desligar; 1: Ligar |
| V14 | `DesumidificadorManual` | 0: Desabilitar; 1: Habilitar |
| V15 | `TempoInterno` | Minutos de assistência interna |
| V16 | `AlertaUmidade` | 0: Normal; 1: Elevada |
| V17 | `CicloConcluido` | Indicação de conclusão |

Os comandos de posicionamento e dos atuadores manuais só são aceitos no modo manual. A chuva impede a extensão em ambos os modos. Os estados efetivos e os comandos são sincronizados com o ESP32.

### 7.2. Dashboards

Foram configurados painéis web e mobile no Blynk para monitoramento e controle do DryHome. O painel web apresenta quatro gráficos temporais: umidade interna, setpoint, erro e atuação Fuzzy. Os históricos do plano gratuito utilizam médias de 1 minuto; o horário do Blynk corresponde ao recebimento dos dados, não diretamente ao tempo da planta simulada.

As capturas das interfaces estão disponíveis em:

- [Dashboard web](images/blynk/)
- [Dashboard mobile](images/blynk/)

## 8. Bibliotecas e execução

### 8.1. Dependências

- `ESP32Servo`: controle dos servomotores.
- `DHT sensor library for ESPx` (`DHTesp`): leitura do DHT22.
- `PubSubClient`: cliente MQTT.
- `WiFi` e `WiFiClientSecure`: bibliotecas do ambiente ESP32 para comunicação de rede e TLS.

As bibliotecas externas estão registradas em `libraries.txt`.

### 8.2. Execução local

1. Abrir o [DryHome no Wokwi](https://wokwi.com/projects/482240498310890497).
2. Iniciar a simulação e aguardar a leitura válida do DHT22.
3. Ajustar a umidade externa, o detector de chuva e a amplitude de evaporação conforme o cenário desejado.
4. Pressionar Start para iniciar a secagem; utilizar SP+ e SP− para ajustar o setpoint.
5. Acompanhar os atuadores, indicadores e Serial Monitor (115200 baud).

### 8.3. Conexão com o Blynk

1. Criar um template e um dispositivo ESP32 no [Blynk Console](https://blynk.cloud/).
2. Configurar os Datastreams da seção 7.1 e os widgets dos painéis web e mobile.
3. Configurar em `iot.cpp` o servidor regional correspondente à conta.
4. Iniciar a simulação e aguardar a conexão Wi-Fi.
5. Informar o Auth Token do próprio dispositivo pelo Serial Monitor, no formato `tSEU_AUTH_TOKEN!` (sem espaços).
6. Confirmar a mensagem `MQTT conectado!` e a publicação da telemetria. Abrir o dispositivo no Blynk para monitorar e comandar o sistema.

O Auth Token é inserido durante a execução e precisa ser informado novamente após reiniciar a simulação. Não publicar o token no código, GitHub, Wokwi ou materiais de apresentação. O certificado de CA é público e não constitui uma credencial privada.

### 8.4. Reprodução do circuito

Criar um projeto ESP32 no Wokwi, copiar os arquivos de código e o `diagram.json` deste diretório, instalar as dependências de `libraries.txt` e seguir as instruções das seções anteriores. Para utilizar o Blynk, é necessário possuir um dispositivo e suas credenciais próprias.

## 9. Validação

### 9.1. Planta e componentes

Foram verificados a leitura do potenciômetro e do DHT22, o detector de chuva, os botões com debounce, os servomotores, o PWM dos LEDs e os indicadores de status.

Na validação inicial em malha aberta, com umidade externa de 70%, atuação de 50% e perturbação constante de 0,1 p.p./amostra, os resultados coincidiram com os valores esperados na precisão registrada:

| Tempo (min) | UR esperada (%) | UR obtida (%) |
| ---: | ---: | ---: |
| 1 | 69,600 | 69,600 |
| 2 | 69,208 | 69,208 |
| 3 | 68,824 | 68,824 |
| 4 | 68,447 | 68,447 |

A função de evaporação também foi validada isoladamente para amplitude inicial de 0,2 p.p./amostra:

| Tempo interno (min) | Perturbação (p.p./amostra) |
| ---: | ---: |
| 0 | 0,2000 |
| 120 | 0,1500 |
| 240 | 0,1000 |
| 360 | 0,0500 |
| 480 | 0,0000 |
| 600 | 0,0000 |

### 9.2. Controle, automação e IoT

As validações realizadas no desenvolvimento incluíram:

- Comparação numérica da implementação Fuzzy em Python e C++ e teste em malha fechada no Wokwi.
- Sequência de abertura, extensão, recolhimento e fechamento, com histerese meteorológica e prioridade da chuva.
- Modos automático e manual, gerenciamento da assistência, ventilação, evaporação e indicadores de status.
- Conexão Wi-Fi e MQTT com TLS, publicação dos 18 Datastreams e recepção de comandos.
- Sincronização do setpoint e operação remota pelos painéis web e mobile.

O encerramento da assistência foi testado com limiar de tempo reduzido temporariamente para facilitar a verificação da lógica, restaurando-se depois o valor de 480 minutos. As tentativas de reconexão foram previstas no firmware, mas a perda de comunicação e a recuperação do serviço não foram submetidas a um teste integrado específico. A disponibilidade durante falhas de rede permanece não validada.

A constante `CSV_MODE` seleciona registros da planta em formato CSV ou mensagens descritivas no Serial Monitor. Mensagens de diagnóstico da comunicação IoT podem aparecer junto aos registros CSV. Os experimentos numéricos reproduzíveis e seus gráficos estão na pasta `experiments/`.

## 10. Limitações

O DryHome é um protótipo simulado. Não foram realizados ensaios físicos de secagem, calibração de um desumidificador real, medição de consumo energético ou certificação de segurança. A planta não representa diretamente a influência da ventoinha sobre a evaporação nem a umidade dos tecidos. Os parâmetros de resposta e os tempos de assistência são hipóteses de projeto.

O controle de umidade está sujeito à capacidade do atuador: condições extremas podem causar saturação, e o sistema não possui um umidificador.

## 11. Documentação relacionada

- [Requisitos do sistema](../docs/REQUIREMENTS.md)
- [Modelagem e calibração da planta](../experiments/calibration/README.md)
- [Desenvolvimento e validação do controlador Fuzzy](../experiments/fuzzy/README.md)
- [Simulação no Wokwi](https://wokwi.com/projects/482240498310890497)
