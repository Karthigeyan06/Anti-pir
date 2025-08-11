import os
import numpy as np
from scipy.io.wavfile import write
from pydub import AudioSegment
from moviepy.editor import VideoFileClip
from moviepy.video.fx.all import lum_contrast

# === CONFIGURATION ===
VIDEO_INPUT = "input.mp4"  # Replace with your input file name
ULTRASONIC_FREQ = 19000  # Inaudible to most humans
AMPLITUDE = 0.1
SAMPLE_RATE = 48000
DURATION = 10  # fallback duration
OUTPUT_DIR = "protected_output"
os.makedirs(OUTPUT_DIR, exist_ok=True)

# === Step 1: Generate ultrasonic tone ===
t = np.linspace(0, DURATION, int(SAMPLE_RATE * DURATION), False)
tone = (AMPLITUDE * np.sin(2 * np.pi * ULTRASONIC_FREQ * t)).astype(np.float32)
tone_int16 = np.int16(tone * 32767)
ultrasonic_path = os.path.join(OUTPUT_DIR, "ultrasonic.wav")
write(ultrasonic_path, SAMPLE_RATE, tone_int16)

# === Step 2: Extract original audio ===
original_audio_path = os.path.join(OUTPUT_DIR, "original.wav")
os.system(f"ffmpeg -y -i {VIDEO_INPUT} -vn -acodec pcm_s16le -ar {SAMPLE_RATE} -ac 1 {original_audio_path}")
original_audio = AudioSegment.from_wav(original_audio_path)

# Adjust ultrasonic tone length
tone_audio = AudioSegment.from_wav(ultrasonic_path)
if len(tone_audio) < len(original_audio):
    repeat = (len(original_audio) // len(tone_audio)) + 1
    tone_audio = tone_audio * repeat
tone_audio = tone_audio[:len(original_audio)]

# === Step 3: Mix ultrasonic with original audio ===
mixed_audio = original_audio.overlay(tone_audio)
mixed_audio_path = os.path.join(OUTPUT_DIR, "mixed.wav")
mixed_audio.export(mixed_audio_path, format="wav")

# === Step 4: Add flicker to video ===
clip = VideoFileClip(VIDEO_INPUT)
fps = clip.fps

def flicker_frame(get_frame, t):
    frame = get_frame(t)
    if int(t * 10) % 2 == 0:  # flicker every few frames
        return np.clip(frame * 1.05, 0, 255).astype(np.uint8)
    else:
        return frame


flickered_clip = clip.fl(flicker_frame)
flickered_video_path = os.path.join(OUTPUT_DIR, "flickered_video.mp4")
flickered_clip.write_videofile(flickered_video_path, audio=False, codec="libx264")

# === Step 5: Combine flickered video + new audio ===
final_output = os.path.join(OUTPUT_DIR, "protected_video.mp4")
os.system(f"ffmpeg -y -i {flickered_video_path} -i {mixed_audio_path} -c:v copy -c:a aac -strict experimental {final_output}")

print("✅ Protected video saved at:", final_output)
