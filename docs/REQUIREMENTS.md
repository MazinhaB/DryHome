# DryHome — Requisitos do Sistema

**Título:** DryHome - Varal Inteligente Adaptativo com Controle Fuzzy de Secagem e Gerenciamento da Umidade Residencial  
**Disciplinas:** C115 — IoT e C213 — Controle Fuzzy  

## 1. Visão geral

O DryHome é um varal sanfonado inteligente integrado à janela da residência, capaz de se expandir para o ambiente externo ou interno. O sistema prioriza a secagem natural em condições meteorológicas favoráveis e recolhe o varal quando há chuva ou outras condições desfavoráveis.

Durante a secagem interna, um controlador Fuzzy regula a intensidade de um desumidificador para controlar a umidade relativa do ambiente. A velocidade da ventoinha é ajustada conforme o tempo de assistência interna e a umidade relativa do ambiente em relação ao setpoint. O encerramento da assistência não representa uma confirmação de que as roupas estejam secas. O usuário também pode comandar a posição do varal e ligar ou desligar os atuadores pelo aplicativo.

O projeto será simulado no Wokwi, utilizando ESP32 e C/C++, com comunicação MQTT e aplicativo Blynk. Será utilizada uma única planta matemática, representando a umidade relativa interna. A evaporação das roupas será simulada como uma perturbação variável ao longo do tempo, sem medição direta da umidade dos tecidos.

## 2. Requisitos funcionais (RF)

### 2.1. Monitoramento

| ID | Requisito |
| --- | --- |
| RF01 | Monitorar a umidade relativa simulada do ambiente interno. |
| RF02 | Monitorar a umidade relativa externa por meio de um sensor DHT22 simulado. |
| RF03 | Detectar a ocorrência de chuva por meio de um sensor de chuva, representado por um interruptor na simulação. |
| RF04 | Identificar condições meteorológicas favoráveis e desfavoráveis à secagem natural. |
| RF05 | Identificar condições de umidade interna elevada conforme um limite de alerta configurado no firmware. |

### 2.2. Movimentação do varal e da janela

| ID | Requisito |
| --- | --- |
| RF06 | Abrir a janela e estender automaticamente o varal para o ambiente externo quando as condições meteorológicas forem favoráveis e houver um ciclo ativo no modo automático. |
| RF07 | Recolher automaticamente o varal quando forem detectadas condições meteorológicas desfavoráveis no modo automático; a chuva deverá provocar recolhimento também no modo manual. |
| RF08 | Fechar a janela somente após o recolhimento completo do varal. |
| RF09 | Permitir que o usuário escolha remotamente a posição interna ou externa do varal, respeitando a proteção contra chuva. |
| RF10 | Retomar a secagem natural quando as condições meteorológicas voltarem a ser favoráveis, desde que o modo automático esteja habilitado e o ciclo esteja ativo. |

### 2.3. Controle de secagem e umidade

| ID | Requisito |
| --- | --- |
| RF11 | Priorizar a secagem natural no modo automático quando as condições externas forem favoráveis. |
| RF12 | Habilitar a secagem assistida durante um ciclo ativo quando o varal estiver no ambiente interno e o modo automático estiver selecionado. |
| RF13 | Ajustar automaticamente a intensidade da ventoinha conforme o tempo acumulado de secagem interna e a umidade relativa interna em relação ao setpoint. |
| RF14 | Controlar a intensidade do desumidificador utilizando lógica Fuzzy, considerando o erro de umidade relativa interna e sua variação. |
| RF15 | Permitir o ajuste do setpoint de umidade relativa interna por meio dos botões `+` e `−`. |
| RF16 | Desligar automaticamente a ventoinha ao concluir o período de assistência interna, desde que a umidade relativa interna não ultrapasse o setpoint acrescido da tolerância definida. |
| RF17 | Manter o controle Fuzzy habilitado após o encerramento da assistência, enquanto o varal estiver na posição interna no modo automático, independentemente do estado da ventoinha. |
| RF18 | Permitir o início de um novo ciclo pelo botão local ou aplicativo e seu encerramento manual pelo aplicativo. |
| RF19 | Permitir que o usuário habilite ou desabilite o desumidificador no modo manual, mantendo o controle Fuzzy de sua intensidade quando habilitado. |
| RF20 | Permitir que o usuário ligue ou desligue a ventoinha no modo manual, quando o varal estiver no ambiente interno. |

### 2.4. Interface local e simulação

| ID | Requisito |
| --- | --- |
| RF21 | Permitir o ajuste da amplitude da perturbação causada pela evaporação das roupas, na faixa de 0 a 0,4 p.p./amostra, por meio de um potenciômetro. |
| RF22 | Permitir a simulação de chuva por meio de um interruptor. |
| RF23 | Representar a movimentação do varal e da janela por meio de dois servomotores. |
| RF24 | Representar a intensidade de atuação da ventoinha e do desumidificador por meio de LEDs controlados por PWM, com indicação dos níveis de atuação. |
| RF25 | Indicar visualmente a conclusão do ciclo de assistência interna e o alerta de umidade elevada. |

### 2.5. Comunicação IoT e aplicativo

| ID | Requisito |
| --- | --- |
| RF26 | Enviar dados de monitoramento e receber comandos utilizando o protocolo MQTT. |
| RF27 | Disponibilizar um aplicativo móvel Blynk para monitorar a umidade interna e externa, chuva, posição do varal, estado da janela, modo de operação, ciclo de secagem, tempo de secagem interna e intensidade dos atuadores. |
| RF28 | Permitir a alteração remota do setpoint de umidade. |
| RF29 | Exibir gráficos temporais da umidade interna, do setpoint, do erro e da saída do controlador Fuzzy. |
| RF30 | Permitir a seleção entre os modos automático e manual. |

### 2.6. Funcionalidades complementares (opcionais)

Os diferenciais abaixo permanecem no escopo planejado, mas serão implementados após a validação das funcionalidades essenciais, conforme a disponibilidade de tempo.

| ID | Requisito |
| --- | --- |
| RF31 | Exibir as principais variáveis e o estado de funcionamento em um display OLED local. |
| RF32 | Notificar o usuário sobre a conclusão do ciclo de assistência interna, orientando-o a verificar as roupas. |
| RF33 | Notificar o usuário quando a umidade relativa interna estiver elevada. |
| RF34 | Consultar dados de previsão meteorológica por meio da API Open-Meteo. |
| RF35 | Recolher preventivamente o varal conforme a previsão de chuva no modo automático. |
| RF36 | Estimar o consumo energético dos atuadores a partir de potências nominais assumidas e do tempo de atuação. |
| RF37 | Permitir a comparação entre o controle Fuzzy e o controle convencional ON/OFF sob condições equivalentes. |

## 3. Requisitos não funcionais (RNF)

| ID | Categoria | Requisito |
| --- | --- | --- |
| RNF01 | Plataforma | O sistema deverá utilizar ESP32 em ambiente simulado no Wokwi. |
| RNF02 | Linguagem | A implementação embarcada deverá utilizar C/C++. |
| RNF03 | Comunicação | A comunicação entre o ESP32 e a plataforma IoT deverá utilizar MQTT. |
| RNF04 | Controle | O controlador Fuzzy deverá utilizar o erro e a variação do erro como entradas. |
| RNF05 | Controle | A defuzzificação deverá utilizar o método do centroide. |
| RNF06 | Desempenho | O controlador deverá buscar estabilidade, sem oscilações sustentadas, nos três setpoints avaliados, sob as condições de projeto. |
| RNF07 | Desempenho | A planta e o controlador deverão ser atualizados periodicamente, adotando inicialmente uma atualização por segundo de execução, equivalente a um minuto simulado. |
| RNF08 | Usabilidade | As interfaces local e remota deverão apresentar claramente as informações e comandos do sistema. |
| RNF09 | Consistência | O setpoint e os estados de operação deverão ser sincronizados entre o ESP32 e o aplicativo. |
| RNF10 | Segurança | O fechamento da janela somente deverá ocorrer após o recolhimento completo do varal. |
| RNF11 | Segurança | A extensão externa do varal somente deverá ocorrer após a abertura completa da janela. |
| RNF12 | Segurança | Os comandos manuais deverão respeitar os intertravamentos e a proteção contra chuva. |
| RNF13 | Confiabilidade | O sistema deverá evitar movimentações repetitivas decorrentes de pequenas oscilações nas condições meteorológicas. |
| RNF14 | Disponibilidade | O controle local e a proteção contra chuva deverão permanecer funcionais em caso de perda da comunicação IoT. |
| RNF15 | Eficiência energética | O sistema deverá evitar o acionamento desnecessário dos atuadores elétricos. |
| RNF16 | Manutenibilidade | O código-fonte deverá ser organizado e comentado. |
| RNF17 | Versionamento | O código-fonte e os arquivos de simulação deverão ser versionados no GitHub. |
| RNF18 | Reprodutibilidade | A simulação deverá permitir a reprodução dos experimentos sob as mesmas condições iniciais e perturbações. |
| RNF19 | Modelagem | A simulação deverá utilizar uma única planta de umidade relativa interna, com a evaporação das roupas representada como perturbação. |

> Os requisitos de segurança descrevem comportamentos simulados e não representam certificação de segurança de um produto físico.

## 4. Regras de funcionamento

### 4.1. Modos de operação

| Função | Automático | Manual |
| --- | --- | --- |
| Posição do varal | Conforme as condições meteorológicas durante o ciclo | Conforme comando do usuário, respeitando a proteção contra chuva |
| Desumidificador | Controle Fuzzy habilitado quando o varal estiver dentro | Usuário habilita ou desabilita; quando habilitado, a intensidade é regulada pelo Fuzzy |
| Ventoinha | Controle adaptativo durante a secagem interna | Usuário liga ou desliga; acionamento somente na posição interna |

A chuva tem prioridade sobre qualquer comando de extensão externa. Ao recolher o varal manualmente, ele permanecerá na posição interna até novo comando do usuário ou retorno ao modo automático. Para estender, primeiro abrir a janela; para recolher, primeiro recolher o varal e depois fechar a janela. A ventoinha permanece desligada durante a movimentação e na posição externa.

### 4.2. Critérios meteorológicos

| Condição | Ação no modo automático, durante ciclo ativo |
| --- | --- |
| Chuva detectada | Recolher o varal |
| Previsão de chuva, se a API estiver integrada | Recolher preventivamente |
| Sem chuva, sem alerta de previsão e umidade externa abaixo de 70% | Estender o varal para fora |
| Umidade externa igual ou superior a 80% | Recolher o varal |
| Umidade externa entre 70% (inclusive) e 80% (exclusive), sem chuva ou alerta | Manter a posição atual |

Os limites de 70% e 80% são valores iniciais de projeto. A histerese evita movimentações repetitivas. A integração meteorológica é complementar: o sensor de chuva simulado deverá funcionar independentemente da API.

### 4.3. Controle Fuzzy

| Parâmetro | Definição inicial |
| --- | --- |
| Variável controlada | Umidade relativa interna (UR) |
| Variável manipulada | Intensidade do desumidificador (0–100%) |
| Entrada 1 | Erro: UR − setpoint |
| Entrada 2 | Variação do erro entre amostras consecutivas |
| Inferência | Mamdani |
| Defuzzificação | Centroide |
| Setpoint padrão | 50% |
| Faixa de ajuste | 30–60%, em passos de 1 ponto percentual |
| Setpoints experimentais | 40%, 50% e 55%, com autoridade de controle verificada em malha aberta nas condições de referência |
| Perturbações | Evaporação simulada das roupas e influência da umidade externa |

O desumidificador apenas remove umidade. A calibração em malha aberta confirmou a autoridade de controle nos três setpoints nas condições de referência. Em condições mais extremas, o atuador poderá saturar ou o setpoint poderá exigir umidificação, que não faz parte do sistema. O desempenho em malha fechada ainda deverá ser validado.

### 4.4. Ventilação adaptativa

A tabela aplica-se à operação automática, durante um ciclo ativo. O tempo mínimo de assistência interna será de 8 horas simuladas (480 minutos). A tolerância inicial em relação ao setpoint será de 3 pontos percentuais (p.p.).

| Condição | Intensidade da ventoinha |
| --- | ---: |
| Varal interno, tempo inferior a 8 h e UR interna acima do setpoint + 3 p.p. | 100% |
| Varal interno, tempo inferior a 8 h e UR interna igual ou abaixo do setpoint + 3 p.p. | 60% |
| Varal interno, tempo igual ou superior a 8 h e UR interna acima do setpoint + 3 p.p. | 60% |
| Varal interno, tempo igual ou superior a 8 h e UR interna igual ou abaixo do setpoint + 3 p.p. | 0% |
| Varal externo, em movimentação ou sem ciclo ativo | 0% |

O tempo de assistência será acumulado enquanto o ciclo estiver ativo e o varal estiver na posição interna, pausado durante a secagem externa ou movimentação e reiniciado ao iniciar um novo ciclo. A intensidade da ventoinha não dependerá diretamente da saída do controlador Fuzzy.

O período de 8 horas é uma referência de projeto, não um tempo de secagem comprovado para o DryHome. A tolerância de 3 p.p. deverá ser avaliada nos testes de funcionamento. O limite inicial proposto para alerta de umidade elevada é UR interna igual ou superior a 60%, independentemente do setpoint.

### 4.5. Conclusão do ciclo de assistência

No modo automático, o ciclo de assistência interna será encerrado quando o tempo acumulado atingir pelo menos 8 horas simuladas e a umidade interna estiver igual ou abaixo do setpoint acrescido da tolerância de 3 p.p. Caso a umidade permaneça acima desse limite, a ventilação continuará a 60% até que a condição de encerramento seja atendida.

Ao encerrar a assistência, o sistema deverá desligar a ventoinha, sinalizar a conclusão, encerrar o ciclo e manter o controle Fuzzy da umidade interna habilitado enquanto o varal permanecer na posição interna no modo automático. A notificação complementar deverá informar: "Ciclo de secagem assistida concluído. Verifique suas roupas."

O usuário poderá prolongar a ventilação pelo modo manual. Na secagem externa, o encerramento do ciclo será manual pelo aplicativo. A conclusão da assistência não será utilizada como indicação de que as roupas estão efetivamente secas.

### 4.6. Interfaces de operação

| Comando ou funcionalidade | Painel Wokwi | Blynk |
| --- | :---: | :---: |
| Ajustar setpoint (+/−) | Sim | Sim |
| Iniciar novo ciclo | Sim | Sim |
| Encerrar ciclo manualmente | — | Sim |
| Recolher ou estender varal | — | Sim |
| Selecionar modo automático ou manual | — | Sim |
| Habilitar/desabilitar desumidificador (manual) | — | Sim |
| Ligar/desligar ventoinha (manual) | — | Sim |
| Simular chuva | Sim | — |
| Simular umidade externa (DHT22) | Sim | — |
| Ajustar perturbação de evaporação (potenciômetro) | Sim | — |
| Monitorar atuadores | Sim (LEDs) | Sim |
| Visualizar gráficos temporais | — | Sim |
| Receber notificações | — | Opcional |

### 4.7. Modelagem matemática e parâmetros da simulação

A planta de umidade interna foi calibrada por meio de experimentos numéricos em malha aberta. A equação discreta utilizada é:

$$
H[k+1] = aH[k] - bu[k] + (1-a)H_{ext}[k] + d[k]
$$

| Parâmetro | Valor selecionado |
| --- | ---: |
| Coeficiente de inércia (a) | 0,98 |
| Ganho do desumidificador (b) | 0,01 |
| Umidade interna inicial | 70% |
| Umidade externa de referência | 70% |
| Perturbação constante de referência | 0,1 p.p./amostra |
| Perturbação inicial da secagem | 0,2 p.p./amostra |
| Faixa de ajuste da amplitude da perturbação | 0–0,4 p.p./amostra |
| Duração de referência da evaporação simulada | 480 min |
| Intervalo de amostragem simulado | 1 min |
| Intervalo inicial de execução no Wokwi | 1 s |
| Faixa de umidade relativa simulada | 0–100% |
| Faixa de atuação do desumidificador | 0–100% |

Durante um ciclo de secagem interna, a evaporação será representada pela perturbação:

$$
d[k] = d_0 \max\left(0,1-\frac{k}{N}\right)
$$

em que $d_0$ representa a amplitude da perturbação, ajustável entre 0 e 0,4 p.p./amostra por meio do potenciômetro, tendo
0,2 p.p./amostra como valor de referência. $N=480$ corresponde ao número de amostras, e $k$ representa o número acumulado de minutos simulados de secagem interna desde o início do ciclo.

O termo de evaporação será nulo enquanto o varal estiver externo ou em movimentação, ou quando não houver ciclo ativo. Essa aproximação não modela a velocidade real de secagem externa nem o efeito da ventoinha sobre a evaporação. Nas condições de referência, os setpoints de 40%, 50% e 55% exigem, respectivamente, 70%, 50% e 40% de atuação em regime permanente. A faixa de equilíbrio alcançável é de 25% a 75% de umidade relativa interna nessas condições.

Os parâmetros são hipóteses de modelagem selecionadas por simulação numérica, sem validação em ambiente físico. A descrição dos sete experimentos e seus resultados está disponível em [Calibração da Planta](../experiments/calibration/README.md).

## 5. Priorização

| Prioridade | Funcionalidades |
| --- | --- |
| Essencial | Planta de umidade interna, calibração, Fuzzy, ajuste de setpoint, perturbações via DHT22 e potenciômetro, PWM, MQTT, Blynk, gráficos e análise de desempenho. |
| Alta | Automação do varal e da janela, proteção contra chuva, ventilação adaptativa e comandos manuais no aplicativo. |
| Complementar | Open-Meteo, recolhimento preventivo, consumo energético, notificações, comparação Fuzzy/ON/OFF e display OLED. |
