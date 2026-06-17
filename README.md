# acl_video

An ~8-minute narrated **Manim** explainer video for the paper:

> **Efficient KL Divergence Estimation via Truncated Top-K Integration for
> Large Language Models** — TIKE (Top-k Importance-weighted KL Estimator).

The video walks through the motivation (KL regularization in GRPO), the memory
problem with exact KL, Schulman's single-token estimators, the two insights
behind TIKE (Zipfian truncation + importance-sampling correction), the
estimator and its theory (unbiased top-k recovery, Rao–Blackwell variance
bound), and the experimental results.

- **Source & build instructions:** [`video/`](video/) — see
  [`video/README.md`](video/README.md).
- **Rendered video:** `video/TIKE_explained.mp4` (1080p, ~8:00).
- **Tooling:** [Manim Community](https://www.manim.community/) +
  [Manim Voiceover](https://voiceover.manim.community/) (gTTS narration,
  English slides + narration).

```bash
python3 -m venv .venv && . .venv/bin/activate
pip install manim "manim-voiceover[gtts]"
cd video && ./render.sh        # → video/TIKE_explained.mp4
```
