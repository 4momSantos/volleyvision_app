# VolleyVision GPU API Service

Serviço de API FastAPI para processamento de vídeos de vôlei em GPU Cloud. Este serviço separa o processamento pesado de GPU da aplicação Django principal, permitindo deploy escalável em plataformas de GPU cloud.

## 📋 Funcionalidades

- **Detecção de Bola de Vôlei**: Rastreamento da bola com YOLO/Roboflow
- **Detecção de Jogadores**: Identificação e rastreamento de jogadores
- **Detecção de Ações**: Classificação de ações dos jogadores
- **Detecção de Quadra**: Identificação das linhas da quadra

## 🚀 Opções de Deploy

### 1. RunPod (Recomendado - Melhor custo/benefício)

RunPod oferece GPUs on-demand com preços competitivos.

#### Setup:

```bash
# 1. Criar conta em https://runpod.io
# 2. Fazer build da imagem Docker
docker build -f gpu_api_service/Dockerfile.runpod -t volleyvision-gpu .

# 3. Push para Docker Hub ou Container Registry
docker tag volleyvision-gpu YOUR_DOCKERHUB_USERNAME/volleyvision-gpu:latest
docker push YOUR_DOCKERHUB_USERNAME/volleyvision-gpu:latest

# 4. No RunPod Dashboard:
#    - New Pod > GPU Pod
#    - Select GPU (RTX 3090, A4000, etc)
#    - Container Image: YOUR_DOCKERHUB_USERNAME/volleyvision-gpu:latest
#    - Expose HTTP Ports: 8000
#    - Deploy

# 5. Copiar a URL pública do pod (ex: https://xxxxx-8000.proxy.runpod.net)
```

#### Custos aproximados:
- RTX 3090: ~$0.34/hora
- RTX A4000: ~$0.29/hora
- RTX 4090: ~$0.69/hora

---

### 2. Modal (Serverless - Escala automática)

Modal é ideal para cargas de trabalho intermitentes com escala automática.

#### Setup:

```bash
# 1. Instalar Modal
pip install modal

# 2. Configurar credenciais
modal setup

# 3. Deploy
cd gpu_api_service
modal deploy modal_deploy.py

# 4. Obter URL do endpoint
# Será exibido após o deploy, algo como:
# https://your-workspace--volleyvision-gpu-api-fastapi-app.modal.run
```

#### Vantagens:
- Escala automática (0 quando não está em uso)
- Paga apenas pelo tempo de execução
- GPUs: T4, A10G, A100 disponíveis

---

### 3. Google Cloud Run com GPU

Google Cloud Run suporta GPUs para containers.

#### Setup:

```bash
# 1. Build e push para Google Container Registry
gcloud builds submit --tag gcr.io/YOUR_PROJECT_ID/volleyvision-gpu \
  --project=YOUR_PROJECT_ID \
  -f gpu_api_service/Dockerfile

# 2. Deploy no Cloud Run
gcloud run deploy volleyvision-gpu \
  --image gcr.io/YOUR_PROJECT_ID/volleyvision-gpu \
  --platform managed \
  --gpu 1 \
  --gpu-type nvidia-tesla-t4 \
  --region us-central1 \
  --memory 16Gi \
  --timeout 600s \
  --max-instances 5 \
  --project=YOUR_PROJECT_ID

# 3. Obter URL do serviço
gcloud run services describe volleyvision-gpu --region us-central1
```

---

### 4. AWS SageMaker

Para produção enterprise com alta disponibilidade.

```python
# sagemaker_deploy.py
import sagemaker
from sagemaker.pytorch import PyTorchModel

role = 'YOUR_SAGEMAKER_ROLE_ARN'

model = PyTorchModel(
    model_data='s3://your-bucket/model.tar.gz',
    role=role,
    image_uri='YOUR_ECR_IMAGE_URI',
    framework_version='2.0',
    py_version='py310'
)

predictor = model.deploy(
    instance_type='ml.g4dn.xlarge',
    initial_instance_count=1
)
```

---

### 5. Deploy Local com Docker + NVIDIA Runtime

Para testes locais ou servidor dedicado:

```bash
# 1. Instalar NVIDIA Container Toolkit
# https://docs.nvidia.com/datacenter/cloud-native/container-toolkit/install-guide.html

# 2. Build
docker build -f gpu_api_service/Dockerfile -t volleyvision-gpu .

# 3. Run com GPU
docker run --gpus all -p 8000:8000 volleyvision-gpu

# Ou usar docker-compose:
cd gpu_api_service
docker-compose up -d
```

---

## 🔧 Configuração da Aplicação Django

Após fazer deploy da GPU API, configure a aplicação Django para usá-la:

### 1. Adicionar variável de ambiente

```bash
# .env ou environment variables
GPU_API_URL=https://your-gpu-api-endpoint.com
```

### 2. Atualizar settings.py

```python
# volleyvision/settings.py

import os

# GPU API Configuration
GPU_API_URL = os.getenv('GPU_API_URL', 'http://localhost:8000')
```

### 3. Atualizar urls.py para usar views_gpu

```python
# volleyapp/urls.py

from . import views_gpu as views  # Usar views_gpu ao invés de views

urlpatterns = [
    path('', views.home, name='home'),
    path('upload/', views.upload, name='upload'),
    path('result/', views.result, name='result'),
    path('download/<path:path>/', views.download, name='download'),
    path('clean/', views.clean_cache, name='clean_cache'),
]
```

### 4. Adicionar dependência

```bash
# Adicionar ao requirements.txt da aplicação Django
requests>=2.28.0
```

---

## 📊 Benchmarks e Recomendações

### Recomendações por caso de uso:

| Caso de Uso | Plataforma Recomendada | GPU | Motivo |
|-------------|------------------------|-----|--------|
| Desenvolvimento/Testes | Local Docker | RTX 3060+ | Custo zero, controle total |
| Prototipagem | RunPod | RTX 3090 | Barato, fácil setup |
| Produção baixo volume | Modal | T4 | Serverless, escala automática |
| Produção alto volume | GCP Cloud Run | T4/A10G | Managed, alta disponibilidade |
| Enterprise | AWS SageMaker | A10G/A100 | SLAs, integrações AWS |

### Performance esperada (RTX 3090):

- **Volleyball Detection**: ~30-45 FPS (vídeo 1080p)
- **Player Detection**: ~40-60 FPS
- **Action Classification**: ~50-70 FPS
- **Court Detection**: ~20-30 FPS

---

## 🧪 Testar a API

```bash
# Health check
curl http://your-api-url/

# Testar volleyball detection
curl -X POST http://your-api-url/process/volleyball \
  -F "file=@test_video.mp4" \
  -F "confidence=0.2" \
  -F "marker=circle" \
  -F "color=yellow" \
  --output result.mp4

# Testar player detection
curl -X POST http://your-api-url/process/player \
  -F "file=@test_video.mp4" \
  -F "confidence=0.7" \
  --output result_players.mp4
```

---

## 🔐 Segurança

Para produção, adicione autenticação à API:

```python
# gpu_api_service/app.py

from fastapi import Security, HTTPException
from fastapi.security import APIKeyHeader

API_KEY = os.getenv("API_KEY", "your-secret-key")
api_key_header = APIKeyHeader(name="X-API-Key")

def verify_api_key(api_key: str = Security(api_key_header)):
    if api_key != API_KEY:
        raise HTTPException(status_code=403, detail="Invalid API Key")
    return api_key

# Adicionar dependency nos endpoints:
@app.post("/process/volleyball", dependencies=[Depends(verify_api_key)])
async def process_volleyball(...):
    ...
```

---

## 📝 Logs e Monitoramento

### CloudWatch (AWS):
```python
import watchtower
logging.getLogger().addHandler(watchtower.CloudWatchLogHandler())
```

### Google Cloud Logging:
```python
from google.cloud import logging as gcp_logging
client = gcp_logging.Client()
client.setup_logging()
```

---

## 🆘 Troubleshooting

### GPU não detectada:
```bash
# Verificar NVIDIA drivers
nvidia-smi

# Verificar CUDA no container
docker run --gpus all volleyvision-gpu python -c "import torch; print(torch.cuda.is_available())"
```

### Timeout em vídeos longos:
- Aumentar timeout no uvicorn: `--timeout-keep-alive 600`
- Aumentar timeout no cliente: `timeout=600` no requests

### Memória insuficiente:
- Usar GPU com mais VRAM (A10G, A100)
- Processar vídeos em batches menores
- Reduzir resolução do vídeo antes do processamento

---

## 📚 Documentação da API

Após iniciar o serviço, acesse:
- **Swagger UI**: `http://your-api-url/docs`
- **ReDoc**: `http://your-api-url/redoc`

---

## 💰 Estimativa de Custos

### Exemplo: 100 vídeos/dia, 2min cada (RunPod RTX 3090)

- Tempo processamento por vídeo: ~3 minutos
- Total: 300 minutos = 5 horas/dia
- Custo: 5h × $0.34 = **$1.70/dia** = **$51/mês**

### Mesmo cenário no Modal (T4):

- Serverless, paga apenas execução
- ~$0.60/hora GPU time
- Custo: 5h × $0.60 = **$3/dia** = **$90/mês**
- Mas escala a zero quando não está em uso

---

## 🤝 Contribuindo

Contribuições são bem-vindas! Areas para melhoria:

- [ ] Cache de modelos entre requests
- [ ] Processamento em batch
- [ ] Suporte a WebSocket para progresso em tempo real
- [ ] Otimização com TensorRT
- [ ] Suporte a mais formatos de vídeo

---

## 📄 Licença

MIT License - Veja arquivo LICENSE para detalhes.
