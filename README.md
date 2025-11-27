# VolleyVision App 🏐

Web application for volleyball video analysis using computer vision and deep learning.

## ✨ Features

- **Volleyball Detection**: Track ball movement with trajectory visualization
- **Player Detection**: Identify and track players on the court
- **Action Recognition**: Classify player actions (serve, spike, block, etc.)
- **Court Detection**: Detect and overlay court lines

## 🚀 NEW: GPU Cloud API Support

The app now supports processing videos on GPU cloud platforms, solving the deployment size issue!

### Quick Start

**Option 1: Use GPU Cloud API (Recommended)**

Process videos on cloud GPUs (RunPod, Modal, Google Cloud, AWS) instead of local processing.

👉 **[See Quick Start Guide](QUICKSTART_GPU_API.md)** for 5-minute setup

**Option 2: Local Processing**

Run everything locally (requires NVIDIA GPU).

```bash
pip install -r requirements.txt
python manage.py runserver
```

## 📁 Project Structure

```
volleyvision_app/
├── gpu_api_service/          # NEW: GPU Cloud API service
│   ├── app.py                # FastAPI application
│   ├── Dockerfile            # Docker image for GPU cloud
│   ├── README.md             # Full API documentation
│   └── test_api.py           # API testing script
├── Stage I - Volleyball/     # Ball detection models
├── Stage II - Players & Actions/  # Player/action detection
├── Stage III - Court Detection/   # Court line detection
├── volleyapp/                # Django application
│   ├── views.py              # Original local processing views
│   ├── views_gpu.py          # NEW: GPU cloud API views
│   └── gpu_client.py         # NEW: API client
└── volleyvision/             # Django settings

```

## 🎯 Deployment Options

| Option | Best For | Cost | Setup Time |
|--------|----------|------|------------|
| **RunPod** | Development/Production | ~$0.34/hr | 10 min |
| **Modal** | Production (auto-scale) | ~$0.60/hr | 5 min |
| **Google Cloud Run** | Enterprise | Pay-per-use | 15 min |
| **AWS SageMaker** | Enterprise | Variable | 20 min |
| **Local** | Testing | $0 (your GPU) | 5 min |

See [gpu_api_service/README.md](gpu_api_service/README.md) for detailed deployment guides.

## 📊 Performance

Processing speed (RTX 3090):
- Volleyball Detection: 30-45 FPS (1080p video)
- Player Detection: 40-60 FPS
- Action Recognition: 50-70 FPS
- Court Detection: 20-30 FPS

## 🛠️ Technologies

- **Backend**: Django, FastAPI
- **Computer Vision**: YOLOv7, YOLOv8, OpenCV
- **Deep Learning**: PyTorch, Ultralytics
- **Deployment**: Docker, RunPod, Modal
- **Cloud**: AWS, GCP, Modal

## 📚 Documentation

- [Quick Start Guide](QUICKSTART_GPU_API.md) - Get started in 5 minutes
- [GPU API Documentation](gpu_api_service/README.md) - Complete API reference
- [Environment Configuration](.env.example) - Configuration options

## 🔧 Development

```bash
# Clone repository
git clone https://github.com/shukkkur/volleyvision_app.git
cd volleyvision_app

# Install dependencies
pip install -r requirements.txt

# Run local development server
python manage.py runserver

# Or deploy GPU API service
cd gpu_api_service
docker-compose up
```

## 📝 License

MIT License - See LICENSE file for details

## 🤝 Contributing

Contributions welcome! Please feel free to submit a Pull Request.

## 📧 Contact

For questions or issues, please open a GitHub issue.

---

![image](https://github.com/shukkkur/volleyvision_app/assets/78250180/4a5906e7-f2f6-47a0-a485-3c29cca28c01)
