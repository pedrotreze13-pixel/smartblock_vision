# SmartBlock Vision

Real-time color and intensity classification (Red, Green, Blue; Light, Medium, Dark) using HSV segmentation and OpenCV, supporting DVR-IP CCTV cameras, RTSP streams, and generic USB webcams.

## Setup

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

(Optional) To use the direct DVR-IP protocol `(option 1)`, clone python-dvr inside the project root:

```bash
git clone https://github.com/OpenIPC/python-dvr
```

## Usage

```bash
python smartblock.py
```

Press `q` (or `ESC`) on the video window to stop streaming and optionally export the annotated video and final frame.









---

## Integração Industrial — OPC UA

O projeto possui uma extensão voltada à integração industrial,
utilizando o protocolo OPC UA para disponibilizar os resultados
da inspeção visual a aplicações externas.

### Funcionalidades

- Servidor e cliente OPC UA.
- Monitoramento dos resultados da inteligência artificial.
- Sinalização de defeitos e falhas operacionais.
- Modo de operação simulado.
- Modo de inspeção real com imagens do dataset.
- Modo de captura por câmera.
- Arquitetura relacionada aos princípios de interoperabilidade O-PAS.

A extensão preserva os modelos originais de inteligência artificial
e não exige retreinamento.

A comunicação OPC UA e a inferência com imagens do dataset foram
validadas. A captura física ao vivo permanece pendente de validação.

### Documentação

- [Documentação da integração industrial](docs/industrial_integration.md)
- [Dependências da integração](industrial/requirements.txt)
