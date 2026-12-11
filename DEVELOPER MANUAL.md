# Developer Manual

This document describes the current architecture and the conventions for
maintaining the Math Video Pipeline.

## 1. Architecture overview

The application is intentionally kept small and script-oriented.

``` text
math-video-pipeline/
├── .gitignore
├── .python-version
├── animation.py
├── audio_path.txt
├── config.json
├── main.py
├── output/
├── pyproject.toml
├── README.md
├── SETUP MANUAL.md
├── DEVELOPER MANUAL.md
├── USER MANUAL.md
├── uv.lock
└── src/
    └── math_video_pipeline/
        └── __init__.py
```

`main.py` and `animation.py` remain in the repository root. The minimal
`src/math_video_pipeline/__init__.py` package scaffold is retained
because the project uses `uv_build`; removing it causes package-build
operations such as `uv remove` to fail.

## 2. Responsibilities

### `main.py`

The main application is responsible for:

-   Loading `config.json`.
-   Resolving output paths.
-   Reading the local audio path for denoising.
-   Running DeepFilterNet audio enhancement.
-   Invoking Manim to render `animation.py`.
-   Measuring rendered media duration with FFprobe.
-   Creating the title and branding overlay.
-   Applying the overlay and encoding the final silent MP4 with FFmpeg.
-   Copying the final video to `D:\content\`.
-   Cleaning the configured output directory.
-   Displaying and handling the CLI menu.

Keep orchestration and filesystem/process management in this file unless
the application grows enough to justify splitting modules.

### `animation.py`

This file contains the Manim scene. The configured scene class is
currently `MathVideo`.

Keep this file focused on mathematical content:

-   Mathematical objects and constructions
-   Graphs, curves, equations, and transformations
-   Mathematical simulations and visual explanations

Do not put the channel titles, Bangla overlay text, subtitles, or
branding in this file. Those are managed separately by the application.

### `config.json`

This file stores settings that should be editable without changing
Python code, including:

-   Input and output paths
-   Denoised-audio filename
-   Video dimensions, frame rate, quality, and output filename
-   Manim animation filename and scene class
-   English and Bangla titles
-   Branding text, fonts, sizes, colors, and outline
-   Branding movement interval, vertical positions, and safe bounds

When adding a setting, update both the configuration and the code that
reads it. Validate required values and provide useful errors.

## 3. Video generation flow

The expected high-level sequence is:

1.  Load and validate configuration.
2.  Check that the configured animation script exists.
3.  Validate that title and branding strings are not empty.
4.  Render the Manim scene into the output media directory.
5.  Read the rendered duration using FFprobe.
6.  Create the timed title/branding overlay.
7.  Use FFmpeg to apply the overlay and encode the final MP4.
8.  Attempt to copy the final MP4 to `D:\content\`.
9.  Report the output location.

The rendered Manim scene is the visual base. The final output is silent;
this workflow does not mux narration or music.

## 4. Audio denoising flow

The denoising feature uses DeepFilterNet through `df.enhance`. Keep the
original audio-processing path separate from video generation. The
configured output filename is under the `denoise` section of
`config.json`.

The audio input path is local machine state and should not be committed
to Git.

## 5. Dependencies

Declare direct imports as direct project dependencies. Current
application imports include:

-   Python standard library modules such as `json`, `shutil`,
    `subprocess`, `sys`, and `pathlib`
-   `df.enhance` from DeepFilterNet
-   `manim`
-   `numpy` in the animation

PyTorch and torchaudio are retained as part of the current audio/ML
dependency setup. Do not remove them solely because they are not
imported directly in `main.py`; verify DeepFilterNet compatibility
first.

The former transcription workflow was removed from the application menu.
`faster-whisper` and `groq` are not required by the current `main.py` or
`animation.py`; remove them from `pyproject.toml` using `uv remove` once
the current environment and application are ready for that dependency
change.

## 6. Dependency management with uv

Use the project environment through `uv`:

``` cmd
uv sync
uv tree
uv lock
```

Add a dependency:

``` cmd
uv add package-name
```

Remove a dependency:

``` cmd
uv remove package-name
```

Do not manually edit `uv.lock`. Let `uv` regenerate it after changes to
`pyproject.toml`.

The project pins Python to the 3.10 series through `.python-version` and
`requires-python`.

## 7. Manim and FFmpeg

The application invokes Manim as a subprocess. Preserve the configured
resolution, frame rate, quality selection, media directory, and scene
class when changing the rendering function.

Manim caching should remain enabled. Do not add `--disable_caching`
unless there is a specific debugging reason.

FFmpeg and FFprobe are external executables. Check that both resolve
from CMD:

``` cmd
ffmpeg -version
ffprobe -version
```

## 8. Output and cleanup safety

The `output/` directory contains generated and intermediate artifacts.
The `.gitignore` should ignore its contents while allowing
`output/.gitkeep` to preserve the directory in Git.

Before changing the cleanup function, ensure it cannot delete files
outside the configured output directory. Do not broaden deletion to the
project root or the `D:\content\` destination.

The final-video copy function should:

-   Verify that the source file exists.
-   Create the destination directory if needed.
-   Copy the file.
-   Verify that the destination exists and has the same size.
-   Report copy failures without deleting or invalidating the generated
    source video.

## 9. Coding and maintenance conventions

-   Prefer `pathlib.Path` for filesystem paths.
-   Use `subprocess.run` with argument lists rather than
    shell-concatenated commands.
-   Check subprocess return codes and show actionable error messages.
-   Keep user-editable settings in `config.json`.
-   Preserve the current Windows CMD workflow in documentation.
-   Avoid adding dependencies for tasks that the standard library can
    handle.
-   Do not silently change output filenames or directories.

## 10. Verification checklist

After modifying the project:

-   [ ] `uv sync` completes successfully.
-   [ ] `uv run python main.py` displays the menu.
-   [ ] Audio denoising completes and produces the configured output.
-   [ ] Manim renders the configured scene.
-   [ ] FFprobe returns a valid duration.
-   [ ] FFmpeg produces the final silent MP4.
-   [ ] Titles and branding are visible and positioned correctly.
-   [ ] Branding jumps between safe vertical positions without covering
    the main content.
-   [ ] The final video copy is verified, or a clear warning is shown.
-   [ ] Clean Output Directory only affects the intended output
    directory.

## 11. Git hygiene

Do not commit:

-   `.venv/`
-   `__pycache__/` or compiled Python files
-   Generated videos or intermediate output
-   Local `audio_path.txt` contents
-   Credentials, tokens, or secret configuration

Review staged changes before committing:

``` cmd
git status
git diff --cached --stat
```
