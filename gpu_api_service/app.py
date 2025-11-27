"""
VolleyVision GPU API Service
FastAPI service for video processing with GPU acceleration
"""
import os
import sys
import cv2
import torch
import shutil
import tempfile
from fastapi import FastAPI, File, UploadFile, Form, HTTPException
from fastapi.responses import FileResponse
from typing import Optional
import uvicorn
from pathlib import Path
import logging

# Add parent directory to path to import volleyball detection modules
sys.path.append(os.path.join(os.path.dirname(__file__), '..', 'Stage I - Volleyball'))

app = FastAPI(title="VolleyVision GPU API", version="1.0.0")
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Global variables for models (loaded once at startup)
volleyball_model = None
action_model = None
player_model = None

@app.on_event("startup")
async def load_models():
    """Load all models at startup to avoid reloading on each request"""
    global volleyball_model, action_model, player_model

    logger.info("Loading models...")

    # Check GPU availability
    if torch.cuda.is_available():
        logger.info(f"GPU detected: {torch.cuda.get_device_name(0)}")
        logger.info(f"CUDA version: {torch.version.cuda}")
    else:
        logger.warning("No GPU detected - will use CPU (slower)")

    try:
        # Load Volleyball Detection Model (Roboflow)
        from roboflow import Roboflow
        rf = Roboflow(api_key="WQp0964J9jw76po6tElU")
        project = rf.workspace().project("volleyball-tracking")
        volleyball_model = project.version(18).model
        logger.info("Volleyball detection model loaded")

    except Exception as e:
        logger.error(f"Error loading volleyball model: {e}")

    try:
        # Load YOLO models for action and player detection
        from ultralytics import YOLO

        # Check if model files exist
        action_model_path = "Stage II - Players & Actions/actions/yV8_medium/weights/best.pt"
        player_model_path = "Stage II - Players & Actions/players/yV8_medium/weights/best.pt"

        if os.path.exists(action_model_path):
            action_model = YOLO(action_model_path)
            logger.info("Action detection model loaded")
        else:
            logger.warning(f"Action model not found at {action_model_path}")

        if os.path.exists(player_model_path):
            player_model = YOLO(player_model_path)
            logger.info("Player detection model loaded")
        else:
            logger.warning(f"Player model not found at {player_model_path}")

    except Exception as e:
        logger.error(f"Error loading YOLO models: {e}")

@app.get("/")
async def root():
    """Health check endpoint"""
    gpu_info = {
        "gpu_available": torch.cuda.is_available(),
        "gpu_count": torch.cuda.device_count() if torch.cuda.is_available() else 0,
        "gpu_name": torch.cuda.get_device_name(0) if torch.cuda.is_available() else None
    }
    return {
        "status": "online",
        "service": "VolleyVision GPU API",
        "version": "1.0.0",
        **gpu_info
    }

@app.post("/process/volleyball")
async def process_volleyball(
    file: UploadFile = File(...),
    confidence: float = Form(0.2),
    marker: str = Form('circle'),
    color: str = Form('yellow'),
    no_trace: bool = Form(False)
):
    """
    Process video for volleyball detection
    """
    if volleyball_model is None:
        raise HTTPException(status_code=503, detail="Volleyball model not loaded")

    # Create temporary directory for processing
    with tempfile.TemporaryDirectory() as temp_dir:
        # Save uploaded file
        input_path = os.path.join(temp_dir, file.filename)
        with open(input_path, "wb") as f:
            content = await file.read()
            f.write(content)

        # Process video
        output_path = os.path.join(temp_dir, f"output_{file.filename}")

        try:
            # Import and run volleyball detection
            from volley_detect_api import process_volleyball_video

            process_volleyball_video(
                input_path=input_path,
                output_path=output_path,
                model=volleyball_model,
                confidence=confidence,
                marker=marker,
                color=color,
                no_trace=no_trace
            )

            # Return processed video
            return FileResponse(
                output_path,
                media_type="video/mp4",
                filename=f"volleyball_{file.filename}"
            )

        except Exception as e:
            logger.error(f"Error processing volleyball video: {e}")
            raise HTTPException(status_code=500, detail=str(e))

@app.post("/process/action")
async def process_action(
    file: UploadFile = File(...),
    confidence: float = Form(0.5)
):
    """
    Process video/image for action detection
    """
    if action_model is None:
        raise HTTPException(status_code=503, detail="Action model not loaded")

    with tempfile.TemporaryDirectory() as temp_dir:
        # Save uploaded file
        input_path = os.path.join(temp_dir, file.filename)
        with open(input_path, "wb") as f:
            content = await file.read()
            f.write(content)

        output_path = os.path.join(temp_dir, f"output_{file.filename}")

        try:
            # Run YOLO prediction
            results = action_model.predict(
                source=input_path,
                conf=confidence,
                save=True,
                project=temp_dir,
                name='action_output',
                show_conf=False,
                show_labels=True
            )

            # Find output file
            output_dir = os.path.join(temp_dir, 'action_output')
            processed_file = os.path.join(output_dir, file.filename)

            if os.path.exists(processed_file):
                shutil.copy(processed_file, output_path)

                # Determine media type
                ext = Path(file.filename).suffix.lower()
                media_type = "video/mp4" if ext in ['.mp4', '.avi', '.mov'] else "image/jpeg"

                return FileResponse(
                    output_path,
                    media_type=media_type,
                    filename=f"action_{file.filename}"
                )
            else:
                raise HTTPException(status_code=500, detail="Output file not generated")

        except Exception as e:
            logger.error(f"Error processing action: {e}")
            raise HTTPException(status_code=500, detail=str(e))

@app.post("/process/player")
async def process_player(
    file: UploadFile = File(...),
    confidence: float = Form(0.7),
    max_det: int = Form(12)
):
    """
    Process video/image for player detection
    """
    if player_model is None:
        raise HTTPException(status_code=503, detail="Player model not loaded")

    with tempfile.TemporaryDirectory() as temp_dir:
        # Save uploaded file
        input_path = os.path.join(temp_dir, file.filename)
        with open(input_path, "wb") as f:
            content = await file.read()
            f.write(content)

        output_path = os.path.join(temp_dir, f"output_{file.filename}")

        try:
            # Run YOLO prediction
            results = player_model.predict(
                source=input_path,
                conf=confidence,
                save=True,
                project=temp_dir,
                name='player_output',
                show_conf=False,
                show_labels=False,
                max_det=max_det
            )

            # Find output file
            output_dir = os.path.join(temp_dir, 'player_output')
            processed_file = os.path.join(output_dir, file.filename)

            if os.path.exists(processed_file):
                shutil.copy(processed_file, output_path)

                # Determine media type
                ext = Path(file.filename).suffix.lower()
                media_type = "video/mp4" if ext in ['.mp4', '.avi', '.mov'] else "image/jpeg"

                return FileResponse(
                    output_path,
                    media_type=media_type,
                    filename=f"player_{file.filename}"
                )
            else:
                raise HTTPException(status_code=500, detail="Output file not generated")

        except Exception as e:
            logger.error(f"Error processing player: {e}")
            raise HTTPException(status_code=500, detail=str(e))

@app.post("/process/court")
async def process_court(
    file: UploadFile = File(...)
):
    """
    Process video/image for court detection
    """
    with tempfile.TemporaryDirectory() as temp_dir:
        # Save uploaded file
        input_path = os.path.join(temp_dir, file.filename)
        with open(input_path, "wb") as f:
            content = await file.read()
            f.write(content)

        output_path = os.path.join(temp_dir, f"output_{file.filename}")

        try:
            # Import and run court detection
            sys.path.append(os.path.join(os.path.dirname(__file__), '..', 'Stage III - Court Detection'))
            from court_detect_api import process_court

            process_court(input_path, output_path)

            # Determine media type
            ext = Path(file.filename).suffix.lower()
            media_type = "video/mp4" if ext in ['.mp4', '.avi', '.mov'] else "image/jpeg"

            return FileResponse(
                output_path,
                media_type=media_type,
                filename=f"court_{file.filename}"
            )

        except Exception as e:
            logger.error(f"Error processing court: {e}")
            raise HTTPException(status_code=500, detail=str(e))

if __name__ == "__main__":
    # Run with: uvicorn app:app --host 0.0.0.0 --port 8000
    uvicorn.run(app, host="0.0.0.0", port=8000)
