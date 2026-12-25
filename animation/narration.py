"""Build media/narration.wav, the voice track:  python narration.py MODEL_DIR

MODEL_DIR holds kokoro-v1.0.onnx and voices-v1.0.bin. Needs kokoro-onnx and soundfile.
"""
import sys
from pathlib import Path

import numpy as np
import soundfile as sf
from kokoro_onnx import Kokoro

VOICE, LENGTH = "am_michael", 59.9
# The author's name is given to the voice as sounds (IPA), not as spelling.
NAME, NAME_SOUNDS = "Leo Arruda", "lˈiːoʊ ɑːɹˈuːdə"
# (earliest start in seconds, text)
LINES = [
    (0.4, "Extremum-saddle pairing for polygonal rectangle families, by Leo Arruda."),
    (4.6, "A candidate proof on Schwartz's Saddle Conjecture."),
    (7.6, "Place all four corners of a rectangle on the boundary of a polygon."),
    (11.6, "It is not alone. The corners can slide, and it stays a rectangle."),
    (16.6, "Follow this family to one end, and the rectangle flattens into a chord."),
    (21.0, "The other end is a chord too."),
    (25.2, "Such chords are called diameters. This polygon has eight stable ones."),
    (30.0, "At an extremum, the chord's length is a local maximum or minimum. At a saddle, it is neither."),
    (37.0, "The conjecture says that, for generic polygons, each family with two ends "
           "joins an extremum to a saddle."),
    (47.2, "The candidate proof gives every family a direction."),
    (50.6, "It points in at an extremum and out at a saddle, so each family has one of each."),
    (55.4, "This candidate proof covers an open dense set of simple polygons."),
]

models = Path(sys.argv[1])
tts = Kokoro(str(models / "kokoro-v1.0.onnx"), str(models / "voices-v1.0.bin"))
rate, end, clips = 24000, 0.0, []
for start, text in LINES:
    spoken, sounds = text, False
    if NAME in text:
        before, after = text.split(NAME)
        spoken = f"{tts.tokenizer.phonemize(before, 'en-us')} {NAME_SOUNDS}{after}"
        sounds = True
    samples, r = tts.create(spoken, voice=VOICE, speed=1.13, lang="en-us", is_phonemes=sounds)
    assert r == rate
    begin = max(start, end + 0.25)
    end = begin + len(samples) / rate
    clips.append((begin, samples))
    print(f"{begin:5.1f}-{end:5.1f}  (planned {start:4.1f})  {text}")
assert end <= LENGTH, f"narration runs to {end:.1f} s"
track = np.zeros(int(LENGTH * rate), dtype=np.float32)
for begin, samples in clips:
    i = int(begin * rate)
    track[i:i + len(samples)] += samples
Path("media").mkdir(exist_ok=True)
sf.write("media/narration.wav", track, rate)
