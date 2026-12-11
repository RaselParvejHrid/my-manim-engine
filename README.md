
# Math Video Pipeline

A Python application for generating silent mathematical videos using Manim Community Edition and processing audio with DeepFilterNet.

## Features

- Generate vertical mathematical animations.
- Render Manim scenes.
- Add English and Bangla titles.
- Display moving channel branding.
- Export silent MP4 videos.
- Copy generated videos to a configured destination.
- Denoise audio using DeepFilterNet.

## Requirements

- Python 3.10
- FFmpeg
- FFprobe
- uv

## Installation

Clone the repository and enter the project directory:

```cmd
git clone <repository-url>
cd math-video-pipeline
```

Install dependencies:

```cmd
uv sync
```

## Configuration

Edit `config.json` to configure video resolution, frame rate, titles, branding, and output settings.

For audio denoising, configure the input path in `audio_path.txt`.

## Run

```cmd
uv run python main.py
```

## Project Structure

```text
math-video-pipeline/
├── animation.py
├── main.py
├── config.json
├── audio_path.txt
├── output/
├── README.md
├── pyproject.toml
└── uv.lock
```

## License

Not specified yet.
