# Calibração da Planta
A planta de umidade relativa interna é representada por um modelo discreto de primeira ordem:

$$
H[k] = aH[k-1] - bu[k] + (1-a)H_{ext}[k] + d[k]
$$

Em que:

- $H[k]$: umidade relativa interna;
- $H_{ext}[k]$: umidade relativa externa;
- $a$: coeficiente de inércia;
- $b$: ganho do desumidificador;
- $u[k]$: intensidade de atuação do desumidificador;
- $d[k]$: perturbação causada pela evaporação das roupas;
- $k$: instante de amostragem.

## 1. Definição do coeficiente de inércia (a)

Foram realizadas simulações em malha aberta para comparar o comportamento da planta considerando diferentes coeficientes de inércia.

### Condições do experimento

| Parâmetro | Valor |
|---|---:|
| Umidade interna inicial | 70% |
| Umidade externa | 70% |
| Equilíbrio desejado | 50% |
| Atuação do desumidificador | 50% |
| Perturbação constante | 0,1 p.p./amostra |
| Intervalo de amostragem | 1 min |
| Duração da simulação | 480 min |

O ganho do desumidificador foi recalculado para cada coeficiente de inércia, garantindo o mesmo ponto de equilíbrio e permitindo comparar a velocidade de resposta das plantas.

### Resultados

<table>
    <tr>
        <td>
            <img src="results/01_inertia.png" width="600"
                 alt="Comparação dos coeficientes de inércia">
        </td>
        <td>
            <table>
                <tr>
                    <th>a</th>
                    <th>b</th>
                    <th>Umidade final</th>
                    <th>Tempo de resposta (95%)</th>
                </tr>
                <tr>
                    <td>0,90</td>
                    <td>0,042</td>
                    <td>50,00%</td>
                    <td>29 min</td>
                </tr>
                <tr>
                    <td>0,95</td>
                    <td>0,022</td>
                    <td>50,00%</td>
                    <td>59 min</td>
                </tr>
                <tr>
                    <td><b>0,98</b></td>
                    <td><b>0,010</b></td>
                    <td><b>50,00%</b></td>
                    <td><b>149 min</b></td>
                </tr>
                <tr>
                    <td>0,99</td>
                    <td>0,006</td>
                    <td>50,16%</td>
                    <td>299 min</td>
                </tr>
            </table>
        </td>
    </tr>
</table>

### Conclusão

Foi selecionado o coeficiente de inércia **a = 0,98**, por apresentar um comportamento gradual e um tempo de resposta intermediário entre os valores avaliados.

A escolha representa uma hipótese de modelagem adequada aos objetivos da simulação, sem validação experimental em um ambiente físico.

## 2. Definição do ganho do desumidificador (b)

Após a definição do coeficiente de inércia, foram realizadas simulações em malha aberta para avaliar diferentes ganhos do desumidificador, mantendo constantes as demais condições de operação.

### Condições do experimento

| Parâmetro | Valor |
|---|---:|
| Coeficiente de inércia | 0,98 |
| Umidade interna inicial | 70% |
| Umidade externa | 70% |
| Equilíbrio desejado | 50% |
| Atuação do desumidificador | 50% |
| Perturbação constante | 0,1 p.p./amostra |
| Duração da simulação | 480 min |

### Resultados

<table>
    <tr>
        <td>
            <img src="results/02_gain.png" width="600" alt="Comparação dos ganhos do desumidificador">
        </td>
        <td>
            <table>
                <tr>
                    <th>b</th>
                    <th>Umidade final</th>
                    <th>Análise</th>
                </tr>
                <tr>
                    <td>0,006</td>
                    <td>60,00%</td>
                    <td>Acima do valor desejado</td>
                </tr>
                <tr>
                    <td>0,008</td>
                    <td>55,00%</td>
                    <td>Acima do valor desejado</td>
                </tr>
                <tr>
                    <td><b>0,010</b></td>
                    <td><b>50,00%</b></td>
                    <td>Equilíbrio</td>
                </tr>
                <tr>
                    <td>0,012</td>
                    <td>45,00%</td>
                    <td>Abaixo do valor desejado</td>
                </tr>
                <tr>
                    <td>0,014</td>
                    <td>40,00%</td>
                    <td>Abaixo do valor desejado</td>
                </tr>
            </table>
        </td>
    </tr>
</table>

### Conclusão

Foi selecionado o ganho **b = 0,01**, pois permite atingir o ponto de equilíbrio de 50% de umidade relativa com o desumidificador operando a 50% de sua capacidade, nas condições de referência. Essa escolha proporciona margem para aumentar ou reduzir a atuação do desumidificador diante de perturbações ambientais.

## 3. Verificação da autoridade de controle

Após a definição dos coeficientes de inércia e ganho, foram realizadas simulações em malha aberta para verificar a capacidade do desumidificador de atingir os três setpoints experimentais e determinar os limites de atuação da planta.

### Condições do experimento

| Parâmetro | Valor |
|---|---:|
| Coeficiente de inércia | 0,98 |
| Ganho do desumidificador | 0,01 |
| Umidade interna inicial | 70% |
| Umidade externa | 70% |
| Perturbação constante | 0,1 p.p./amostra |
| Setpoints experimentais | 40%, 50% e 55% |
| Duração da simulação | 480 min |

### Resultados

<table>
    <tr>
        <td>
            <img src="results/03_authority.png" width="600" alt="Verificação da autoridade de controle">
        </td>
        <td>
            <table>
                <tr>
                    <th>Atuação</th>
                    <th>Umidade final</th>
                    <th>Condição</th>
                </tr>
                <tr>
                    <td>0%</td>
                    <td>75,00%</td>
                    <td>Limite superior</td>
                </tr>
                <tr>
                    <td>40%</td>
                    <td>55,00%</td>
                    <td>SP3</td>
                </tr>
                <tr>
                    <td>50%</td>
                    <td>50,00%</td>
                    <td>SP2</td>
                </tr>
                <tr>
                    <td>70%</td>
                    <td>40,00%</td>
                    <td>SP1</td>
                </tr>
                <tr>
                    <td>100%</td>
                    <td>25,00%</td>
                    <td>Limite inferior</td>
                </tr>
            </table>
        </td>
    </tr>
</table>

### Conclusão

- Nas condições de referência, a planta apresentou uma faixa de operação entre 25% e 75% de umidade relativa interna.
- Os três setpoints experimentais foram alcançados sem saturação do atuador, confirmando a autoridade de controle do desumidificador nas condições avaliadas.
- O ponto de operação intermediário exige 50% de atuação, proporcionando margem para compensar perturbações.
- Os resultados confirmam a adequação inicial dos parâmetros **a = 0,98** e **b = 0,01** para a planta simulada.

## 4. Influência da umidade externa

Foram avaliadas diferentes condições de umidade externa, mantendo a atuação do desumidificador constante em 50%, a = 0,98, b = 0,01 e d = 0,1.

### Resultados

<table>
    <tr>
        <td>
            <img src="results/04_external_humidity.png" width="600" alt="Influência da umidade externa">
        </td>
        <td>
            <table>
                <tr>
                    <th>UR externa</th>
                    <th>UR final</th>
                </tr>
                <tr><td>40%</td><td>20,00%</td></tr>
                <tr><td>60%</td><td>40,00%</td></tr>
                <tr><td>70%</td><td>50,00%</td></tr>
                <tr><td>80%</td><td>60,00%</td></tr>
                <tr><td>90%</td><td>70,00%</td></tr>
            </table>
        </td>
    </tr>
</table>

### Conclusão

A umidade externa influencia diretamente o ponto de equilíbrio da planta. A atuação constante do desumidificador pode ser
excessiva ou insuficiente conforme as condições ambientais, justificando a utilização de um controlador em malha fechada.

## 5. Influência da evaporação das roupas

Foram avaliadas diferentes intensidades de evaporação, representadas pelo parâmetro d, mantendo a umidade externa em 70% e a atuação do desumidificador em 50%.

Os valores de d são hipóteses de simulação utilizadas para avaliar a sensibilidade da planta às perturbações.

### Resultados

<table>
    <tr>
        <td>
            <img src="results/05_evaporation.png" width="600" alt="Influência da evaporação das roupas">
        </td>
        <td>
            <table>
                <tr>
                    <th>d (p.p./amostra)</th>
                    <th>UR final</th>
                </tr>
                <tr><td>0,0</td><td>45,00%</td></tr>
                <tr><td>0,1</td><td>50,00%</td></tr>
                <tr><td>0,2</td><td>55,00%</td></tr>
                <tr><td>0,3</td><td>60,00%</td></tr>
                <tr><td>0,4</td><td>65,00%</td></tr>
            </table>
        </td>
    </tr>
</table>

### Conclusão

Cada incremento de 0,1 p.p./amostra na perturbação provocou um aumento de 5 pontos percentuais na umidade de equilíbrio.

## 6. Perturbação variável ao longo do tempo

Para representar a redução progressiva da evaporação durante a secagem, foi utilizada uma aproximação linear, com perturbação inicial de 0,2 p.p./amostra e duração de referência de 480 minutos (valor hipotético). Ela é calculada por meio da seguinte expressão:

$$
d[k] = d_0 \max\left(0, 1-\frac{k}{N}\right)
$$

Onde $d_0 = 0,2$ p.p./amostra representa a perturbação inicial e $N = 480$ corresponde ao número de amostras até o término da evaporação simulada.

A simulação foi executada durante 600 minutos, mantendo a atuação do desumidificador em 50%.

### Resultados

<table>
    <tr>
        <td>
            <img src="results/06_variable_disturbance.png" width="500" alt="Resposta à perturbação variável">
        </td>
        <td>
            <table>
                <tr>
                    <th>Instante</th>
                    <th>UR interna</th>
                </tr>
                <tr><td>Inicial</td><td>70,00%</td></tr>
                <tr><td>Após 8h</td><td>46,04%</td></tr>
                <tr><td>Após 10h</td><td>45,09%</td></tr>
                <tr><td>Equilíbrio teórico</td><td>45,00%</td></tr>
            </table>
        </td>
    </tr>
</table>

### Conclusão

A redução progressiva da perturbação fez com que a umidade interna diminuísse abaixo do setpoint desejado, devido à atuação constante do desumidificador.

## 7. Autoridade de controle diante das perturbações

Foram calculadas as intensidades de atuação necessárias para atingir os três setpoints experimentais em diferentes condições de umidade externa e evaporação.

### Resultados

| Cenário | UR externa | d | SP 40% | SP 50% | SP 55% |
|---|---:|---:|---:|---:|---:|
| Referência | 70% | 0,1 | 70% | 50% | 40% |
| Dia úmido | 80% | 0,2 | 100% | 80% | 70% |
| Dia muito úmido | 90% | 0,2 | 120% | 100% | 90% |
| Perturbação intensa | 90% | 0,4 | 140% | 120% | 110% |
| Dia seco | 40% | 0,0 | 0% | -20% | -30% |

Valores superiores a 100% indicam capacidade insuficiente de desumidificação. Valores negativos indicam que seria necessário adicionar umidade ao ambiente.

### Conclusão

Os parâmetros selecionados permitem atingir os três setpoints nas condições de referência, com margem de atuação suficiente. Porém, perturbações intensas podem provocar a saturação do atuador.

## 8. Parâmetros selecionados

| Parâmetro | Valor |
|---|---:|
| Coeficiente de inércia (a) | 0,98 |
| Ganho do desumidificador (b) | 0,01 |
| Umidade interna inicial | 70% |
| Umidade externa de referência | 70% |
| Perturbação de referência | 0,1 p.p./amostra |
| Perturbação inicial da secagem | 0,2 p.p./amostra |
| Duração de referência da evaporação | 480 min |
| Intervalo de amostragem simulado | 1 min |
| Setpoint padrão | 50% |
| Setpoints experimentais | 40%, 50% e 55% |
| Faixa de atuação | 0–100% |

Os experimentos em malha aberta permitiram selecionar os parâmetros da planta, avaliar a influência das perturbações e identificar os limites do atuador. A planta será utilizada na implementação embarcada e na avaliação do controlador Fuzzy em malha fechada. Os resultados correspondem a experimentos numéricos, sem validação em um ambiente físico.