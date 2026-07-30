from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont
from moviepy.video.VideoClip import ImageClip
from moviepy.audio.io.AudioFileClip import AudioFileClip
from moviepy.audio.AudioClip import AudioClip, CompositeAudioClip
from moviepy.video.compositing.CompositeVideoClip import concatenate_videoclips


ROOT = Path(__file__).resolve().parent
AUDIO_PATH = ROOT / "download.wav"
OUTPUT_PATH = ROOT / "translation_session.mp4"
WIDTH, HEIGHT = 1280, 720
FONT_PATH = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"


def make_text_frame(text: str, font_size: int = 42) -> np.ndarray:
    image = Image.new("RGB", (WIDTH, HEIGHT), "white")
    draw = ImageDraw.Draw(image)
    font = ImageFont.truetype(FONT_PATH, font_size)

    lines = text.splitlines() or [text]
    line_boxes = [draw.textbbox((0, 0), line, font=font) for line in lines]
    text_width = max(bbox[2] - bbox[0] for bbox in line_boxes)
    text_height = sum(bbox[3] - bbox[1] for bbox in line_boxes) + (len(lines) - 1) * 20

    x = (WIDTH - text_width) / 2
    y = (HEIGHT - text_height) / 2
    current_y = y

    for line in lines:
        bbox = draw.textbbox((0, 0), line, font=font)
        line_width = bbox[2] - bbox[0]
        line_height = bbox[3] - bbox[1]
        draw.text(
            (x + (text_width - line_width) / 2, current_y),
            line,
            fill="black",
            font=font,
        )
        current_y += line_height + 20

    return np.array(image)


def build_video() -> None:
    first_text = "Para la caída del cabello, tengo un nuevo champú"
    second_text = first_text + "\n" + "I have a new shampoo for hair loss."

    first_frame = make_text_frame(first_text, font_size=42)
    second_frame = make_text_frame(second_text, font_size=40)

    first_clip = ImageClip(first_frame, duration=5)
    audio = AudioFileClip(str(AUDIO_PATH))
    second_clip = ImageClip(second_frame, duration=audio.duration)

    silent_audio = AudioClip(lambda t: 0, duration=first_clip.duration)

    # Build the final video sequence with no audio on the first segment.
    video = concatenate_videoclips([first_clip, second_clip])

    # Replace the audio with a silent first segment followed by the real audio.
    full_audio = CompositeAudioClip(
        [silent_audio, audio.with_start(first_clip.duration)]
    )
    video = video.with_audio(full_audio)
    video.write_videofile(
        str(OUTPUT_PATH),
        fps=24,
        codec="libx264",
        audio_codec="aac",
        logger=None,
    )


if __name__ == "__main__":
    build_video()
