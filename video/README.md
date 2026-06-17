# TIKE — Paper Explanation Video

An ~8-minute narrated explainer for the paper **"Efficient KL Divergence
Estimation via Truncated Top-K Integration for Large Language Models"**
(TIKE: Top-k Importance-weighted KL Estimator).

Built with [Manim Community](https://www.manim.community/) +
[Manim Voiceover](https://voiceover.manim.community/). Slides and narration
are in English; the voice track is generated offline-of-record via gTTS.

## Contents

| File | Purpose |
|------|---------|
| `tike_video.py` | All 11 scenes (`S01_Title` … `S10_Conclusion`). |
| `render.sh` | Renders every scene and concatenates to `TIKE_explained.mp4`. |
| `assets/` | Figures lifted from the paper's LaTeX project. |

## Storyboard

1. **Title** — what TIKE is and a roadmap.
2. **Why a KL penalty?** — GRPO tug-of-war; KL as an elastic tether.
3. **The problem** — exact KL sums over the full vocabulary → ~37 GB.
4. **Single-token estimators** — Schulman's k₁/k₂/k₃ and the bias–variance trap.
5. **Insight 1 — Zipfian structure** — top-k captures the mass; O(|V|)→O(k).
6. **Insight 2 — off-policy correction** — the importance-sampling weight.
7. **The TIKE estimator** — deterministic partial KL + the GRPO objective.
8. **Pipeline at a glance** — the full framework figure.
9. **Why it works** — E[rᴵˢ]=1, unbiased top-k recovery, Rao–Blackwell variance bound.
10. **Experiments** — Qwen2.5 results, Minerva curve, variance study, cost.
11. **Takeaways** — three pillars + code link.

## Build

Dependencies (Linux): `ffmpeg`, `sox`, `espeak-ng`, a TeX distribution with
`dvisvgm` (`texlive-latex-extra`, `texlive-science`), plus the Python packages
in a virtualenv:

```bash
python3 -m venv .venv && . .venv/bin/activate
pip install manim "manim-voiceover[gtts]"
```

Render the whole video (1080p30):

```bash
cd video
./render.sh            # -qh (1080p);  use -ql for a fast preview
```

Output: `video/TIKE_explained.mp4` (~8:00). gTTS audio is cached under
`media/voiceovers/`, so re-renders reuse the narration without re-fetching.

> Note: gTTS requires network access on the first render. To run fully
> offline, swap `GTTSService` for `manim_voiceover.services.pyttsx3` (espeak-ng)
> in `tike_video.py`.
