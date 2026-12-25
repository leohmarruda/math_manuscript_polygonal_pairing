# Animation: extremum-saddle pairing

`pairing_animation_1080p.mp4`: 60 s, 1080p, 60 fps, narrated by a synthetic voice
(Kokoro-82M, voice `am_michael`). An illustration of the manuscript's
statement and idea on one polygon. It is a numerical example, not evidence for the theorem in general.

Written for `paper/main.tex`, working revision of December 11, 2026 (presentation edits on v1.0, not yet
in this repository).

## Reproducing

Python 3.12 with Manim Community 0.22.1 (which installs NumPy). The voice track needs `kokoro-onnx`,
`soundfile` and the Kokoro model files. From this folder:

    python check.py
    python narration.py MODEL_DIR  # writes media/narration.wav
    manim -qh scene.py Pairing      # written under media/

- `pairing.py`: stable diameters of a polygon; traces each family of rectangles from its extremal end
  along the cofactor orientation of Section 2.
- `scene.py`: the animation.
- `narration.py`: the spoken script and its timing.
- `search.py`: how the example pentagon was chosen. It was picked for readability, among polygons on
  which the tracer succeeds, so it says nothing about how often the pairing holds.
- `check.py`: verifies the rectangles, the pairing and, by sampling chord lengths, the diameter types.

"Family" in the video means a family up to cyclic relabeling of the four corners.
