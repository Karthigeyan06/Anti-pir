import wave
import struct

def embed_watermark(input_wav, watermark_text, output_wav):
    with wave.open(input_wav, 'rb') as wav:
        params = wav.getparams()
        frames = wav.readframes(params.nframes)

    samples = list(struct.unpack('<' + 'h' * (len(frames) // 2), frames))

    # Convert watermark to binary
    watermark_bin = ''.join(f'{ord(c):08b}' for c in watermark_text)
    if len(watermark_bin) > len(samples):
        raise ValueError("Watermark too long for the audio file!")

    # Embed watermark into LSB
    for i, bit in enumerate(watermark_bin):
        samples[i] = (samples[i] & ~1) | int(bit)

    # Pack and write to output
    modified_frames = struct.pack('<' + 'h' * len(samples), *samples)
    with wave.open(output_wav, 'wb') as out:
        out.setparams(params)
        out.writeframes(modified_frames)

    print(f"Watermark embedded: {watermark_text}")
embed_watermark("input_audio.wav", "THEATER1", "user1.wav")
embed_watermark("input_audio.wav", "THEATER2", "user2.wav")
