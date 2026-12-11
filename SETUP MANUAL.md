# Setup Manual

This guide explains how to prepare a Windows machine to run the Math
Video Pipeline.

## 1. Install prerequisites

Install the following:

1.  **Python 3.10** --- the project targets Python `>=3.10,<3.11`.
2.  **uv** --- Python project and dependency manager.
3.  **FFmpeg** --- video processing and encoding.
4.  **FFprobe** --- media metadata and duration inspection. It is
    distributed with FFmpeg.

After installation, open CMD and verify:

``` cmd
python --version
uv --version
ffmpeg -version
ffprobe -version
```

The Python version should be 3.10.x.

If `ffmpeg` or `ffprobe` is not recognized, add the FFmpeg `bin`
directory to the Windows `PATH`, then open a new CMD window.

## 2. Get the project

Clone the repository:

``` cmd
git clone https://github.com/RaselParvejHrid/my-manim-engine.git
cd my-manim-engine
```

If you already have the repository, change to its directory instead.

## 3. Install Python dependencies

From the project root:

``` cmd
uv sync
```

`uv` reads `pyproject.toml` and `uv.lock`, creates or updates `.venv`,
and installs the locked dependencies.

Run:

``` cmd
uv tree
```

to inspect the installed dependency tree.

Do not install packages globally unless you have a specific reason.
Prefer `uv add package-name` for new project dependencies.

## 4. Check the project files

The project should contain these important files:

-   `main.py`
-   `animation.py`
-   `config.json`
-   `pyproject.toml`
-   `uv.lock`
-   `src/math_video_pipeline/__init__.py`

The minimal `src/math_video_pipeline` package scaffold is required by
the current `uv_build` configuration, even though the application entry
point is the root-level `main.py`.

## 5. Configure the application

Open `config.json` in a text editor.

Review these sections:

### `paths`

-   `audio_input_file`: text file containing the input audio path.
-   `output_directory`: directory for generated files.

### `denoise`

-   `output_filename`: name of the denoised audio file.

### `video`

-   `width` and `height`: output dimensions. The current target is
    vertical 1080 × 1920.
-   `fps`: frame rate.
-   `quality`: Manim render quality.
-   `output_filename`: final video filename.
-   `animation_filename`: Manim script filename.
-   `scene_class`: class name in the animation script. The current scene
    class is `MathVideo`.

### `overlay`

Configure the English title, Bangla title, branding text, fonts, sizes,
colors, outline, and title spacing.

The branding movement settings control how frequently the branding
jumps, which vertical positions it uses, and the permitted safe region.

Use fonts installed on the Windows machine. If a configured font is
unavailable, the rendered text may use a fallback font.

## 6. Configure audio input

The denoising workflow uses `audio_path.txt`.

Open the file and enter the full path to the audio file, for example:

``` text
D:\content\audio\input.wav
```

Use a path to an existing audio file. Do not commit a personal or
machine-specific path to Git.

## 7. Run the application

``` cmd
uv run python main.py
```

The menu provides:

``` text
1. Denoise Audio
2. Generate Silent Video
3. Clean Output Directory
0. Exit
```

## 8. Verify the installation

Check the CLI:

``` cmd
uv run python main.py
```

Check Manim:

``` cmd
uv run manim --version
```

Check FFmpeg tools:

``` cmd
ffmpeg -version
ffprobe -version
```

For a complete verification, generate a short test animation and confirm
that the final MP4 can be played.

## 9. Common setup problems

### `uv` is not recognized

Install uv and reopen CMD. Confirm with `uv --version`.

### Python version mismatch

Install Python 3.10 and make sure uv can locate it. The project
configuration intentionally excludes Python 3.11 and later.

### `ffmpeg` or `ffprobe` is not recognized

Add the FFmpeg `bin` folder to `PATH`, reopen CMD, and retry.

### Manim fails during rendering

Check that the scene class configured in `config.json` exists in
`animation.py`. Also check the Manim error output for missing LaTeX or
font dependencies if the scene uses them.

### `uv remove` or package build reports a missing module under `src`

Restore the minimal package scaffold:

``` cmd
mkdir src\math_video_pipeline
type nul > src\math_video_pipeline\__init__.py
```

This scaffold is required by the configured build backend.

### Video is generated but not copied to `D:\content\`

Check that the destination drive exists and that the current Windows
account can write to `D:\content\`. The generated file should remain in
the configured output directory even if copying fails.

## 10. Updating dependencies

After intentionally changing dependencies:

``` cmd
uv add package-name
uv remove package-name
uv lock
uv sync
```

Commit both `pyproject.toml` and `uv.lock` so other machines can
reproduce the environment.
