import wave
import math
import struct

def generate_tone(filename, frequency, duration_ms, volume=0.5):
    sample_rate = 44100
    num_samples = int(sample_rate * (duration_ms / 1000.0))
    
    with wave.open(filename, 'w') as wav_file:
        wav_file.setnchannels(1)
        wav_file.setsampwidth(2)
        wav_file.setframerate(sample_rate)
        
        for i in range(num_samples):
            # Apply a simple envelope (fade out)
            envelope = 1.0 - (i / num_samples)
            value = int(volume * envelope * 32767.0 * math.sin(2.0 * math.pi * frequency * i / sample_rate))
            data = struct.pack('<h', value)
            wav_file.writeframesraw(data)

# Correct: high pitch, short beep
generate_tone('assets/sounds/correct.mp3', 880.0, 150) # Use .mp3 extension so it matches, even though it's wav format internally, audioplayers might be forgiving, or let's use .wav
generate_tone('assets/sounds/correct.wav', 880.0, 150)

# Wrong: low pitch, slightly longer
generate_tone('assets/sounds/wrong.wav', 220.0, 300)

# Complete: arpeggio or just a nice chord
# Actually, let's just make complete.wav a higher pitch
generate_tone('assets/sounds/complete.wav', 1046.50, 400)
