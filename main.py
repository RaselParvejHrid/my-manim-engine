
import json
import shutil
import subprocess
import sys
from pathlib import Path

from df.enhance import enhance, init_df, load_audio, save_audio


BASE_DIR = Path(__file__).resolve().parent


def load_config():
    """Load application configuration."""

    config_path = BASE_DIR / "config.json"

    if not config_path.exists():
        raise FileNotFoundError("config.json was not found.")

    with config_path.open("r", encoding="utf-8") as file:
        return json.load(file)


def get_output_directory(config):
    """Return the configured output directory."""

    output_dir = BASE_DIR / config["paths"]["output_directory"]
    output_dir.mkdir(parents=True, exist_ok=True)

    return output_dir


def confirm_audio_input():
    """Open audio_path.txt so the user can edit the input path."""

    audio_path_file = BASE_DIR / "audio_path.txt"

    if not audio_path_file.exists():
        audio_path_file.write_text("", encoding="utf-8")

    print(
        "\nOpening audio_path.txt in Notepad..."
        "\nChange the Path if necessary."
        "\nThen close Notepad."
    )

    subprocess.run(["notepad.exe", str(audio_path_file)], check=False)

    audio_path = audio_path_file.read_text(encoding="utf-8").strip()

    if not audio_path:
        raise ValueError("No audio path was provided in audio_path.txt.")

    audio_path = Path(audio_path)

    if not audio_path.is_absolute():
        audio_path = BASE_DIR / audio_path

    if not audio_path.exists():
        raise FileNotFoundError(f"Audio file not found: {audio_path}")

    print(f"\nSelected audio file: {audio_path}")

    confirmation = input("\nProceed with denoising? (Y/N): ").strip().lower()

    if confirmation != "y":
        print("\nDenoising cancelled.")
        return None

    return audio_path


def denoise_audio():
    """Convert, denoise, and save the input audio."""

    config = load_config()
    output_dir = get_output_directory(config)

    audio_path = confirm_audio_input()

    if audio_path is None:
        return

    output_filename = config["denoise"]["output_filename"]
    output_path = output_dir / output_filename
    temporary_path = output_dir / "temporary_input.wav"

    try:
        print("\nConverting input audio to WAV...")

        conversion_command = [
            "ffmpeg",
            "-y",
            "-i", str(audio_path),
            "-ar", "48000",
            "-ac", "1",
            "-c:a", "pcm_s16le",
            str(temporary_path),
        ]

        subprocess.run(
            conversion_command,
            check=True,
            capture_output=True,
            text=True,
        )

        print("\nLoading DeepFilterNet3...")

        model, df_state, _ = init_df()

        print("\nLoading audio...")

        audio, _ = load_audio(
            str(temporary_path),
            sr=df_state.sr(),
        )

        print("\nDenoising audio...")

        enhanced_audio = enhance(model, df_state, audio)

        print("\nSaving denoised audio...")

        save_audio(
            str(output_path),
            enhanced_audio,
            df_state.sr(),
        )

        print(f"\nDenoising completed successfully: {output_path}")

    except subprocess.CalledProcessError as error:
        print("\nFFmpeg conversion failed.")
        print(error.stderr or error)

    except Exception as error:
        print(f"\nERROR: {error}")

    finally:
        if temporary_path.exists():
            temporary_path.unlink()


def get_media_duration(file_path):
    """Get media duration in seconds using FFprobe."""

    command = [
        "ffprobe",
        "-v", "error",
        "-show_entries", "format=duration",
        "-of", "default=noprint_wrappers=1:nokey=1",
        str(file_path),
    ]

    result = subprocess.run(
        command,
        check=True,
        capture_output=True,
        text=True,
    )

    return float(result.stdout.strip())


def render_manim_scene(animation_path, scene_class, video_config, render_dir):
    """Render a Manim scene and return its MP4 path."""

    animation_path = Path(animation_path)
    render_dir = Path(render_dir)

    quality = video_config["quality"].lower()

    quality_flags = {
        "low": "-ql",
        "medium": "-qm",
        "high": "-qh",
    }

    if quality not in quality_flags:
        raise ValueError(
            "Invalid video quality. Choose low, medium, or high."
        )

    width = int(video_config["width"])
    height = int(video_config["height"])
    fps = int(video_config["fps"])

    command = [
        sys.executable,
        "-m", "manim",
        "render",
        quality_flags[quality],
        "--resolution", f"{width},{height}",
        "--fps", str(fps),
        "--media_dir", str(render_dir),
        "--format", "mp4",
        "-o", "silent_animation",
        str(animation_path),
        scene_class,
    ]

    print("\nRendering Manim animation...")
    print("This may take some time.")

    subprocess.run(command, check=True)

    expected_path = (
        render_dir
        / "videos"
        / animation_path.stem
        / f"{height}p{fps}"
        / "silent_animation.mp4"
    )

    if expected_path.exists():
        return expected_path

    matches = list(render_dir.rglob("silent_animation.mp4"))

    if matches:
        return matches[0]

    raise FileNotFoundError(
        "Manim finished, but the rendered MP4 could not be located."
    )


def ass_color(hex_color):
    """Convert #RRGGBB to ASS &HAABBGGRR& format."""

    value = hex_color.strip().lstrip("#")

    if len(value) != 6:
        raise ValueError(f"Invalid color: {hex_color}")

    red = value[0:2]
    green = value[2:4]
    blue = value[4:6]

    return f"&H00{blue}{green}{red}&"


def ass_time(seconds):
    """Convert seconds to ASS timestamp format."""

    centiseconds = round(seconds * 100)

    hours, remainder = divmod(centiseconds, 360000)
    minutes, remainder = divmod(remainder, 6000)
    whole_seconds, centiseconds = divmod(remainder, 100)

    return (
        f"{hours}:{minutes:02d}:"
        f"{whole_seconds:02d}.{centiseconds:02d}"
    )


def escape_ass_text(value):
    """Escape special ASS text characters."""

    return (
        str(value)
        .replace("\\", "\\\\")
        .replace("{", "\\{")
        .replace("}", "\\}")
    )


def create_title_overlay(config, duration, output_dir):
    """Create an ASS overlay with titles and moving branding."""

    overlay = config["overlay"]
    video = config["video"]

    width = int(video["width"])
    height = int(video["height"])

    english = escape_ass_text(overlay["english_title"])
    bangla = escape_ass_text(overlay["bangla_title"])

    branding = escape_ass_text(overlay["branding_text"])
    branding = branding.replace("\r\n", "\n")
    branding = branding.replace("\r", "\n")
    branding = branding.replace("\n", r"\N")

    english_font = overlay["english_font"]
    bangla_font = overlay["bangla_font"]
    branding_font = overlay["branding_font"]

    english_size = int(overlay["english_font_size"])
    bangla_size = int(overlay["bangla_font_size"])
    branding_size = int(overlay["branding_font_size"])

    title_color = ass_color(overlay["title_color"])
    branding_color = ass_color(overlay["branding_color"])
    outline_color = ass_color(overlay["outline_color"])

    outline_width = float(overlay["outline_width"])

    top_margin = int(overlay["top_margin"])
    bangla_gap = int(overlay["bangla_gap"])

    # Branding movement settings.
    movement = overlay.get("branding_movement", {})

    interval = float(movement.get("interval_seconds", 3))
    positions = movement.get(
        "vertical_positions",
        [1480, 1560, 1640],
    )

    if interval <= 0:
        raise ValueError(
            "Branding movement interval must be greater than zero."
        )

    if not positions:
        raise ValueError(
            "At least one branding vertical position is required."
        )

    positions = [int(position) for position in positions]

    # Reserve the bottom region for branding.
    safe_top = int(movement.get("safe_top", 1400))
    safe_bottom = int(movement.get("safe_bottom", height - 250))

    if safe_top >= safe_bottom:
        raise ValueError(
            "Branding safe_top must be smaller than safe_bottom."
        )

    for position in positions:
        if not safe_top <= position <= safe_bottom:
            raise ValueError(
                f"Branding position {position} is outside "
                f"the safe zone ({safe_top} to {safe_bottom})."
            )

    # Titles remain fixed.
    bangla_margin = top_margin + english_size + bangla_gap

    english_style = (
        f"Style: EnglishTitle,{english_font},{english_size},"
        f"{title_color},&H000000FF&,{outline_color},&H80000000&,"
        f"0,0,0,0,100,100,0,0,1,{outline_width},0,8,"
        f"60,60,{top_margin},1"
    )

    bangla_style = (
        f"Style: BanglaTitle,{bangla_font},{bangla_size},"
        f"{title_color},&H000000FF&,{outline_color},&H80000000&,"
        f"0,0,0,0,100,100,0,0,1,{outline_width},0,8,"
        f"60,60,{bangla_margin},1"
    )

    branding_style = (
        f"Style: Branding,{branding_font},{branding_size},"
        f"{branding_color},&H000000FF&,{outline_color},&H80000000&,"
        f"0,0,0,0,100,100,0,0,1,{outline_width},0,5,"
        f"0,0,0,1"
    )

    header = f"""[Script Info]
ScriptType: v4.00+
PlayResX: {width}
PlayResY: {height}
WrapStyle: 2
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
{english_style}
{bangla_style}
{branding_style}

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""

    start = ass_time(0)
    end = ass_time(duration)

    events = [
        f"Dialogue: 0,{start},{end},EnglishTitle,,0,0,0,,{english}",
        f"Dialogue: 0,{start},{end},BanglaTitle,,0,0,0,,{bangla}",
    ]

    # Generate separate branding events.
    # Each event places both lines at a new vertical position.
    current_time = 0.0
    position_index = 0

    while current_time < duration:

        next_time = min(current_time + interval, duration)

        position = positions[position_index % len(positions)]

        event_start = ass_time(current_time)
        event_end = ass_time(next_time)

        # Alignment 5 = center.
        # X = horizontal center of the video.
        # Y = selected vertical position.
        position_override = (
            f"{{\\an5\\pos({width // 2},{position})}}"
        )

        events.append(
            f"Dialogue: 1,{event_start},{event_end},"
            f"Branding,,0,0,0,,"
            f"{position_override}{branding}"
        )

        current_time = next_time
        position_index += 1

    overlay_path = output_dir / "video_overlay.ass"

    overlay_path.write_text(
        header + "\n".join(events) + "\n",
        encoding="utf-8-sig",
    )

    return overlay_path


def escape_filter_path(file_path):
    """Escape a Windows path for an FFmpeg filter argument."""

    value = str(Path(file_path).resolve()).replace("\\", "/")

    value = value.replace(":", r"\:")
    value = value.replace("'", r"\'")
    value = value.replace(",", r"\,")
    value = value.replace("[", r"\[")
    value = value.replace("]", r"\]")

    return value


def apply_overlay(animation_path, overlay_path, output_path):
    """Apply titles and moving branding to the animation."""

    escaped_overlay = escape_filter_path(overlay_path)

    video_filter = f"subtitles=filename='{escaped_overlay}'"

    command = [
        "ffmpeg",
        "-y",
        "-i", str(animation_path),
        "-vf", video_filter,
        "-an",
        "-c:v", "libx264",
        "-preset", "medium",
        "-crf", "18",
        "-pix_fmt", "yuv420p",
        "-movflags", "+faststart",
        str(output_path),
    ]

    print("\nApplying titles and moving branding...")

    subprocess.run(command, check=True)


def generate_video():
    """Generate a silent Manim video with titles and moving branding."""

    config = load_config()

    video_config = config["video"]
    overlay_config = config["overlay"]

    output_dir = get_output_directory(config)

    animation_path = BASE_DIR / video_config["animation_filename"]

    if not animation_path.exists():
        raise FileNotFoundError(
            f"Manim animation file not found: {animation_path}"
        )

    for key in (
        "english_title",
        "bangla_title",
        "branding_text",
    ):
        if not overlay_config[key].strip():
            raise ValueError(f"{key} cannot be empty.")

    render_dir = output_dir / "manim_media"
    render_dir.mkdir(parents=True, exist_ok=True)

    rendered_video = render_manim_scene(
        animation_path=animation_path,
        scene_class=video_config["scene_class"],
        video_config=video_config,
        render_dir=render_dir,
    )

    duration = get_media_duration(rendered_video)

    overlay_path = create_title_overlay(
        config=config,
        duration=duration,
        output_dir=output_dir,
    )

    output_path = output_dir / video_config["output_filename"]

    apply_overlay(
        animation_path=rendered_video,
        overlay_path=overlay_path,
        output_path=output_path,
    )
    copy_final_video(output_path)

    print("\nSilent video generated successfully!")
    print(f"\nOutput: {output_path}")


def clean_output_directory():
    """Delete the contents of the output directory."""

    config = load_config()
    output_dir = get_output_directory(config)

    confirmation = input(
        "\nThis will delete everything inside the output directory."
        "\nContinue? (Y/N): "
    ).strip().lower()

    if confirmation != "y":
        print("\nCleanup cancelled.")
        return

    for item in output_dir.iterdir():
        if item.is_dir():
            shutil.rmtree(item)
        else:
            item.unlink()

    print("\nOutput directory cleaned successfully.")


def show_menu():
    """Display the main menu."""

    print("\n" + "=" * 40)
    print("       MATH VIDEO PIPELINE")
    print("=" * 40)
    print("1. Denoise Audio")
    print("2. Generate Silent Video")
    print("3. Clean Output Directory")
    print("0. Exit")
    print("=" * 40)


def main():
    """Main application loop."""

    while True:
        show_menu()

        choice = input("\nChoose an option: ").strip()

        if choice == "1":
            try:
                print("\nLoading configuration...")
                denoise_audio()

            except Exception as error:
                print(f"\nERROR: {error}")

        elif choice == "2":
            try:
                print("\nLoading configuration...")
                generate_video()

            except subprocess.CalledProcessError as error:
                print(f"\nERROR: A command failed: {error}")

            except Exception as error:
                print(f"\nERROR: {error}")

        elif choice == "3":
            try:
                clean_output_directory()

            except Exception as error:
                print(f"\nERROR: {error}")

        elif choice == "0":
            print("\nGoodbye!")
            break

        else:
            print("\nInvalid choice. Please try again.")


def copy_final_video(source_path):
    """Copy the generated video to D:\\content and verify the copy."""

    source_path = Path(source_path)
    destination_dir = Path("D:/content")

    print("\nCopying final video...")

    try:
        # Confirm the source video exists.
        if not source_path.is_file():
            raise FileNotFoundError(
                f"Generated video not found: {source_path}"
            )

        # Create destination directory if necessary.
        destination_dir.mkdir(parents=True, exist_ok=True)

        destination_path = destination_dir / source_path.name

        # Copy the video.
        shutil.copy2(source_path, destination_path)

        # Verify the copied file.
        if not destination_path.is_file():
            raise IOError("Copy operation finished, but destination file is missing.")

        if source_path.stat().st_size != destination_path.stat().st_size:
            raise IOError("Copied file size does not match the original.")

        print("\nVideo copied and verified successfully!")
        print(f"Source:      {source_path}")
        print(f"Destination: {destination_path}")

    except (OSError, IOError) as error:
        print("\nWARNING: Video generation succeeded, but copying failed.")
        print(f"Reason: {error}")
        print(f"Generated video is still available at: {source_path}")
        

if __name__ == "__main__":
    main()
