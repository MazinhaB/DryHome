# DryHome — Firmware e Circuito Virtual

## 1. Visão geral

A implementação embarcada do DryHome utiliza um ESP32 DevKit C V4, programado em C/C++ e simulado na plataforma Wokwi.

O circuito virtual representa os sensores, comandos locais, atuadores e indicadores visuais do sistema. A umidade relativa interna é representada por uma planta matemática implementada no firmware, permitindo avaliar a atuação do controlador Fuzzy em ambiente simulado.

## 2. Circuito virtual

![Circuito virtual do DryHome](images/circuito.png)

### 2.1. Componentes

| Componente | Quantidade | Função |
| --- | ---: | --- |
| ESP32 DevKit C V4 | 1 | Processamento, controle e comunicação |
| Protoboard | 1 | Distribuição das conexões |
| DHT22 | 1 | Monitoramento da umidade relativa externa |
| Potenciômetro | 1 | Ajuste da perturbação de evaporação das roupas |
| Interruptor deslizante | 1 | Simulação da ocorrência de chuva |
| Push button verde | 1 | Início do ciclo de secagem |
| Push button azul | 1 | Incremento do setpoint |
| Push button vermelho | 1 | Decremento do setpoint |
| Servomotor | 2 | Movimentação do varal e da janela |
| LED azul | 1 | Representação da intensidade da ventoinha |
| LED amarelo | 1 | Representação da intensidade do desumidificador |
| LED vermelho | 1 | Alerta de umidade interna elevada |
| LED verde | 1 | Indicação de conclusão da assistência interna |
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

## 3. Configuração das entradas

### 3.1. Potenciômetro

O potenciômetro permite ajustar a amplitude da perturbação provocada pela evaporação das roupas.

A conversão analógica utiliza resolução de 8 bits, com valores entre 0 e 255, convertidos para uma amplitude entre 0 e 0,4 p.p./amostra.

| Posição do potenciômetro | Amplitude nominal da perturbação |
| ---: | ---: |
| 0% | 0,0 |
| 25% | 0,1 |
| 50% | 0,2 |
| 75% | 0,3 |
| 100% | 0,4 |

O valor de referência adotado durante a modelagem da evaporação é de 0,2 p.p./amostra.

### 3.2. Sensor DHT22

O DHT22 representa a medição da umidade relativa externa. As leituras são realizadas a cada dois segundos, utilizando temporização com `millis()`. Quando uma leitura inválida é identificada, o último valor válido é preservado. A temperatura disponibilizada pelo sensor não é utilizada, pois o projeto considera uma única planta matemática de umidade relativa interna.

### 3.3. Detector de chuva

A ocorrência de chuva é representada por um interruptor deslizante.

| Estado lógico | Condição |
| --- | --- |
| LOW | Ausência de chuva |
| HIGH | Chuva detectada |

### 3.4. Botões de comando

Os botões operam em nível lógico baixo quando pressionados, utilizando a configuração `INPUT_PULLUP`. O firmware implementa detecção de pressionamento com debounce de 20 ms, evitando múltiplos acionamentos involuntários.

| Botão | Função |
| --- | --- |
| Start | Iniciar ciclo de secagem |
| SP+ | Incrementar o setpoint em 1 p.p. |
| SP− | Decrementar o setpoint em 1 p.p. |

O setpoint inicial é de 50%, com faixa de ajuste entre 30% e 60%.

## 4. Configuração dos atuadores

### 4.1. Servomotores

Os servomotores representam a movimentação do varal e da janela, utilizando sinais PWM com frequência de 50 Hz.

| Atuador | Posição de 0° | Posição de 90° |
| --- | --- | --- |
| Servo do varal | Recolhido | Estendido |
| Servo da janela | Fechada | Aberta |

O sistema é inicializado com o varal recolhido e a janela fechada.

### 4.2. Ventoinha e desumidificador

A atuação da ventoinha e do desumidificador é representada pela intensidade luminosa dos LEDs azul e amarelo, respectivamente.

Os valores de atuação entre 0% e 100% são convertidos para valores PWM entre 0 e 255.

### 4.3. Indicadores de status

| LED | Indicação prevista |
| --- | --- |
| Vermelho | Umidade relativa interna elevada |
| Verde | Ciclo de assistência interna concluído |

Os indicadores são inicializados desligados.

## 5. Parâmetros do firmware

| Parâmetro | Valor |
| --- | --- |
| Taxa de comunicação serial | 115200 baud |
| Resolução do ADC | 8 bits |
| Resolução do PWM dos LEDs | 8 bits |
| Frequência dos servomotores | 50 Hz |
| Debounce dos botões | 20 ms |
| Intervalo de leitura do DHT22 | 2000 ms |
| Tolerância de atualização serial da umidade externa | 0,5 p.p. |
| Tolerância de atualização serial da perturbação | 0,005 p.p./amostra |
| Setpoint inicial | 50% |
| Setpoint mínimo | 30% |
| Setpoint máximo | 60% |

## 6. Bibliotecas utilizadas

- `ESP32Servo`: controle dos servomotores.
- `DHTesp`: comunicação com o sensor DHT22, disponibilizada pela biblioteca DHT sensor library for ESPx.

As dependências do projeto estão registradas no arquivo `libraries.txt`.

## 7. Execução da simulação

### 7.1. Acesso direto

1. Acessar o [projeto DryHome no Wokwi](https://wokwi.com/projects/482240498310890497).
2. Iniciar a simulação.
3. Interagir com os componentes e acompanhar as informações pelo Serial Monitor.

### 7.2. Reprodução do projeto

1. Criar um projeto ESP32 na plataforma [Wokwi](https://wokwi.com/).
2. Carregar os arquivos `sketch.ino`, `diagram.json`, `plant.h` e `plant.cpp`.
3. Instalar as bibliotecas indicadas em `libraries.txt`.
4. Iniciar a simulação.

## 8. Validação inicial do circuito

Os seguintes testes individuais foram realizados:

- [x] Leitura analógica do potenciômetro.
- [x] Conversão da amplitude da perturbação.
- [x] Leitura da umidade externa pelo DHT22.
- [x] Ajuste independente das duas perturbações.
- [x] Detecção de chuva.
- [x] Funcionamento dos botões Start, SP+ e SP−.
- [x] Limitação do setpoint.
- [x] Detecção de pressionamento e debounce.
- [x] Movimentação individual dos servomotores.
- [x] Variação da intensidade luminosa dos LEDs PWM.
- [x] Funcionamento simultâneo dos servomotores e LEDs PWM.
- [x] Acionamento dos LEDs de status.

A validação inicial confirma o funcionamento individual dos componentes no ambiente simulado. A planta matemática foi implementada e validada em malha aberta, conforme descrito na seção seguinte.

## 9. Implementação e validação da planta matemática

### 9.1. Organização modular

A implementação da planta matemática foi separada do arquivo principal do firmware, utilizando os seguintes arquivos:

| Arquivo | Responsabilidade |
| --- | --- |
| `sketch.ino` | Leitura das entradas, temporização, integração dos módulos e comunicação serial |
| `plant.h` | Declaração das funções da planta matemática |
| `plant.cpp` | Implementação da equação da planta e do modelo de evaporação |

### 9.2. Parâmetros da planta

| Parâmetro | Valor |
| --- | ---: |
| Coeficiente de inércia (a) | 0,98 |
| Ganho do desumidificador (b) | 0,01 |
| Umidade interna inicial | 70% |
| Intervalo de atualização | 1000 ms |
| Intervalo de amostragem simulado | 1 min |
| Duração de referência da evaporação | 480 min |
| Faixa da amplitude da perturbação | 0–0,4 p.p./amostra |

A atualização da planta utiliza temporização com `millis()`, permitindo a execução periódica do modelo sem interromper continuamente a leitura das entradas.

A função `updatePlant()` calcula a umidade relativa interna da próxima amostra, enquanto a função `calculateDisturbance()` calcula a perturbação de evaporação em função da amplitude selecionada pelo potenciômetro e do tempo simulado de secagem.

### 9.3. Validação em malha aberta

Inicialmente, a planta foi avaliada com umidade externa de 70%, atuação constante do desumidificador de 50% e perturbação constante de 0,1 p.p./amostra.

| Tempo simulado (min) | Umidade esperada (%) | Umidade obtida (%) |
| ---: | ---: | ---: |
| 1 | 69,600 | 69,600 |
| 2 | 69,208 | 69,208 |
| 3 | 68,824 | 68,824 |
| 4 | 68,447 | 68,447 |

Os resultados coincidiram com os valores teóricos na precisão apresentada pelo Serial Monitor. Em seguida, foram realizadas alterações independentes na umidade externa e na amplitude da perturbação de evaporação, verificando a resposta da umidade interna.

### 9.4. Validação da perturbação variável

A função de evaporação foi testada diretamente com amplitude de referência de 0,2 p.p./amostra.

| Tempo simulado (min) | Perturbação esperada | Perturbação obtida |
| ---: | ---: | ---: |
| 0 | 0,2000 | 0,2000 |
| 120 | 0,1500 | 0,1500 |
| 240 | 0,1000 | 0,1000 |
| 360 | 0,0500 | 0,0500 |
| 480 | 0,0000 | 0,0000 |
| 600 | 0,0000 | 0,0000 |

Os resultados confirmaram a redução progressiva da perturbação e sua limitação inferior em zero.

### 9.5. Coleta de dados experimentais

O firmware disponibiliza dois modos de comunicação serial, selecionados pela constante `CSV_MODE`:

- `false`: mensagens descritivas para monitoramento e depuração.
- `true`: registros em formato CSV para análise experimental.

Os dados coletados incluem:

| Variável | Unidade |
| --- | --- |
| Tempo simulado | min |
| Umidade relativa interna | % |
| Umidade relativa externa | % |
| Setpoint | % |
| Erro de umidade | p.p. |
| Intensidade do desumidificador | % |
| Perturbação de evaporação | p.p./amostra |

Os registros em CSV serão utilizados posteriormente para geração de gráficos e análise de desempenho em Python.

## 10. Documentação relacionada

- [Requisitos do sistema](../docs/REQUIREMENTS.md)
- [Modelagem e calibração da planta](../experiments/calibration/README.md)