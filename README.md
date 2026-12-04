# DryHome

**Varal Inteligente Adaptativo com Controle Fuzzy de Desumidificação e Gerenciamento da Umidade Residencial**

Projeto desenvolvido para as disciplinas C115 (IoT) e C213 (Controle Fuzzy) do Inatel.

## Sobre o projeto

O DryHome propõe uma solução automatizada para a secagem de roupas em residências com espaço limitado, especialmente apartamentos sem varanda, ou em situações climáticas adversas.

O sistema utiliza um varal sanfonado integrado à janela, priorizando a secagem natural quando as condições meteorológicas são favoráveis e recorrendo à secagem assistida quando necessário. A solução integra automação, controle Fuzzy da umidade residencial e monitoramento e controle remoto via IoT.

![Arquitetura geral do DryHome](firmware/images/Arquitetura.drawio.png)

## Principais funcionalidades

- Movimentação automática do varal e da janela;
- Proteção contra chuva;
- Modos de operação automático e manual;
- Ventilação adaptativa;
- Controle Fuzzy incremental da umidade interna;
- Ajuste local e remoto do setpoint;
- Gerenciamento do ciclo de secagem;
- Monitoramento e controle remoto por interfaces web e mobile.

## Tecnologias utilizadas

| Tecnologia | Aplicação |
| --- | --- |
| Python | Modelagem, calibração e validação do controlador |
| NumPy e Matplotlib | Experimentos numéricos e visualização dos resultados |
| C/C++ | Desenvolvimento do firmware |
| ESP32 | Processamento, automação e comunicação |
| Wokwi | Simulação do sistema embarcado |
| MQTT e TLS | Comunicação IoT criptografada |
| Blynk | Monitoramento e controle remoto |

## Organização do repositório

| Diretório | Descrição |
| --- | --- |
| [docs/](docs/) | Documentação geral do projeto |
| [experiments/calibration/](experiments/calibration/) | Modelagem e calibração da planta matemática |
| [experiments/fuzzy/](experiments/fuzzy/) | Desenvolvimento, sintonia e validação do controlador Fuzzy |
| [firmware/](firmware/) | Código embarcado, circuito virtual e integração IoT |
| [firmware/images/blynk](firmware/images/blynk/) | Prints dos dashboards Blynk (mobile e web) |

## Documentação técnica

- [Requisitos do sistema](docs/REQUIREMENTS.md)
- [Modelagem e calibração da planta](experiments/calibration/README.md)
- [Desenvolvimento e validação do controlador Fuzzy](experiments/fuzzy/README.md)
- [Firmware, circuito virtual e integração IoT](firmware/README.md)

## Simulação

O sistema foi desenvolvido e validado em ambiente simulado, utilizando um ESP32 na plataforma Wokwi.

![Circuito virtual do DryHome](firmware/images/circuito.png)

**[Acessar a simulação do DryHome no Wokwi](https://wokwi.com/projects/482240498310890497)**

As instruções de execução, configuração e integração com o Blynk estão disponíveis na [documentação do firmware](firmware/README.md).

## Materiais acadêmicos

- [Relatório técnico](docs/DryHome.pdf)
- [Slides da apresentação — C115 (IoT)](docs/DryHome_C115_Apresentacao.pptx)
- [Slides da apresentação — C213 (Controle Fuzzy)](docs/DryHome_C213_Apresentacao.pptx)
- [Vídeo de apresentação — C115 (IoT)](https://youtu.be/Y_xUBzwFbtg)
- [Vídeo de apresentação — C213 (Controle Fuzzy)](https://youtu.be/9Oc1MPGFqpI)

## Considerações

O DryHome constitui um protótipo simulado destinado à avaliação da integração entre automação, controle Fuzzy e IoT. Os resultados obtidos não representam uma validação física do processo de secagem.
