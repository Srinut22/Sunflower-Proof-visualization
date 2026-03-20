# Erdős-Rado Sunflower Theorem - Manim Animation

A visual proof of the sunflower lemma with bounds \( N(r,k) < (r-1)^k \cdot k! \).

## Setup

### macOS (Homebrew)

```bash
brew install py3cairo pkg-config
pip install -r requirements.txt
```

### Linux (Ubuntu/Debian)

```bash
sudo apt install libcairo2-dev pkg-config python3-dev
pip install -r requirements.txt
```

### Alternative: Conda (easiest)

```bash
conda create -n manim python=3.11
conda activate manim
conda install -c conda-forge manim
```

For LaTeX (math rendering), install a TeX distribution (e.g., MacTeX, MiKTeX).
The project uses a custom template (`article` instead of `standalone`) to avoid missing-package errors.
If LaTeX or `dvisvgm` is not in PATH, equations fall back to Unicode text.

To enable LaTeX:
```bash
export PATH="/usr/local/texlive/2026basic/bin/universal-darwin:$PATH"
brew install dvisvgm   # or: tlmgr install dvisvgm (if using TeX Live)
```

**If LaTeX fails** (e.g. "latex failed but did not produce a log file", "I can't write on file latex.log", mktexfmt errors): TeX Live "basic" can be incomplete. Force Unicode fallback:
```bash
export MANIM_NO_LATEX=1
```

**MacTeX + Homebrew dvisvgm:** If `which dvisvgm` shows Homebrew's path, it needs TEXMFCNF/TEXMF to find MacTeX's files. Use the helper script (it sets these automatically):
```bash
brew install dvisvgm   # if you uninstalled it
./run_with_latex.sh manim -pql sunflower_proof.py FactorialArises
```

**MacTeX without dvisvgm:** If `dvisvgm` is not found after installing MacTeX, `/Library/TeX/texbin` may not exist yet — try restarting your terminal or computer. Or install dvisvgm from Homebrew and use the script above.

## Running the Animation

### Render individual scenes (low quality, fast preview)

```bash
# Examples (replace scene name as needed)
manim -pql sunflower_proof.py SunflowerDefinition
manim -pql sunflower_proof.py Pigeonhole
manim -pql sunflower_proof.py Spreadness
manim -pql sunflower_proof.py ReferencesPanel
```

### Render all scenes at once (low quality)

```bash
manim -pql sunflower_proof.py \
  SunflowerDefinition SunflowerConjecture GreedyAlgorithm RecursionSetup \
  Pigeonhole FactorialArises BaseCase ProofOverview Spreadness ReferencesPanel
```

### Full high-quality video (recommended)

```bash
# Renders + concatenates. Default is qh (1080p60).
python render_full_video.py --quality qh
```

Output: `media/videos/sunflower_proof/1080p60/sunflower_full.mp4`

### Quality flags

- `-ql` = low quality (480p, 15fps) — fast preview
- `-qm` = medium quality (720p, 30fps)
- `-qh` = high quality (1080p, 60fps)
- `-qk` = 4K

### Combine into one video

After rendering all scenes, combine the MP4s with ffmpeg:

```bash
# Renders go to media/videos/sunflower_proof/720p30/
# Concatenate (create concat.txt listing all files, then):
ffmpeg -f concat -safe 0 -i concat.txt -c copy sunflower_full.mp4
```

## Scene order (for full video)

1. **SunflowerDefinition** — Visual definition of r-sunflowers (petals + core)
2. **SunflowerConjecture** — Erdős-Rado statement + context
3. **GreedyAlgorithm** — Greedy disjoint construction
4. **RecursionSetup** — Set up the recursive step
5. **Pigeonhole** — Why a popular element exists + add-back logic
6. **FactorialArises** — Where the `k!` cost comes from
7. **BaseCase** — Base case for the recursion
8. **ProofOverview** — High-level proof steps
9. **Spreadness** — Spreadness / main lemma cases
10. **ReferencesPanel** — TCS-style citations
