# Math Video Pipeline

A Windows-based Python application for creating silent, vertical
mathematical videos with [Manim Community
Edition](https://www.manim.community/) and processing audio with
DeepFilterNet.

## Features

-   Render mathematical animations from `animation.py`.
-   Add English and Bangla title overlays from `config.json`.
-   Display two-line channel branding that jumps between configured
    vertical positions.
-   Export a silent MP4 video.
-   Copy the finished video to `D:\content\`.
-   Denoise an audio file with DeepFilterNet.
-   Clean generated files from the output directory.

## Requirements

-   Windows 10 or later
-   Python 3.10
-   [uv](https://docs.astral.sh/uv/)
-   FFmpeg and FFprobe available on `PATH`
-   A working Python environment capable of installing Manim and
    DeepFilterNet dependencies

## Quick start

Open CMD in the project directory:

``` cmd
uv sync
uv run python main.py
```

Use the interactive menu:

1.  Denoise Audio
2.  Generate Silent Video
3.  Clean Output Directory
4.  Exit

## Main project files

  -----------------------------------------------------------------------
  File or directory                   Purpose
  ----------------------------------- -----------------------------------
  `main.py`                           CLI, audio denoising, Manim
                                      rendering, overlays, FFmpeg
                                      processing, and output copying

  `animation.py`                      Manim scene containing the
                                      mathematical animation

  `config.json`                       Video, title, branding, and output
                                      configuration

  `audio_path.txt`                    Local input-audio path used by the
                                      denoising workflow

  `output/`                           Generated intermediate and final
                                      files

  `pyproject.toml`                    Project metadata and Python
                                      dependencies

  `uv.lock`                           Locked dependency versions

  `src/math_video_pipeline/`          Minimal package scaffold required
                                      by the configured `uv_build`
                                      backend
  -----------------------------------------------------------------------

## Generate a silent video

1.  Edit the mathematical scene in `animation.py`.
2.  Set the titles, video settings, and branding in `config.json`.
3.  Run `uv run python main.py`.
4.  Choose **2. Generate Silent Video**.
5.  Find the generated MP4 in the configured output directory. The
    application also attempts to copy it to `D:\content\`.

The mathematical scene is silent. Titles and branding are added by the
application after Manim renders the scene.

## Denoise audio

1.  Put the input audio path in `audio_path.txt` when prompted by the
    application.
2.  Choose **1. Denoise Audio**.
3.  The denoised file is written using the filename configured under
    `denoise.output_filename`.

## Important notes

-   `animation.py` is for mathematical visuals. Keep titles, Bangla text
    overlays, and channel branding in the application overlay workflow.
-   The video-generation workflow does not create narration, subtitles,
    or a combined audio track.
-   FFmpeg and FFprobe must be accessible from CMD.
-   Do not commit `.venv/`, generated videos, private credentials, or
    machine-specific audio paths.
-   The copy destination `D:\content\` is machine-specific. Change the
    copy function if you want a different destination.

## Development

Run the application:

``` cmd
uv run python main.py
```

Check dependency resolution:

``` cmd
uv tree
```

Refresh the lockfile after intentional dependency changes:

``` cmd
uv lock
```

See [DEVELOPER MANUAL.md](DEVELOPER%20MANUAL.md), [SETUP
MANUAL.md](SETUP%20MANUAL.md), and [USER MANUAL.md](USER%20MANUAL.md)
for more detail.
