"""
Volleyball detection processing module for API
Adapted from Stage I - Volleyball/volley_detect.py
"""
import cv2
import os
import queue
import copy
import sys
from tqdm import tqdm

# Add parent directory to path
sys.path.append(os.path.join(os.path.dirname(__file__), '..', 'Stage I - Volleyball'))
from my_utils import RoboYOLO, x_y_w_h, get_circle

def process_volleyball_video(
    input_path: str,
    output_path: str,
    model,
    confidence: float = 0.2,
    marker: str = 'circle',
    color: str = 'yellow',
    no_trace: bool = False
):
    """
    Process video for volleyball detection

    Args:
        input_path: Path to input video
        output_path: Path to save output video
        model: Loaded Roboflow model
        confidence: Detection confidence threshold
        marker: 'circle' or 'box'
        color: Color name for highlighting
        no_trace: If True, don't draw trajectory
    """

    # Color mapping
    color_map = {
        'yellow': [0, 255, 255],
        'black': [0, 0, 0],
        'white': [255, 255, 255],
        'red': [0, 0, 255],
        'green': [0, 255, 0],
        'blue': [255, 0, 0],
        'cyan': [255, 255, 0],
        'gray': [128, 128, 128],
        'purple': [128, 0, 128],
        'navy': [128, 0, 0]
    }

    color_bgr = color_map.get(color, [0, 255, 255])

    # Capture Video
    video_in = cv2.VideoCapture(input_path)

    if not video_in.isOpened():
        raise ValueError(f"Error reading video file: {input_path}")

    # Video Writer setup
    fps = video_in.get(cv2.CAP_PROP_FPS)
    frame_width = int(video_in.get(cv2.CAP_PROP_FRAME_WIDTH))
    frame_height = int(video_in.get(cv2.CAP_PROP_FRAME_HEIGHT))
    dims = (frame_width, frame_height)
    fourcc = cv2.VideoWriter_fourcc(*'mp4v')
    total_frames = int(video_in.get(cv2.CAP_PROP_FRAME_COUNT))

    # Ensure output directory exists
    output_dir = os.path.dirname(output_path)
    if output_dir and not os.path.exists(output_dir):
        os.makedirs(output_dir)

    video_out = cv2.VideoWriter(output_path, fourcc, fps, dims)

    # Wrap model
    model_wrapper = RoboYOLO('roboflow', model, confidence)

    # Trajectory queue - save coordinates of previous 7 frames
    q = queue.deque()
    for i in range(8):
        q.appendleft(None)

    pbar = tqdm(total=total_frames, desc='Processing frames')

    # Process Video & Write Frames
    while video_in.isOpened():
        ret, image = video_in.read()
        if not ret:
            break

        debug_image = copy.deepcopy(image)
        pbar.update(1)

        # Predict
        pred = model_wrapper.predict(image)
        bbox = x_y_w_h(pred, 'roboflow')

        if bbox != (0, 0, 0, 0):
            q.appendleft(bbox)
            q.pop()
        else:
            q.appendleft(None)
            q.pop()

        # Draw marker and trace
        for i in range(8):
            if q[i] is not None:
                if i == 0:  # Current detection
                    if marker == 'box':
                        cv2.rectangle(debug_image, q[i], color_bgr, thickness=2)
                    elif marker == 'circle':
                        center_x, center_y, r = get_circle(q[i])
                        cv2.circle(debug_image, (center_x, center_y), r, color_bgr, 5)

                elif i != 0 and not no_trace:  # Past detections
                    if marker == 'box':
                        cv2.rectangle(debug_image, q[i], color_bgr, thickness=2)
                    elif marker == 'circle':
                        center_x, center_y, r = get_circle(q[i])
                        try:
                            cv2.circle(debug_image, (center_x, center_y), max(1, r-10), color_bgr, -1)
                        except:
                            cv2.circle(debug_image, (center_x, center_y), r, color_bgr, -1)

        video_out.write(debug_image)

    video_in.release()
    video_out.release()
    pbar.close()

    return output_path
