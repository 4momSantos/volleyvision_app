"""
Client for GPU API Service
Handles communication with remote GPU cloud API
"""
import os
import requests
from typing import Optional
from django.conf import settings

class GPUAPIClient:
    """Client for communicating with GPU API service"""

    def __init__(self, api_url: Optional[str] = None):
        """
        Initialize GPU API client

        Args:
            api_url: URL of GPU API service. If not provided, reads from settings or env
        """
        self.api_url = api_url or getattr(settings, 'GPU_API_URL', None) or os.getenv('GPU_API_URL')

        if not self.api_url:
            raise ValueError(
                "GPU_API_URL not configured. Set it in settings.py or as environment variable"
            )

        # Remove trailing slash
        self.api_url = self.api_url.rstrip('/')

    def health_check(self) -> dict:
        """
        Check if GPU API service is online

        Returns:
            dict: Service status and GPU info
        """
        try:
            response = requests.get(f"{self.api_url}/", timeout=10)
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            raise ConnectionError(f"Failed to connect to GPU API: {e}")

    def process_volleyball(
        self,
        video_path: str,
        output_path: str,
        confidence: float = 0.2,
        marker: str = 'circle',
        color: str = 'yellow',
        no_trace: bool = False
    ) -> str:
        """
        Process video for volleyball detection

        Args:
            video_path: Path to input video
            output_path: Path to save output video
            confidence: Detection confidence threshold
            marker: 'circle' or 'box'
            color: Color for highlighting
            no_trace: Don't draw trajectory

        Returns:
            str: Path to processed video
        """
        with open(video_path, 'rb') as f:
            files = {'file': (os.path.basename(video_path), f, 'video/mp4')}
            data = {
                'confidence': confidence,
                'marker': marker,
                'color': color,
                'no_trace': no_trace
            }

            response = requests.post(
                f"{self.api_url}/process/volleyball",
                files=files,
                data=data,
                timeout=600  # 10 minutes timeout for video processing
            )

            response.raise_for_status()

            # Save response to output path
            with open(output_path, 'wb') as out_f:
                out_f.write(response.content)

            return output_path

    def process_action(
        self,
        file_path: str,
        output_path: str,
        confidence: float = 0.5
    ) -> str:
        """
        Process video/image for action detection

        Args:
            file_path: Path to input file
            output_path: Path to save output file
            confidence: Detection confidence threshold

        Returns:
            str: Path to processed file
        """
        # Determine media type
        ext = os.path.splitext(file_path)[1].lower()
        media_type = 'video/mp4' if ext in ['.mp4', '.avi', '.mov'] else 'image/jpeg'

        with open(file_path, 'rb') as f:
            files = {'file': (os.path.basename(file_path), f, media_type)}
            data = {'confidence': confidence}

            response = requests.post(
                f"{self.api_url}/process/action",
                files=files,
                data=data,
                timeout=600
            )

            response.raise_for_status()

            # Save response to output path
            with open(output_path, 'wb') as out_f:
                out_f.write(response.content)

            return output_path

    def process_player(
        self,
        file_path: str,
        output_path: str,
        confidence: float = 0.7,
        max_det: int = 12
    ) -> str:
        """
        Process video/image for player detection

        Args:
            file_path: Path to input file
            output_path: Path to save output file
            confidence: Detection confidence threshold
            max_det: Maximum number of detections

        Returns:
            str: Path to processed file
        """
        # Determine media type
        ext = os.path.splitext(file_path)[1].lower()
        media_type = 'video/mp4' if ext in ['.mp4', '.avi', '.mov'] else 'image/jpeg'

        with open(file_path, 'rb') as f:
            files = {'file': (os.path.basename(file_path), f, media_type)}
            data = {
                'confidence': confidence,
                'max_det': max_det
            }

            response = requests.post(
                f"{self.api_url}/process/player",
                files=files,
                data=data,
                timeout=600
            )

            response.raise_for_status()

            # Save response to output path
            with open(output_path, 'wb') as out_f:
                out_f.write(response.content)

            return output_path

    def process_court(
        self,
        file_path: str,
        output_path: str
    ) -> str:
        """
        Process video/image for court detection

        Args:
            file_path: Path to input file
            output_path: Path to save output file

        Returns:
            str: Path to processed file
        """
        # Determine media type
        ext = os.path.splitext(file_path)[1].lower()
        media_type = 'video/mp4' if ext in ['.mp4', '.avi', '.mov'] else 'image/jpeg'

        with open(file_path, 'rb') as f:
            files = {'file': (os.path.basename(file_path), f, media_type)}

            response = requests.post(
                f"{self.api_url}/process/court",
                files=files,
                timeout=600
            )

            response.raise_for_status()

            # Save response to output path
            with open(output_path, 'wb') as out_f:
                out_f.write(response.content)

            return output_path
