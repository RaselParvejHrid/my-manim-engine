# User Manual

This guide explains how to use the Math Video Pipeline from its
command-line menu.

## 1. Start the application

Open CMD and change to the project directory:

``` cmd
cd /d D:\coding\math-video-pipeline
```

Run:

``` cmd
uv run python main.py
```

The application displays the main menu.

## 2. Menu options

### Option 1 --- Denoise Audio

Use this option to reduce unwanted noise in an audio recording with
DeepFilterNet.

Before running it:

1.  Open `audio_path.txt` when prompted, or edit it beforehand.
2.  Enter the full path to the audio file.
3.  Save the file and close the editor.
4.  Choose **1. Denoise Audio**.

The application processes the audio and saves the denoised result using
the filename configured in `config.json`.

Keep the original recording. Denoising can change the sound, and the
result should be checked by listening.

### Option 2 --- Generate Silent Video

This option creates a silent mathematical video.

#### Before generating

1.  Edit `animation.py` to define the mathematical animation.
2.  Confirm that the scene class matches `scene_class` in `config.json`
    (currently `MathVideo`).
3.  Edit `config.json` to set the English title and Bangla title.
4.  Review the branding text and its movement settings.
5.  Check the configured resolution, frame rate, quality, and output
    filename.

#### Generate

1.  Run the application.
2.  Choose **2. Generate Silent Video**.
3.  Wait for Manim to render the scene.
4.  Wait for FFmpeg to apply the overlays and encode the final MP4.
5.  Check the success message and output path.

The final video is silent. This workflow does not add narration, music,
or subtitles.

#### Titles and branding

The English and Bangla titles are configured in `config.json`.

The branding is a two-line text block. Its vertical position jumps
between configured positions after the specified interval. The
configured safe region is intended to keep it away from the central
mathematical content and bottom platform controls.

If branding overlaps the animation, adjust the values in
`branding_movement` in `config.json`. The selected positions must remain
within the configured safe bounds.

#### Where the video is saved

The final MP4 is saved in the configured output directory.

The application also attempts to copy the final video to:

``` text
D:\content\
```

If copying fails, check the console warning and use the original
output-directory file. A copy failure should not mean that the generated
video itself is lost.

### Option 3 --- Clean Output Directory

Use this option to remove generated files from the configured output
directory.

**Important:** Review the output directory before cleaning. Copy or back
up any video or audio file you want to keep.

This option is intended for generated output, not source code or project
configuration.

### Option 0 --- Exit

Closes the application.

## 3. Editing the mathematical animation

The mathematical visuals are defined in `animation.py` using Manim.

Keep the scene focused on mathematical content:

-   Equations and derivations
-   Graphs and functions
-   Geometric constructions
-   Curves and transformations
-   Mathematical simulations

The application adds titles and branding separately. Do not add those
overlays to the Manim scene unless you intentionally want them to be
part of the mathematical animation itself.

## 4. Editing configuration

Open `config.json` in a text editor.

Common settings to change:

  Setting                     What it controls
  --------------------------- ----------------------------------------
  `english_title`             English video title
  `bangla_title`              Bangla video title
  `branding_text`             Two-line channel branding
  `width`, `height`           Video resolution
  `fps`                       Frame rate
  `quality`                   Manim render quality
  `output_filename`           Final MP4 filename
  `interval_seconds`          Time between branding position changes
  `vertical_positions`        Positions used by the branding
  `safe_top`, `safe_bottom`   Permitted vertical movement range

Keep the JSON syntax valid. In particular, text containing a line break
should use `\n` inside the JSON string.

## 5. Tips for reliable results

-   Start with a short animation when testing a new scene.
-   Check equations and mathematical notation before rendering.
-   Use fonts installed on your computer.
-   Keep important mathematical content away from the title and branding
    regions.
-   Check the final video from beginning to end.
-   Keep a backup of source audio and important generated videos.
-   Do not close the terminal while Manim or FFmpeg is working.

## 6. Troubleshooting

### The application does not start

Run it from the project directory:

``` cmd
uv run python main.py
```

Read the error message. If dependencies are missing, run:

``` cmd
uv sync
```

### The animation does not render

Check that `animation.py` exists and contains the scene class named in
`config.json`. Review the Manim error in the terminal.

### The final video is missing

Check the configured output directory and the final output filename in
`config.json`. Look for FFmpeg errors in the terminal.

### The video was generated but not copied

Check whether `D:\content\` exists and is writable. Use the generated
file in the output directory if the copy operation fails.

### The output directory was cleaned

The clean option removes generated files from the configured output
directory. Re-render the video if you did not keep a backup.
