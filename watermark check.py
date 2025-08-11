import wave
import struct

def extract_watermark(input_wav, length=10):
    with wave.open(input_wav, 'rb') as wav:
        frames = wav.readframes(wav.getnframes())

    samples = list(struct.unpack('<' + 'h' * (len(frames) // 2), frames))

    # Extract bits
    bits = [str(samples[i] & 1) for i in range(length * 8)]
    watermark_bin = ''.join(bits)

    # Convert binary to string
    watermark = ''.join(chr(int(watermark_bin[i:i+8], 2)) for i in range(0, len(watermark_bin), 8))
    return watermark

wm = extract_watermark("user2.wav", length=8)
print("Watermark found:", wm)
