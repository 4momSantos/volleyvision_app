# 🚀 Guia Rápido - GPU Cloud API

Este guia mostra como configurar rapidamente o VolleyVision para processar vídeos em GPU cloud.

## ⚡ Início Rápido (5 minutos)

### Opção 1: RunPod (Mais Simples)

#### 1. Criar conta no RunPod
- Acesse: https://runpod.io
- Crie uma conta e adicione créditos ($10 é suficiente para começar)

#### 2. Deploy do Container

```bash
# No RunPod Dashboard:
1. Clique em "Deploy" > "GPU Pod"
2. Selecione uma GPU (recomendo RTX 3090 ou A4000)
3. Em "Container Image" use uma das opções:

   Opção A - Usar imagem pré-construída (quando disponível):
   dockerhub-user/volleyvision-gpu:latest

   Opção B - Construir sua própria imagem:
   # No seu computador local:
   docker build -f gpu_api_service/Dockerfile.runpod -t SEU_USUARIO/volleyvision-gpu .
   docker push SEU_USUARIO/volleyvision-gpu:latest
   # Depois use: SEU_USUARIO/volleyvision-gpu:latest

4. Configure:
   - Container Disk: 20 GB
   - Expose HTTP Ports: 8000
   - Deploy

5. Aguarde o pod iniciar (~2-3 minutos)

6. Copie a URL pública (algo como: https://xxxxx-8000.proxy.runpod.net)
```

#### 3. Configurar Django App

```bash
# Na raiz do projeto
cp .env.example .env

# Edite .env e adicione a URL do RunPod:
GPU_API_URL=https://xxxxx-8000.proxy.runpod.net
```

#### 4. Atualizar código Django

```python
# volleyapp/urls.py
# Altere a importação de views:
from . import views_gpu as views  # Mudar de views para views_gpu
```

#### 5. Instalar dependências adicionais

```bash
pip install python-dotenv requests
```

#### 6. Carregar variáveis de ambiente

```python
# volleyvision/settings.py
# Adicione no topo do arquivo:
import os
from dotenv import load_dotenv

load_dotenv()  # Carrega .env

# Adicione no final do arquivo:
GPU_API_URL = os.getenv('GPU_API_URL', 'http://localhost:8000')
```

#### 7. Testar

```bash
# Testar a API
python gpu_api_service/test_api.py https://sua-url-runpod.proxy.runpod.net

# Iniciar Django
python manage.py runserver

# Acesse: http://localhost:8000/upload
```

---

### Opção 2: Modal (Serverless - Escala Automática)

#### 1. Instalar e configurar Modal

```bash
pip install modal
modal setup  # Seguir instruções para autenticar
```

#### 2. Deploy

```bash
cd gpu_api_service
modal deploy modal_deploy.py

# Copie a URL retornada (ex: https://xxx--volleyvision-gpu-api-fastapi-app.modal.run)
```

#### 3. Configurar Django App

```bash
# .env
GPU_API_URL=https://xxx--volleyvision-gpu-api-fastapi-app.modal.run
```

#### 4. Atualizar código (mesmos passos 4-7 da Opção 1)

---

### Opção 3: Local (Para Testes - Requer GPU NVIDIA)

```bash
# 1. Instalar NVIDIA Container Toolkit
# https://docs.nvidia.com/datacenter/cloud-native/container-toolkit/install-guide.html

# 2. Build e Run
cd gpu_api_service
docker build -f Dockerfile -t volleyvision-gpu ..
docker run --gpus all -p 8000:8000 volleyvision-gpu

# 3. Configurar .env
GPU_API_URL=http://localhost:8000

# 4. Testar
python test_api.py
```

---

## 📋 Checklist de Configuração

- [ ] GPU API deployada e rodando
- [ ] URL da API obtida
- [ ] Arquivo `.env` criado com `GPU_API_URL`
- [ ] `volleyapp/urls.py` usando `views_gpu`
- [ ] `settings.py` carregando variáveis de ambiente
- [ ] Dependências instaladas (`python-dotenv`, `requests`)
- [ ] Teste da API executado com sucesso

---

## 🧪 Testar se está funcionando

```bash
# 1. Testar health da API
curl https://sua-api-url/

# Deve retornar algo como:
# {
#   "status": "online",
#   "service": "VolleyVision GPU API",
#   "gpu_available": true,
#   "gpu_count": 1,
#   "gpu_name": "NVIDIA RTX 3090"
# }

# 2. Testar upload via Django
# Acesse: http://localhost:8000/upload
# Faça upload de um vídeo curto (~10 segundos) para testar
```

---

## 🎯 Próximos Passos

1. **Performance**: Monitore o tempo de processamento
2. **Custos**: Acompanhe o uso de GPU no dashboard do provedor
3. **Escala**: Configure auto-scaling se necessário
4. **Segurança**: Adicione autenticação à API (veja README.md)
5. **Monitoramento**: Configure logs e alertas

---

## 💡 Dicas

- **RunPod**: Pause o pod quando não estiver usando para economizar
- **Modal**: Escala automaticamente para zero quando não está em uso
- **Custos**: Comece com GPU mais barata (RTX 3090) e escale se necessário
- **Timeout**: Para vídeos longos (>5min), aumente o timeout no `gpu_client.py`

---

## 🆘 Problemas Comuns

### "GPU_API_URL not configured"
```bash
# Verifique se o .env existe e tem a variável correta
cat .env | grep GPU_API_URL

# Certifique-se que settings.py está carregando o .env
```

### "Failed to connect to GPU API"
```bash
# Teste a URL diretamente
curl https://sua-api-url/

# Verifique se o pod/serviço está rodando no dashboard
# Verifique se a porta 8000 está exposta
```

### "GPU not detected"
```bash
# No container, execute:
nvidia-smi

# Se não funcionar, verifique:
# 1. GPU está selecionada no RunPod/Modal
# 2. --gpus all está no docker run (local)
# 3. NVIDIA drivers instalados (local)
```

### "Processing too slow"
```bash
# Considere:
# 1. Usar GPU mais potente (A4000, A100)
# 2. Reduzir resolução do vídeo antes de processar
# 3. Processar em batches menores
```

---

## 📊 Comparação Rápida

| Aspecto | RunPod | Modal | Local |
|---------|--------|-------|-------|
| Setup | 10 min | 5 min | 30 min |
| Custo/hora | $0.34+ | $0.60+ | $0 (sua GPU) |
| Escala | Manual | Auto | N/A |
| Melhor para | Desenvolvimento | Produção | Testes |

---

## 📚 Documentação Completa

Para configurações avançadas, veja:
- `gpu_api_service/README.md` - Documentação completa da API
- `gpu_api_service/test_api.py` - Script de testes
- `.env.example` - Todas as variáveis de configuração

---

**Pronto! Agora você pode processar vídeos de vôlei em GPU cloud! 🏐⚡**
