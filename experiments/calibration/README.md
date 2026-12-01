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