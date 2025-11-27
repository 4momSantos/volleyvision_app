"""
Court detection processing module for API
Adapted from Stage III - Court Detection/court_detect.py
"""
import cv2
import os
import sys
import subprocess

def process_court(input_path: str, output_path: str):
    """
    Process video/image for court detection

    Args:
        input_path: Path to input file
        output_path: Path to save output file
    """

    # Get the court_detect.py script path
    court_detect_script = os.path.join(
        os.path.dirname(__file__),
        '..',
        'Stage III - Court Detection',
        'court_detect.py'
    )

    if not os.path.exists(court_detect_script):
        raise FileNotFoundError(f"Court detection script not found: {court_detect_script}")

    # Run court detection script
    command = [
        "python",
        court_detect_script,
        "--input_path", input_path,
        "--output_path", output_path
    ]

    result = subprocess.run(command, capture_output=True, text=True)

    if result.returncode != 0:
        raise RuntimeError(f"Court detection failed: {result.stderr}")

    if not os.path.exists(output_path):
        raise RuntimeError("Court detection did not produce output file")

    return output_path
