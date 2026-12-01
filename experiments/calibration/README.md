# Calibração da Planta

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

Foi selecionado o ganho **b = 0,01**, pois permite atingir o ponto de equilíbrio de 50% de umidade relativa com o desumidificador operando a 50% de sua capacidade, nas condições de referência.

Essa escolha proporciona margem para aumentar ou reduzir a atuação do desumidificador diante de perturbações ambientais. A autoridade de controle será verificada nos diferentes pontos de operação.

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