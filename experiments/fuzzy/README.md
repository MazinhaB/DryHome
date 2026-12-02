# Desenvolvimento e validação do controlador Fuzzy

Este diretório contém os experimentos realizados em Python para o desenvolvimento, sintonia e validação do controlador Fuzzy responsável pelo gerenciamento da umidade interna no projeto DryHome.

Os experimentos foram realizados antes da implementação do controlador em C++ no ESP32, permitindo avaliar seu comportamento em diferentes condições de operação.

## 1. Estrutura do controlador

O controlador utiliza inferência Fuzzy do tipo Mamdani, com:

- Duas variáveis de entrada: erro e variação do erro de umidade;
- Uma variável de saída;
- Cinco conjuntos fuzzy para cada variável;
- Funções de pertinência triangulares e trapezoidais;
- Base de 25 regras fuzzy;
- Operadores mínimo e máximo para inferência e agregação;
- Defuzzificação pelo método do centroide.

## 2. Evolução do controlador

O desenvolvimento foi dividido em cinco versões, permitindo avaliar progressivamente o impacto das alterações realizadas.

| Versão | Características |
|---|---|
| V1 | Controlador absoluto com matriz de regras e funções de pertinência iniciais. |
| V2 | Revisão da matriz de regras fuzzy. |
| V3 | Ajuste das funções de pertinência do erro. |
| V4 | Ajuste das funções de pertinência da variação do erro. |
| V5 | Implementação do controle incremental e sintonia da resposta dinâmica. |

A versão V5 foi selecionada para implementação no sistema embarcado por apresentar melhor capacidade de compensação de perturbações e redução do erro em regime permanente, respeitando os limites de atuação do sistema.

## 3. Configuração definitiva

A configuração selecionada corresponde ao Teste 3 da sintonia do controlador incremental.

| Parâmetro | Valor |
|---|---|
| Universo de discurso do erro | −45 a 65 p.p. |
| Limites das pertinências do erro | ±1 e ±5 p.p. |
| Universo de discurso da variação do erro | −3 a 3 p.p./min |
| Limites das pertinências da variação do erro | ±0,2 e ±0,5 p.p./min |
| Universo de discurso da saída incremental | −10 a 10 p.p./amostra |
| Limites da atuação do desumidificador | 0 a 100% |
| Período de amostragem | 1 minuto simulado |

A saída do controlador incremental representa a alteração da intensidade do desumidificador em relação à amostra anterior. A atuação efetiva é acumulada e limitada ao intervalo de 0 a 100%.

## 4. Experimentos realizados

Foram realizados os seguintes experimentos:

- Validação numérica das funções de pertinência;
- Verificação da cobertura dos universos de discurso;
- Validação da fuzzificação, inferência e defuzzificação;
- Simulação em malha fechada;
- Comparação das matrizes de regras;
- Sintonia das funções de pertinência;
- Testes com setpoints de 40%, 50% e 55%;
- Testes de robustez com diferentes condições de umidade externa e evaporação;
- Comparação entre controle absoluto e incremental;
- Sintonia do controlador incremental;
- Testes com evaporação decrescente;
- Testes com mudanças de setpoint, umidade externa e evaporação;
- Comparação com um controlador ON/OFF com histerese;
- Geração e validação da superfície de controle.

## 5. Indicadores de desempenho

O desempenho dos controladores foi avaliado por meio dos seguintes indicadores:

- Erro final;
- Erro absoluto médio (MAE);
- Raiz do erro quadrático médio (RMSE);
- Tempo de acomodação em uma faixa de ±1 p.p. em relação ao setpoint;
- Atuação média e máxima;
- Variação total e máxima da atuação.

A seleção da configuração definitiva considerou tanto a precisão do controle quanto a suavidade da resposta, evitando oscilações excessivas e variações abruptas na intensidade do desumidificador.

## 6. Resultados e limitações

Os experimentos demonstraram que o controlador incremental é capaz de reduzir o erro em regime permanente e compensar alterações nas condições de operação quando o setpoint é alcançável.

Em comparação com o controlador ON/OFF, o controlador Fuzzy apresentou uma atuação mais gradual e menor oscilação contínua da umidade em torno do setpoint.

Entretanto, o sistema apresenta limitações relacionadas à capacidade de atuação do desumidificador. Em condições extremas de umidade externa e evaporação, a atuação máxima pode ser insuficiente para atingir o setpoint. Da mesma forma, o sistema não possui um atuador capaz de aumentar diretamente a umidade interna.

A validação foi realizada utilizando um modelo matemático simulado, não representando uma validação experimental em ambiente físico.

## 7. Execução dos experimentos

Os scripts utilizam Python e as bibliotecas NumPy e Matplotlib.

Instalação das dependências:

`python -m pip install numpy matplotlib`

Geração das funções de pertinência:

`python experiments/fuzzy/funcoes_pertinencia.py`

Testes do controlador Fuzzy:

`python experiments/fuzzy/controlador_fuzzy.py`

Simulações e validação em malha fechada:

`python experiments/fuzzy/validacao_fuzzy.py`

Geração da superfície de controle:

`python experiments/fuzzy/superficie_controle.py`

## 8. Resultados gráficos

Os gráficos gerados durante os experimentos estão disponíveis no diretório [results/](results/), incluindo as funções de pertinência, comparações entre as versões do controlador e respostas do sistema em diferentes condições de operação.

Esses resultados fundamentam a escolha do controlador Fuzzy incremental utilizado no DryHome.