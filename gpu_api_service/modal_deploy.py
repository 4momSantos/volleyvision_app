"""
Modal deployment configuration for VolleyVision GPU API
Modal provides serverless GPU infrastructure

Usage:
    1. Install Modal: pip install modal
    2. Setup Modal: modal setup
    3. Deploy: modal deploy modal_deploy.py
    4. Get endpoint URL from Modal dashboard
"""
import modal
import os

# Create Modal stub
stub = modal.Stub("volleyvision-gpu-api")

# Define GPU image with all dependencies
image = (
    modal.Image.from_registry("nvidia/cuda:11.8.0-cudnn8-runtime-ubuntu22.04")
    .apt_install(
        "python3.10",
        "python3-pip",
        "libgl1-mesa-glx",
        "libglib2.0-0",
        "libsm6",
        "libxext6",
        "libxrender-dev",
        "libgomp1",
        "git",
        "wget"
    )
    .pip_install(
        "fastapi==0.104.1",
        "uvicorn[standard]==0.24.0",
        "python-multipart==0.0.6",
        "albumentations==1.3.0",
        "matplotlib==3.6.2",
        "numpy==1.23.5",
        "opencv-python-headless==4.7.0.72",
        "pandas==1.5.2",
        "Pillow==9.5.0",
        "PyYAML==6.0",
        "requests==2.28.2",
        "roboflow==0.2.22",
        "scipy==1.10.1",
        "seaborn==0.12.2",
        "torch",
        "torchvision",
        "tqdm==4.64.1",
        "ultralytics"
    )
)

# Mount code volumes
code_mount = modal.Mount.from_local_dir(
    "../",
    remote_path="/app",
    condition=lambda pth: not pth.startswith(".git")
)

@stub.function(
    image=image,
    gpu="T4",  # Can change to "A10G", "A100" for more powerful GPUs
    mounts=[code_mount],
    timeout=600,
    allow_concurrent_inputs=10
)
@modal.asgi_app()
def fastapi_app():
    """
    Modal ASGI app wrapper for FastAPI
    """
    import sys
    sys.path.insert(0, "/app")
    sys.path.insert(0, "/app/gpu_api_service")

    from gpu_api_service.app import app
    return app

@stub.local_entrypoint()
def main():
    """
    Local entrypoint for testing
    """
    print("VolleyVision GPU API deployed to Modal")
    print("Access your endpoint at: https://{your-workspace}--volleyvision-gpu-api-fastapi-app.modal.run")
