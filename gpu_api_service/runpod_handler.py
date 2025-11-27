"""
RunPod Serverless Handler for VolleyVision
RunPod provides on-demand GPU instances

This handler wraps the FastAPI app for RunPod serverless deployment
"""
import runpod
import base64
import tempfile
import os
import sys
from pathlib import Path

# Add paths
sys.path.insert(0, '/app')
sys.path.insert(0, '/app/gpu_api_service')

def handler(event):
    """
    RunPod handler function

    Expected input format:
    {
        "input": {
            "task": "volleyball|action|player|court",
            "video_base64": "base64_encoded_video",
            "filename": "video.mp4",
            "confidence": 0.5,  # optional
            "marker": "circle",  # optional (for volleyball)
            "color": "yellow"  # optional (for volleyball)
        }
    }

    Returns:
    {
        "output": "base64_encoded_processed_video"
    }
    """
    try:
        job_input = event.get('input', {})

        task = job_input.get('task')
        video_base64 = job_input.get('video_base64')
        filename = job_input.get('filename', 'input.mp4')

        if not task or not video_base64:
            return {"error": "Missing required parameters: task and video_base64"}

        # Decode video
        video_data = base64.b64decode(video_base64)

        # Create temp files
        with tempfile.TemporaryDirectory() as temp_dir:
            input_path = os.path.join(temp_dir, filename)
            output_path = os.path.join(temp_dir, f"output_{filename}")

            # Save input video
            with open(input_path, 'wb') as f:
                f.write(video_data)

            # Process based on task
            if task == 'volleyball':
                from gpu_api_service.volley_detect_api import process_volleyball_video
                from roboflow import Roboflow

                # Load model
                rf = Roboflow(api_key="WQp0964J9jw76po6tElU")
                project = rf.workspace().project("volleyball-tracking")
                model = project.version(18).model

                confidence = job_input.get('confidence', 0.2)
                marker = job_input.get('marker', 'circle')
                color = job_input.get('color', 'yellow')

                process_volleyball_video(
                    input_path=input_path,
                    output_path=output_path,
                    model=model,
                    confidence=confidence,
                    marker=marker,
                    color=color
                )

            elif task == 'action':
                from ultralytics import YOLO
                model = YOLO('Stage II - Players & Actions/actions/yV8_medium/weights/best.pt')
                confidence = job_input.get('confidence', 0.5)

                results = model.predict(
                    source=input_path,
                    conf=confidence,
                    save=True,
                    project=temp_dir,
                    name='action_output'
                )

                # Copy output
                import shutil
                output_file = os.path.join(temp_dir, 'action_output', filename)
                if os.path.exists(output_file):
                    shutil.copy(output_file, output_path)

            elif task == 'player':
                from ultralytics import YOLO
                model = YOLO('Stage II - Players & Actions/players/yV8_medium/weights/best.pt')
                confidence = job_input.get('confidence', 0.7)
                max_det = job_input.get('max_det', 12)

                results = model.predict(
                    source=input_path,
                    conf=confidence,
                    save=True,
                    project=temp_dir,
                    name='player_output',
                    max_det=max_det
                )

                # Copy output
                import shutil
                output_file = os.path.join(temp_dir, 'player_output', filename)
                if os.path.exists(output_file):
                    shutil.copy(output_file, output_path)

            elif task == 'court':
                from gpu_api_service.court_detect_api import process_court
                process_court(input_path, output_path)

            else:
                return {"error": f"Unknown task: {task}"}

            # Read and encode output
            with open(output_path, 'rb') as f:
                output_data = f.read()
                output_base64 = base64.b64encode(output_data).decode('utf-8')

            return {"output": output_base64}

    except Exception as e:
        return {"error": str(e)}

if __name__ == "__main__":
    # Start RunPod serverless handler
    runpod.serverless.start({"handler": handler})
