# OTTShop-AI

A Flask-based demo app that lets users pause a video, detect products in the paused frames using YOLOv8, and then identify those products with Google Gemini.

## Overview

`OTTShop-AI` combines computer vision and generative AI to turn paused video frames into shopping-style product search results. The app detects objects in frames using a local YOLOv8 model and sends cropped detections to Gemini for product naming and category inference.

## Features

- Flask web app with a video viewer and product search interface
- Local object detection using `ultralytics` YOLOv8 and `yolov8x.pt`
- Google Gemini AI for product identification from image crops
- Search/product and category search endpoints for shopping suggestions
- Demo videos hosted in `static/`

## Repository Structure

- `app.py` - main Flask application
- `requirements.txt` - Python dependencies
- `yolov8x.pt` - YOLOv8 model weights
- `static/` - contains demo video files used by the frontend
- `templates/index.html` - UI for video playback, object detection, and shopping lookup
- `frames/` - temporary folder for saved frame crops
- `thumbnails/` - optional generated thumbnails

## Requirements

- Python 3.11+ recommended
- GPU support is helpful for YOLO inference but not required
- `requirements.txt` includes:
  - Flask
  - ultralytics
  - google-ai-generativelanguage / google-genai
  - opencv-python
  - Pillow

## Setup

1. Clone or copy the repository.
2. Create a virtual environment:

```bash
python3 -m venv venv
source venv/bin/activate
```

3. Install dependencies:

```bash
pip install -r requirements.txt
```

4. Place the YOLO model file `yolov8x.pt` in the project root. It is already included in this repo.

5. Set the Gemini API key environment variable:

```bash
export GEMINI_API_KEY="your_api_key_here"
```

Optionally set the Gemini model to use:

```bash
export GEMINI_MODEL="gemini-3-flash-preview"
```

## Running the App

Start the Flask server with:

```bash
python app.py
```

Then open the local server in your browser, typically at:

```text
http://127.0.0.1:5000
```

## Usage

- Select a video from the UI
- Pause the video at a frame that contains products
- The app will detect objects in the paused frame
- Detected objects are sent to Gemini for product name and category prediction
- Search links are generated for platforms like Amazon, Flipkart, and eBay

## Environment Variables

- `GEMINI_API_KEY` - required for Gemini product identification
- `GEMINI_MODEL` - optional model name, defaults to `gemini-3-flash-preview`

## Notes

- The app currently relies on the `frames/` folder to save cropped frame images.
- If Gemini is not configured, the `/pause-event` endpoint returns an error.
- This project is primarily a demo/proof of concept for video product recognition and AI-powered shopping search.

## Troubleshooting

- Make sure `yolov8x.pt` is present and accessible.
- Verify the virtual environment is active and dependencies are installed.
- Confirm `GEMINI_API_KEY` is set before launching.
- If inference is slow, GPU acceleration or a smaller YOLO model may help.
