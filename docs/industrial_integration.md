
# SmartBlock Vision — Integração Industrial OPC UA

## 1. Introdução

Este trabalho apresenta uma extensão do projeto SmartBlock Vision
voltada à integração de sistemas de inspeção visual com ambientes
de automação industrial.

A contribuição consiste na implementação de uma interface de
comunicação baseada no protocolo OPC UA, permitindo disponibilizar
os resultados da inspeção visual para aplicações externas de
monitoramento e supervisão.

Os modelos de inteligência artificial existentes foram preservados,
sem necessidade de retreinamento ou alteração dos pesos.

## 2. Objetivos

- Integrar o sistema de inspeção visual ao protocolo OPC UA.
- Disponibilizar os resultados da inteligência artificial.
- Permitir o monitoramento contínuo das inspeções.
- Implementar sinalização de defeitos e falhas operacionais.
- Permitir testes independentes de uma linha de produção física.
- Demonstrar uma abordagem de interoperabilidade relacionada
  aos princípios do padrão O-PAS.

## 3. Arquitetura

A integração foi organizada em módulos independentes, preservando
a estrutura principal do projeto original.

```mermaid
flowchart TD
    A[Camera] --> D[SmartBlock Inspector]
    B[Dataset de imagens] --> D
    D --> E[Resultados da inspecao]
    C[Simulacao] --> E
    E --> F[Servidor OPC UA]
    F --> G[Cliente OPC UA]
    F -.-> H[SCADA / CLP / Supervisao]
```

A conexão com SCADA e CLPs representa uma possibilidade de
integração futura, não validada nesta implementação.

O processamento original utiliza YOLO, ResNet18 e Autoencoder
para identificação das peças e detecção de anomalias.

A nova camada industrial disponibiliza os resultados desse
processamento por meio de um servidor OPC UA.

## 4. Estrutura dos arquivos

```text
smartblock_vision/
├── industrial/
│   ├── __init__.py
│   ├── opcua_server.py
│   ├── opcua_client.py
│   ├── inspect_image.py
│   ├── camera_input.py
│   └── requirements.txt
├── docs/
│   └── industrial_integration.md
└── smartblockAE.py
```

| Arquivo | Funcionalidade |
|---|---|
| opcua_server.py | Servidor e publicação de resultados OPC UA |
| opcua_client.py | Monitoramento das variáveis industriais |
| inspect_image.py | Inspeção de imagens utilizando os modelos originais |
| camera_input.py | Interface de aquisição de imagens da câmera |
| requirements.txt | Dependências da integração industrial |
| smartblockAE.py | Disponibilização dos resultados da inspeção |

As alterações em smartblockAE.py foram limitadas à exposição dos
resultados necessários para a comunicação industrial, preservando
a lógica original de detecção e classificação.

## 5. Comunicação OPC UA

### Endpoint

```text
opc.tcp://127.0.0.1:4840/smartblock/
```

### Namespace

```text
urn:smartblock:vision
```

### Objeto principal

```text
SmartBlockVision
```

### Variáveis disponibilizadas

| Variável | Tipo | Descrição |
|---|---|---|
| PartDetected | Boolean | Indica a detecção de uma peça |
| InspectionValid | Boolean | Indica a validade da inspeção |
| AnomalyScore | Double | Índice de anomalia calculado |
| Threshold | Double | Limite utilizado na classificação |
| InspectionResult | String | Resultado da inspeção |
| DefectAlarm | Boolean | Sinalização de defeito |
| SystemStatus | String | Estado operacional do sistema |
| SimulationMode | Boolean | Identificação do modo simulado |

As variáveis são disponibilizadas para leitura pelo cliente.
O monitor realiza consultas periódicas a cada 500 ms, além
do tempo necessário para realizar as leituras.

O campo InspectionValid deve ser considerado na interpretação
dos resultados. Um AnomalyScore igual a zero durante uma
inspeção inválida não representa uma peça aprovada.

## 6. Estados operacionais

| Estado | Significado |
|---|---|
| WAITING | Nenhuma inspeção válida disponível |
| APPROVED | Peça classificada como aprovada |
| REJECTED | Peça classificada como reprovada |
| ERROR | Falha de captura ou processamento |

O estado operacional do sistema é disponibilizado separadamente:

- READY: sistema aguardando uma inspeção válida.
- RUNNING: resultado de inspeção disponível.
- ERROR: falha operacional identificada.

O campo DefectAlarm é ativado quando existe uma inspeção
válida com resultado de reprovação.

## 7. Ambiente de desenvolvimento

Os testes foram realizados em um ambiente Ubuntu WSL2,
executado sobre Windows, utilizando processamento por CPU.

| Dependência | Versão testada |
|---|---|
| Python | 3.14.4 |
| AsyncUA | 2.1.0 |
| NumPy | 2.5.4 |
| OpenCV Headless | 5.1.0.95 |
| PyTorch CPU | 2.15.0 |
| Torchvision CPU | 0.29.2 |
| Ultralytics Headless | 8.4.225 |

### Instalação

A partir da raiz do repositório:

```bash
python -m venv ~/.venvs/smartblock
source ~/.venvs/smartblock/bin/activate

python -m pip install --upgrade pip
python -m pip install -r industrial/requirements.txt
```

A instalação completa em um ambiente novo não foi validada.
Os testes utilizaram um ambiente previamente configurado.

Os modos de inferência também dependem dos pesos e arquivos
de configuração dos modelos originais.

## 8. Modos de operação

### 8.1. Modo simulado

Permite verificar a comunicação industrial sem necessidade
de câmera ou execução dos modelos de inteligência artificial.

Terminal 1:

```bash
python -m industrial.opcua_server
```

Terminal 2:

```bash
python -m industrial.opcua_client
```

Neste modo, os índices de anomalia são predefinidos e a
variável SimulationMode permanece verdadeira.

### 8.2. Modo real com dataset

Executa a inspeção utilizando os modelos originais e as
imagens de validação existentes no repositório.

Terminal 1:

```bash
python -m industrial.opcua_server --real
```

Terminal 2:

```bash
python -m industrial.opcua_client
```

As imagens são obtidas do diretório:

```text
dataset/yolo_seg/images/val/
```

O servidor utiliza cinco imagens de validação em ciclos
contínuos, publicando os resultados calculados pelos modelos.

Neste modo, SimulationMode permanece falsa.

### 8.3. Modo câmera

Permite solicitar a captura contínua de imagens de uma
câmera conectada ao sistema.

Terminal 1:

```bash
python -m industrial.opcua_server --camera
```

Terminal 2:

```bash
python -m industrial.opcua_client
```

Para selecionar outro dispositivo:

```bash
python -m industrial.opcua_server --camera --camera-index 1
```

Na ausência de uma câmera acessível, o servidor publica
o estado ERROR e mantém a comunicação disponível para
diagnóstico.

Após uma falha, é necessário reiniciar o servidor para
tentar estabelecer uma nova conexão com a câmera.

A captura física não foi validada devido à indisponibilidade
do dispositivo de vídeo no ambiente WSL2 utilizado.

## 9. Resultados experimentais

### 9.1. Validação do modo simulado

O limite utilizado durante os testes foi 0.181844.

| AnomalyScore | Resultado | DefectAlarm |
|---:|---|---|
| 0.085 | APPROVED | False |
| 0.120 | APPROVED | False |
| 0.295 | REJECTED | True |
| 0.075 | APPROVED | False |
| 0.340 | REJECTED | True |

Os testes confirmaram o funcionamento da comunicação,
da classificação simulada e da sinalização de defeitos.

### 9.2. Validação da inferência real

Foram utilizadas cinco imagens do dataset original.

| Imagem | AnomalyScore | Resultado |
|---|---:|---|
| 0002 | 0.085554 | APPROVED |
| 0010 | 0.091109 | APPROVED |
| 0016 | 0.168437 | APPROVED |
| 0027 | 0.172193 | APPROVED |
| 0031 | 0.094769 | APPROVED |

Todos os índices apresentados foram calculados pelos
modelos de inteligência artificial existentes.

A comunicação OPC UA dos resultados reais foi validada.

Esses resultados demonstram o funcionamento da integração,
mas não constituem uma avaliação estatística da precisão
do modelo de detecção de defeitos.

### 9.3. Validação do tratamento de falhas

Durante o teste do modo câmera, o ambiente não apresentou
um dispositivo de captura disponível.

O servidor identificou a falha e disponibilizou ao cliente
os seguintes valores:

```text
PartDetected     : False
InspectionValid  : False
AnomalyScore     : 0.0
Threshold        : 0.181844
InspectionResult : ERROR
DefectAlarm      : False
SystemStatus     : ERROR
SimulationMode   : False
```

O teste confirmou a transmissão do estado de falha,
impedindo que a ausência de uma inspeção válida fosse
interpretada como aprovação de uma peça.

### 9.4. Testes de regressão

Após a implementação do modo câmera, foram repetidos os
testes dos modos simulado e real.

Ambos permaneceram operacionais, confirmando que a nova
funcionalidade não comprometeu os cenários testados.

## 10. Relação com o padrão O-PAS

O Open Process Automation Standard (O-PAS) é uma iniciativa
do Open Process Automation Forum, vinculada ao The Open Group,
voltada ao desenvolvimento de arquiteturas abertas e
interoperáveis para automação de processos.

A Parte 4 do padrão apresenta o O-PAS Connectivity Framework
(OCF), que utiliza OPC UA como base para comunicação
padronizada entre componentes.

A contribuição desenvolvida está relacionada aos seguintes
princípios:

- Interoperabilidade entre aplicações.
- Comunicação baseada em padrões abertos.
- Modularidade dos componentes.
- Separação entre processamento e comunicação.
- Disponibilização estruturada de informações industriais.

A implementação demonstra uma aplicação experimental de
conectividade OPC UA em um sistema de inspeção visual.

Entretanto, não representa uma implementação completa,
certificada ou formalmente conforme ao padrão O-PAS.

## 11. Aplicações industriais

A interface desenvolvida pode servir como base para futuras
integrações com:

- Sistemas supervisórios SCADA.
- Controladores lógicos programáveis.
- Sistemas de controle distribuído.
- Plataformas de monitoramento industrial.
- Sistemas de controle de qualidade.
- Aplicações de armazenamento e rastreabilidade.
- Sistemas de manufatura e produção automatizada.

Essas integrações são possibilidades de aplicação e não
foram testadas durante o desenvolvimento desta prova
de conceito.

## 12. Limitações

- A captura física da câmera ainda não foi validada.
- A comunicação utiliza NoSecurity em ambiente local.
- Não foram implementados certificados ou criptografia.
- Não foram realizados testes com CLPs ou sistemas SCADA.
- Não há certificação formal de conformidade com O-PAS.
- Não há contagem individual de peças físicas.
- Não há armazenamento persistente das inspeções.
- A reprovação foi validada apenas no modo simulado.
- Não foram avaliados requisitos de tempo real determinístico.
- O OpenCV Headless não disponibiliza uma janela gráfica.
- As variáveis são atualizadas e lidas sequencialmente,
  sem garantia de leitura atômica dos resultados.
- A precisão do modelo de inteligência artificial não foi
  reavaliada nesta contribuição.

O sistema deve ser considerado uma prova de conceito para
integração industrial, não uma solução pronta para utilização
em processos industriais críticos.

## 13. Trabalhos futuros

- Validar a aquisição de imagens com uma câmera física.
- Implementar mecanismos de segurança OPC UA.
- Realizar testes com clientes OPC UA independentes.
- Integrar a interface com sistemas supervisórios.
- Implementar armazenamento histórico das inspeções.
- Desenvolver mecanismos de rastreabilidade das peças.
- Avaliar desempenho, latência e disponibilidade.
- Avaliar os requisitos específicos de conformidade O-PAS.

## 14. Conclusão

A contribuição desenvolvida permite disponibilizar os
resultados do SmartBlock Vision por meio do protocolo OPC UA,
ampliando as possibilidades de integração do sistema com
aplicações de automação industrial.

Os testes demonstraram o funcionamento da comunicação
cliente-servidor, da transmissão dos resultados reais de
inferência, da sinalização simulada de defeitos e do
tratamento de falhas da câmera.

A arquitetura preserva os modelos originais e introduz
uma camada de comunicação independente, permitindo futuras
extensões voltadas à interoperabilidade industrial.

## 15. Referências

- Repositório original SmartBlock Vision:
  https://github.com/Caduardoo/smartblock_vision

- OPC Foundation — OPC Unified Architecture:
  https://opcfoundation.org/about/opc-technologies/opc-ua/

- OPC Foundation — O-PAS Verification:
  https://profiles.opcfoundation.org/workinggroup/93

- The Open Group — Open Process Automation Forum:
  https://www.opengroup.org/forum/open-process-automation-forum

- AsyncUA:
  https://github.com/FreeOpcUa/opcua-asyncio
