"""
TIKE — paper explanation video (Manim + Manim Voiceover).

Paper: "Efficient KL Divergence Estimation via Truncated Top-K Integration
for Large Language Models" (TIKE: Top-k Importance-weighted KL Estimator).

The video is split into 10 self-contained scenes. Each scene is a
VoiceoverScene that narrates its slides in English via gTTS. Scenes are
rendered separately and concatenated by render.sh into a single ~8 min video.
"""

from pathlib import Path

from manim import *
from manim_voiceover import VoiceoverScene
from manim_voiceover.services.gtts import GTTSService

# ----------------------------------------------------------------------------
# Theme
# ----------------------------------------------------------------------------
BG = "#0E1116"      # slate background
FG = "#F4F7FA"      # primary text
MUTED = "#9AA7B4"   # secondary text
GREEN = "#3DD68C"   # TIKE / good
RED = "#FF6B6B"     # problem / high variance
BLUE = "#5AA9FF"    # reference / structure
GOLD = "#FFC857"    # highlight
PURPLE = "#B68CFF"  # exact / RB

config.background_color = BG

ASSET = Path(__file__).resolve().parent / "assets"

# A LaTeX template that loads amsmath/amssymb (available in our TeX install).
TEX = TexTemplate()
TEX.add_to_preamble(r"\usepackage{amsmath}\usepackage{amssymb}")


class Slide(VoiceoverScene):
    """Base slide scene with shared helpers and a common look."""

    def setup_voice(self):
        self.set_speech_service(GTTSService(lang="en"))

    # -- titles ---------------------------------------------------------------
    def title_bar(self, text, color=BLUE):
        t = Text(text, font_size=38, color=FG, weight=BOLD)
        t.to_edge(UP, buff=0.5)
        line = Line(LEFT, RIGHT, color=color, stroke_width=4)
        line.set_width(config.frame_width - 2.0)   # centered, within margins
        line.next_to(t, DOWN, buff=0.18)
        line.move_to([0, line.get_y(), 0])         # keep header centered at x=0
        return VGroup(t, line)

    @staticmethod
    def fit(mob, max_w=12.6):
        """Scale a mobject down if it is wider than the usable slide width."""
        if mob.width > max_w:
            mob.scale_to_fit_width(max_w)
        return mob

    def kicker(self, text, color=GREEN):
        return Text(text, font_size=22, color=color, weight=BOLD)

    # -- framed paper figure on a white card ---------------------------------
    def framed_image(self, filename, width=8.0):
        img = ImageMobject(str(ASSET / filename))
        img.width = width
        card = RoundedRectangle(
            corner_radius=0.12,
            width=img.width + 0.3,
            height=img.height + 0.3,
            fill_color=WHITE, fill_opacity=1, stroke_color=BLUE, stroke_width=2,
        )
        card.move_to(img)
        return Group(card, img)

    def m(self, *args, **kwargs):
        kwargs.setdefault("tex_template", TEX)
        return MathTex(*args, **kwargs)


# ----------------------------------------------------------------------------
# 01 — Title
# ----------------------------------------------------------------------------
class S01_Title(Slide):
    def construct(self):
        self.setup_voice()

        tike = Text("TIKE", font_size=120, color=GREEN, weight=BOLD)
        sub = Text("Top-k Importance-weighted KL Estimator",
                   font_size=34, color=FG)
        sub.next_to(tike, DOWN, buff=0.35)
        group = VGroup(tike, sub).move_to(ORIGIN + UP * 0.6)

        paper = Text(
            "Efficient KL Divergence Estimation via Truncated\n"
            "Top-K Integration for Large Language Models",
            font_size=26, color=MUTED, line_spacing=0.8,
        ).next_to(group, DOWN, buff=0.8)

        authors = Text("Wang, Jin, Wang, Li, Yin, Qiu  ·  Fudan University",
                       font_size=20, color=MUTED).next_to(paper, DOWN, buff=0.35)

        with self.voiceover(text=(
            "Welcome. In this video we explore TIKE, the Top-k "
            "Importance-weighted KL Estimator. This work tackles a key "
            "bottleneck in reinforcement learning for reasoning models: how "
            "to regularize training with the KL divergence, without running "
            "out of memory. We will walk through the problem, the two key "
            "insights behind the method, the estimator itself, why it works in "
            "theory, and the experimental results."
        )) as tr:
            self.play(Write(tike), run_time=1.4)
            self.play(FadeIn(sub, shift=UP * 0.2), run_time=1.0)
            self.play(FadeIn(paper, shift=UP * 0.2), run_time=1.2)
            self.play(FadeIn(authors), run_time=0.8)
        self.wait(0.4)
        self.play(FadeOut(VGroup(group, paper, authors)), run_time=0.6)


# ----------------------------------------------------------------------------
# 02 — Why KL regularization matters
# ----------------------------------------------------------------------------
class S02_Why(Slide):
    def construct(self):
        self.setup_voice()
        header = self.title_bar("Why a KL Penalty?")
        self.add(header)

        fig = self.framed_image("tug_of_war.png", width=8.2)
        fig.next_to(header, DOWN, buff=0.5).shift(DOWN * 0.1)

        caption = Text(
            "GRPO is a tug-of-war: reward pulls the policy toward a peak,\n"
            "the KL penalty tethers it to the reference policy.",
            font_size=24, color=MUTED, line_spacing=0.8,
        ).next_to(fig, DOWN, buff=0.3)

        with self.voiceover(text=(
            "Modern reasoning models are trained with reinforcement learning "
            "from verifiable rewards, using algorithms like GRPO. But rewards "
            "are sparse: the model often gets a signal only at the very end "
            "of a long reasoning chain."
        )):
            self.play(FadeIn(fig, shift=UP * 0.2), run_time=1.5)

        with self.voiceover(text=(
            "To stay stable, training relies on a KL divergence penalty. It "
            "measures how far the current policy has drifted from a fixed "
            "reference policy. Think of it as an elastic tether: it lets the "
            "model move toward high reward, but pulls it back if it strays too "
            "far and risks collapse."
        )):
            self.play(FadeIn(caption, shift=UP * 0.2), run_time=1.2)
        self.wait(0.4)
        self.play(FadeOut(Group(fig, caption)), run_time=0.5)


# ----------------------------------------------------------------------------
# 03 — The exact KL and its prohibitive cost
# ----------------------------------------------------------------------------
class S03_Problem(Slide):
    def construct(self):
        self.setup_voice()
        header = self.title_bar("The Problem: Exact KL is Expensive", color=RED)
        self.add(header)

        eq = self.m(
            r"D_{\mathrm{KL}}\big(\pi_\theta \,\|\, \pi_{\mathrm{ref}}\big)",
            r"=", r"\sum_{v \in \mathcal{V}}",
            r"\pi_\theta(v)\,\log\frac{\pi_\theta(v)}{\pi_{\mathrm{ref}}(v)}",
        ).scale(1.15)
        eq.next_to(header, DOWN, buff=0.7)
        eq.set_color(FG)
        eq[2].set_color(RED)

        brace = Brace(eq[2], DOWN, color=RED)
        blabel = brace.get_text("sum over the FULL vocabulary").set_color(RED)
        blabel.scale(0.7)

        with self.voiceover(text=(
            "So why not just compute the KL exactly? The exact KL divergence "
            "sums over the entire vocabulary, at every single token position."
        )):
            self.play(Write(eq), run_time=2.0)
            self.play(GrowFromCenter(brace), FadeIn(blabel), run_time=1.0)

        # memory blow-up
        stats = VGroup(
            Text("Qwen2.5  ·  |V| = 151,643 tokens", font_size=26, color=FG),
            Text("batch 32 × seq 2048  →  ~9.9 ×10⁹ probabilities",
                 font_size=26, color=MUTED),
        ).arrange(DOWN, aligned_edge=LEFT, buff=0.25)
        stats.next_to(VGroup(eq, blabel), DOWN, buff=0.6)

        mem = VGroup(
            Text("37 GB", font_size=64, color=RED, weight=BOLD),
            Text("just for the KL tensor (FP32)", font_size=24, color=MUTED),
        ).arrange(DOWN, buff=0.15)
        mem.next_to(stats, DOWN, buff=0.45)

        with self.voiceover(text=(
            "For modern models the vocabulary exceeds one hundred thousand "
            "tokens. Take Qwen-2.5: with a batch of 32 and sequences of 2048 "
            "tokens, storing the full probability tensor costs about "
            "thirty-seven gigabytes. That often exceeds the memory left during "
            "training. So in practice, people approximate the KL using only the "
            "single token that was actually sampled."
        )):
            self.play(FadeIn(stats, shift=UP * 0.2), run_time=1.5)
            self.play(FadeIn(mem, scale=1.1), run_time=1.2)
            self.play(Flash(mem[0], color=RED, line_length=0.4), run_time=0.8)
        self.wait(0.4)
        self.play(FadeOut(Group(eq, brace, blabel, stats, mem)), run_time=0.5)


# ----------------------------------------------------------------------------
# 04 — Schulman's single-token estimators
# ----------------------------------------------------------------------------
class S04_Estimators(Slide):
    def construct(self):
        self.setup_voice()
        header = self.title_bar("Single-Token Estimators (Schulman)")
        self.add(header)

        ratio = self.m(r"r=\frac{\pi_{\mathrm{ref}}(o_t)}{\pi_\theta(o_t)}").scale(0.8)
        ratio.next_to(header, DOWN, buff=0.35).set_color(MUTED)

        def card(title, formula, pro, con, accent):
            box = RoundedRectangle(corner_radius=0.15, width=3.9, height=3.4,
                                   stroke_color=accent, stroke_width=2,
                                   fill_color="#161B22", fill_opacity=1)
            name = Text(title, font_size=30, color=accent, weight=BOLD)
            f = self.m(formula).scale(0.85).set_color(FG)
            p = Text(pro, font_size=19, color=GREEN)
            c = Text(con, font_size=19, color=RED)
            body = VGroup(name, f, p, c).arrange(DOWN, buff=0.35)
            body.move_to(box)
            return VGroup(box, body)

        k1 = card("k₁", r"-\log r", "✓ unbiased", "✗ high variance", RED)
        k2 = card("k₂", r"\tfrac{1}{2}(\log r)^2",
                  "✓ lower variance", "✗ biased", GOLD)
        k3 = card("k₃", r"r-1-\log r",
                  "✓ non-negative", "✗ biased gradients", BLUE)
        cards = VGroup(k1, k2, k3).arrange(RIGHT, buff=0.4)
        cards.next_to(ratio, DOWN, buff=0.45)

        with self.voiceover(text=(
            "The standard single-token estimators come from Schulman, written "
            "in terms of the probability ratio r."
        )):
            self.play(Write(ratio), run_time=1.5)

        with self.voiceover(text=(
            "The k-one estimator is the negative log-ratio. It is unbiased, but "
            "suffers from extremely high variance, producing noisy, unstable "
            "gradients."
        )):
            self.play(FadeIn(k1, shift=UP * 0.2), run_time=1.2)

        with self.voiceover(text=(
            "The k-two estimator squares the log-ratio to reduce variance, but "
            "it is biased, and only valid when the policy stays close to the "
            "reference."
        )):
            self.play(FadeIn(k2, shift=UP * 0.2), run_time=1.2)

        with self.voiceover(text=(
            "The k-three estimator adds a control variate to stay non-negative. "
            "Yet plugged directly into the GRPO loss it yields biased gradients "
            "that can cause policy collapse. Every single-token estimator forces "
            "a painful trade-off between variance and bias."
        )):
            self.play(FadeIn(k3, shift=UP * 0.2), run_time=1.2)
            self.play(Indicate(VGroup(k1[1][3], k2[1][3], k3[1][3]), color=RED),
                      run_time=1.2)
        self.wait(0.3)
        self.play(FadeOut(Group(ratio, cards)), run_time=0.5)


# ----------------------------------------------------------------------------
# 05 — Insight 1: Zipfian truncation
# ----------------------------------------------------------------------------
class S05_Zipf(Slide):
    def construct(self):
        self.setup_voice()
        header = self.title_bar("Insight 1 — Zipfian Structure", color=GREEN)
        self.add(header)

        kick = self.kicker("Probability mass concentrates in a few top tokens")
        kick.next_to(header, DOWN, buff=0.3)

        fig = self.framed_image("zipfian.png", width=4.6)
        fig.next_to(kick, DOWN, buff=0.4).to_edge(LEFT, buff=0.8)

        eq = self.m(
            r"\sum_{v \in \mathcal{S}^k_t} \pi_\theta(v) \approx 1 - \delta_t^k",
        ).scale(0.95).set_color(FG)
        mem = self.m(
            r"\mathcal{O}(|\mathcal{V}|) \;\longrightarrow\; \mathcal{O}(k)",
        ).scale(0.95)
        mem[0][:5].set_color(RED)
        mem[0][-2:].set_color(GREEN)
        save = Text("> 99.9% memory reduction", font_size=30,
                    color=GREEN, weight=BOLD)
        note = Text("(e.g. k = 16:  37 GB → 4 MB)", font_size=22, color=MUTED)
        right = VGroup(eq, mem, save, note).arrange(DOWN, buff=0.5)
        right.next_to(fig, RIGHT, buff=0.7)

        with self.voiceover(text=(
            "TIKE is built on two insights. The first is the Zipfian structure "
            "of language. At each step, the probability mass is overwhelmingly "
            "concentrated in a handful of top tokens."
        )):
            self.play(FadeIn(fig, shift=RIGHT * 0.2), run_time=1.5)

        with self.voiceover(text=(
            "Empirically, the cumulative mass of just the top sixteen tokens "
            "stays remarkably close to one, even when the single best token's "
            "probability drops at hard reasoning branch points."
        )):
            self.play(Write(eq), run_time=1.6)

        with self.voiceover(text=(
            "So we can safely truncate the sum to the top-k tokens. This slashes "
            "memory from order vocabulary-size to order-k: a reduction of more "
            "than ninety-nine point nine percent, while still capturing nearly "
            "all of the mass."
        )):
            self.play(Write(mem), run_time=1.4)
            self.play(FadeIn(save, scale=1.1), FadeIn(note), run_time=1.0)
        self.wait(0.3)
        self.play(FadeOut(Group(fig, kick, right)), run_time=0.5)


# ----------------------------------------------------------------------------
# 06 — Insight 2: Importance sampling
# ----------------------------------------------------------------------------
class S06_IS(Slide):
    def construct(self):
        self.setup_voice()
        header = self.title_bar("Insight 2 — Off-Policy Correction", color=GREEN)
        self.add(header)

        old = VGroup(
            self.m(r"\pi_{\mathrm{old}}").scale(1.1).set_color(GOLD),
            Text("rollout policy", font_size=20, color=MUTED),
        ).arrange(DOWN, buff=0.2)
        cur = VGroup(
            self.m(r"\pi_\theta").scale(1.1).set_color(GREEN),
            Text("current policy", font_size=20, color=MUTED),
        ).arrange(DOWN, buff=0.2)
        old.shift(LEFT * 3.5 + UP * 0.4)
        cur.shift(RIGHT * 3.5 + UP * 0.4)
        arrow = Arrow(old.get_right(), cur.get_left(), color=BLUE, buff=0.4)
        arlbl = Text("trajectories reused → distribution shift",
                     font_size=20, color=MUTED).next_to(arrow, UP, buff=0.15)

        is_eq = self.m(
            r"r^{\mathrm{IS}}_t = \frac{\pi_\theta(o_t\mid q,o_{<t})}"
            r"{\pi_{\mathrm{old}}(o_t\mid q,o_{<t})}",
        ).scale(1.05).set_color(FG)
        is_eq.next_to(arrow, DOWN, buff=1.0)
        box = SurroundingRectangle(is_eq, color=GREEN, buff=0.3, corner_radius=0.1)
        tag = Text("importance-sampling weight", font_size=22, color=GREEN)
        tag.next_to(box, DOWN, buff=0.25)

        with self.voiceover(text=(
            "The second insight addresses the off-policy nature of training. "
            "Trajectories are generated by an old rollout policy, then reused "
            "to update the current policy."
        )):
            self.play(FadeIn(old), FadeIn(cur), run_time=1.0)
            self.play(GrowArrow(arrow), FadeIn(arlbl), run_time=1.2)

        with self.voiceover(text=(
            "To correct this distribution shift, following recent DeepSeek "
            "findings, TIKE applies an importance-sampling weight: the ratio of "
            "the current to the old policy probability for the sampled token. "
            "This keeps the estimate correct with respect to the policy we are "
            "actually optimizing."
        )):
            self.play(Write(is_eq), run_time=1.8)
            self.play(Create(box), FadeIn(tag), run_time=1.0)
        self.wait(0.3)
        self.play(FadeOut(VGroup(old, cur, arrow, arlbl, is_eq, box, tag)),
                  run_time=0.5)


# ----------------------------------------------------------------------------
# 07 — The TIKE estimator + GRPO objective
# ----------------------------------------------------------------------------
class S07_Method(Slide):
    def construct(self):
        self.setup_voice()
        header = self.title_bar("The TIKE Estimator", color=GREEN)
        self.add(header)

        topk = self.m(
            r"D_t^{\mathrm{TopK}}",
            r"=",
            r"r^{\mathrm{IS}}_t",
            r"\sum_{v \in \mathcal{S}^k_t}",
            r"\pi_\theta(v)\,\log\frac{\pi_\theta(v)}{\pi_{\mathrm{ref}}(v)}",
        ).scale(1.0).set_color(FG)
        self.fit(topk, 12.6)
        topk.next_to(header, DOWN, buff=0.7)
        topk[2].set_color(GOLD)      # IS weight
        topk[3].set_color(GREEN)     # top-k sum

        tags = VGroup(
            Text("off-policy correction", font_size=20, color=GOLD),
            Text("deterministic top-k sum", font_size=20, color=GREEN),
        ).arrange(RIGHT, buff=1.6)
        tags.next_to(topk, DOWN, buff=0.5)
        a1 = Arrow(tags[0].get_top(), topk[2].get_bottom(), color=GOLD,
                   buff=0.1, stroke_width=3)
        a2 = Arrow(tags[1].get_top(), topk[3].get_bottom(), color=GREEN,
                   buff=0.1, stroke_width=3)

        with self.voiceover(text=(
            "Putting it together, TIKE computes a deterministic partial KL: it "
            "sums the KL contributions over only the top-k tokens of both the "
            "current and reference distributions, then scales by the importance "
            "weight."
        )):
            self.play(Write(topk), run_time=2.2)
            self.play(FadeIn(tags), GrowArrow(a1), GrowArrow(a2), run_time=1.2)

        self.play(FadeOut(VGroup(tags, a1, a2)),
                  topk.animate.scale(0.8).next_to(header, DOWN, buff=0.4),
                  run_time=0.8)

        obj = self.m(
            r"\mathcal{J}_{\mathrm{TIKE}} = "
            r"\mathbb{E}\!\left[\frac{1}{G}\sum_{i}\frac{1}{|o_i|}\sum_{t}"
            r"\Big(A_{i,t}^{\min} - \beta\, D_t^{\mathrm{TopK}}\Big)\right]",
        ).scale(0.82).set_color(FG)
        self.fit(obj, 12.6)
        obj.next_to(topk, DOWN, buff=0.7)
        kl_box = SurroundingRectangle(obj[0][-9:], color=GREEN, buff=0.06)

        props = VGroup(
            Text("Memory-efficient", font_size=22, color=GREEN),
            Text("Low-variance", font_size=22, color=GREEN),
            Text("Off-policy corrected", font_size=22, color=GREEN),
        ).arrange(RIGHT, buff=0.7)
        props.next_to(obj, DOWN, buff=0.7)

        with self.voiceover(text=(
            "This estimate is then dropped into the GRPO objective as the "
            "per-token KL penalty, controlled by the coefficient beta, alongside "
            "the clipped policy-gradient term."
        )):
            self.play(Write(obj), run_time=2.2)
            self.play(Create(kl_box), run_time=0.8)

        with self.voiceover(text=(
            "The result is an estimator that is memory-efficient through "
            "truncation, low-variance through deterministic summation, and "
            "corrected for off-policy drift."
        )):
            self.play(FadeIn(props, shift=UP * 0.2), run_time=1.2)
        self.wait(0.3)
        self.play(FadeOut(Group(topk, obj, kl_box, props)), run_time=0.5)


# ----------------------------------------------------------------------------
# 07b — Framework overview (the full pipeline figure)
# ----------------------------------------------------------------------------
class S07b_Framework(Slide):
    def construct(self):
        self.setup_voice()
        header = self.title_bar("The TIKE Pipeline at a Glance", color=GREEN)
        self.add(header)

        fig = self.framed_image("kl_topk.png", width=7.3)
        fig.next_to(header, DOWN, buff=0.35)

        with self.voiceover(text=(
            "Here is the full TIKE pipeline at a glance. At each token position, "
            "we take the top-k slice of the vocabulary from both the current "
            "policy and the reference policy, and combine them through the "
            "importance weight to produce a single low-variance KL estimate."
        )):
            self.play(FadeIn(fig, shift=UP * 0.2), run_time=1.8)

        with self.voiceover(text=(
            "The panel on the lower right captures the whole story. The Monte "
            "Carlo estimator is memory-cheap but high-variance. The "
            "Rao-Blackwellized estimator is exact, but prohibitively "
            "memory-intensive. TIKE sits in the sweet spot: negligible variance "
            "and bias, at high memory efficiency."
        )):
            self.play(fig.animate.scale(1.02), run_time=0.6)
            self.play(fig.animate.scale(1/1.02), run_time=0.6)
        self.wait(0.4)
        self.play(FadeOut(fig), run_time=0.5)


# ----------------------------------------------------------------------------
# 08 — Theory: unbiasedness + Rao-Blackwell
# ----------------------------------------------------------------------------
class S08_Theory(Slide):
    def construct(self):
        self.setup_voice()
        header = self.title_bar("Why It Works", color=PURPLE)
        self.add(header)

        e1 = self.m(
            r"\mathbb{E}_{o_t\sim\pi_{\mathrm{old}}}\big[r^{\mathrm{IS}}_t\,\big|\,h_t\big] = 1",
        ).scale(0.95).set_color(FG)
        e2 = self.m(
            r"\mathbb{E}\big[D_t^{\mathrm{TopK}}\,\big|\,h_t\big] = D^{k}_{\mathrm{KL}}(h_t)",
        ).scale(0.95).set_color(GREEN)
        unbiased = VGroup(e1, e2).arrange(DOWN, buff=0.5)
        unbiased.next_to(header, DOWN, buff=0.7)
        lbl1 = Text("→ exactly recovers the top-k KL at each history",
                    font_size=22, color=MUTED).next_to(unbiased, DOWN, buff=0.4)

        with self.voiceover(text=(
            "Why does this work in theory? For a fixed history, the top-k sum is "
            "deterministic, and the expected importance weight equals one. So in "
            "expectation, TIKE exactly recovers the top-k components of the true "
            "KL at that history."
        )):
            self.play(Write(e1), run_time=1.6)
            self.play(Write(e2), run_time=1.6)
            self.play(FadeIn(lbl1), run_time=0.8)

        self.play(VGroup(unbiased, lbl1).animate.scale(0.85).next_to(header, DOWN, buff=0.4),
                  run_time=0.6)

        rb = self.m(
            r"\mathrm{Var}\big(D_t^{\mathrm{TopK}}\big)",
            r"\;\le\;",
            r"\mathrm{Var}\big(D_t^{\mathrm{MC\text{-}TopK}}\big)",
        ).scale(0.95)
        rb[0].set_color(GREEN)
        rb[2].set_color(RED)
        rb.next_to(lbl1, DOWN, buff=0.7)
        lbl2 = Text(
            "Rao–Blackwellization: analytic head removes high-variance\n"
            "\"tail-hit\" noise  →  variance can only go down",
            font_size=22, color=MUTED, line_spacing=0.8,
        ).next_to(rb, DOWN, buff=0.4)

        with self.voiceover(text=(
            "Moreover, TIKE is effectively a Rao-Blackwellization of a "
            "single-sample estimator. By analytically summing the head of the "
            "distribution, it removes the high-variance tail-hit noise entirely. "
            "The law of total variance guarantees that its variance can only be "
            "lower."
        )):
            self.play(Write(rb), run_time=2.0)
            self.play(FadeIn(lbl2), run_time=1.0)
        self.wait(0.3)
        self.play(FadeOut(Group(unbiased, lbl1, rb, lbl2)), run_time=0.5)


# ----------------------------------------------------------------------------
# 09 — Experiments
# ----------------------------------------------------------------------------
class S09_Experiments(Slide):
    def construct(self):
        self.setup_voice()
        header = self.title_bar("Experiments", color=GOLD)
        self.add(header)

        setup = Text(
            "Qwen2.5-1.5B / 7B  ·  GRPO on DAPO-Math-17k  ·  "
            "AIME · MATH500 · Minerva",
            font_size=22, color=MUTED,
        )
        self.fit(setup, 12.8)
        setup.next_to(header, DOWN, buff=0.3)

        # Compact results table (AIME24, 7B, Pass@32)
        table = Table(
            [["Base", "13.3"],
             ["k1", "28.7"],
             ["k2", "26.5"],
             ["k3", "29.2"],
             ["TIKE", "30.0"]],
            col_labels=[Text("Method"), Text("AIME24 Pass@32")],
            include_outer_lines=False,
            line_config={"stroke_width": 1, "color": MUTED},
        ).scale(0.5)
        table.get_entries().set_color(FG)
        table.get_col_labels().set_color(BLUE)
        # Highlight TIKE row
        table.add_highlighted_cell((6, 1), color=GREEN, fill_opacity=0.18)
        table.add_highlighted_cell((6, 2), color=GREEN, fill_opacity=0.18)
        table.next_to(setup, DOWN, buff=0.45).to_edge(LEFT, buff=1.0)

        gain = Text("+16.7", font_size=44, color=GREEN, weight=BOLD)
        gainlbl = Text("over base", font_size=20, color=MUTED)
        gaingrp = VGroup(gain, gainlbl).arrange(DOWN, buff=0.1)
        gaingrp.next_to(table, RIGHT, buff=1.2)

        with self.voiceover(text=(
            "Empirically, the authors train Qwen-2.5 models, 1.5B and 7B, with "
            "GRPO on math reasoning benchmarks: AIME, MATH-500, and Minerva."
        )):
            self.play(FadeIn(setup), run_time=1.0)
            self.play(FadeIn(table, shift=UP * 0.2), run_time=1.6)

        with self.voiceover(text=(
            "Across the board, TIKE outperforms the k-one, k-two, and k-three "
            "baselines. On AIME-24 with the 7B model, it lifts Pass-at-32 by "
            "nearly seventeen points over the base model."
        )):
            self.play(FadeIn(gaingrp, scale=1.1), run_time=1.0)
            self.play(Indicate(VGroup(table.get_rows()[5]), color=GREEN),
                      run_time=1.0)

        self.play(FadeOut(Group(setup, table, gaingrp)), run_time=0.5)

        # Minerva learning curve
        curve = self.framed_image("val_minerva_acc.png", width=6.6)
        curve.next_to(header, DOWN, buff=0.5)
        curvecap = Text(
            "Minerva validation accuracy — \"topk\" (k=16) rises faster\n"
            "and stays above the stochastic baselines.",
            font_size=22, color=MUTED, line_spacing=0.8,
        ).next_to(curve, DOWN, buff=0.3)

        with self.voiceover(text=(
            "Looking at the training dynamics on the Minerva validation set, the "
            "top-k curve, in purple, rises faster and stays consistently above "
            "the k-one, k-two, and k-three baselines throughout the entire run, "
            "reflecting a more reliable regularization signal."
        )):
            self.play(FadeIn(curve, shift=UP * 0.2), run_time=1.5)
            self.play(FadeIn(curvecap), run_time=1.0)
        self.play(FadeOut(Group(curve, curvecap)), run_time=0.5)

        # Variance analysis figure
        var = self.framed_image("std_mean.png", width=10.5)
        var.next_to(header, DOWN, buff=0.5)
        vcap = Text(
            "TIKE (red) tracks the exact Rao–Blackwellized estimator (purple)\n"
            "with a consistently narrow variance band.",
            font_size=22, color=MUTED, line_spacing=0.8,
        ).next_to(var, DOWN, buff=0.3)

        with self.voiceover(text=(
            "A bootstrap variance study is especially telling. TIKE tracks the "
            "exact Rao-Blackwellized estimator almost perfectly, with a "
            "consistently narrow variance band, while k-one and k-three drift "
            "and fluctuate, especially at small sample sizes."
        )):
            self.play(FadeIn(var, shift=UP * 0.2), run_time=1.5)
            self.play(FadeIn(vcap), run_time=1.0)

        self.play(FadeOut(Group(var, vcap)), run_time=0.5)

        # Cost
        cost = self.framed_image("cost_profile.png", width=7.5)
        cost.next_to(header, DOWN, buff=0.5)
        ccap = VGroup(
            Text("At k = 16:  +6.9% step time,  +0.1% memory",
                 font_size=24, color=GREEN),
            Text("Full-vocabulary integration: > 1000 GB",
                 font_size=24, color=RED),
        ).arrange(DOWN, buff=0.2).next_to(cost, DOWN, buff=0.3)

        with self.voiceover(text=(
            "And the cost is tiny. At k equals sixteen, step time grows just "
            "about seven percent and memory by a tenth of a percent, whereas "
            "full integration would need over a thousand gigabytes."
        )):
            self.play(FadeIn(cost, shift=UP * 0.2), run_time=1.5)
            self.play(FadeIn(ccap), run_time=1.0)
        self.wait(0.3)
        self.play(FadeOut(Group(cost, ccap)), run_time=0.5)


# ----------------------------------------------------------------------------
# 10 — Conclusion
# ----------------------------------------------------------------------------
class S10_Conclusion(Slide):
    def construct(self):
        self.setup_voice()
        header = self.title_bar("Takeaways", color=GREEN)
        self.add(header)

        def pillar(title, sub, color):
            box = RoundedRectangle(corner_radius=0.15, width=3.7, height=2.4,
                                   stroke_color=color, stroke_width=2,
                                   fill_color="#161B22", fill_opacity=1)
            t = Text(title, font_size=26, color=color, weight=BOLD)
            s = Text(sub, font_size=18, color=MUTED, line_spacing=0.8)
            VGroup(t, s).arrange(DOWN, buff=0.3).move_to(box)
            return VGroup(box, t, s)

        p1 = pillar("Memory-Efficient", "O(k) instead\nof O(|V|)", GREEN)
        p2 = pillar("Low-Variance", "near-zero,\ntracks exact KL", BLUE)
        p3 = pillar("Near-Unbiased", "off-policy\ncorrected", GOLD)
        pillars = VGroup(p1, p2, p3).arrange(RIGHT, buff=0.5)
        pillars.next_to(header, DOWN, buff=0.8)

        with self.voiceover(text=(
            "To summarize: TIKE delivers the best of both worlds. It achieves the "
            "near-zero variance of exact integration, at a fraction of the memory "
            "cost, while staying corrected for off-policy drift."
        )):
            self.play(FadeIn(p1, shift=UP * 0.2), run_time=0.8)
            self.play(FadeIn(p2, shift=UP * 0.2), run_time=0.8)
            self.play(FadeIn(p3, shift=UP * 0.2), run_time=0.8)

        code = Text("Code:  github.com/jinluo12345/TIKE",
                    font_size=26, color=BLUE)
        thanks = Text("Thanks for watching!", font_size=34, color=FG, weight=BOLD)
        bottom = VGroup(thanks, code).arrange(DOWN, buff=0.3)
        bottom.next_to(pillars, DOWN, buff=0.8)

        with self.voiceover(text=(
            "By focusing on the dominant probability mass and correcting for "
            "off-policy drift, TIKE provides a stable, principled KL signal for "
            "scaling reinforcement learning to ever more capable reasoning "
            "models. The main caveat is that it relies on the Zipfian "
            "assumption, so very high-entropy tasks, such as open-ended "
            "generation, may call for a larger k. Thanks for watching."
        )):
            self.play(FadeIn(thanks, scale=1.1), run_time=1.0)
            self.play(FadeIn(code), run_time=1.0)
        self.wait(0.6)
        self.play(FadeOut(Group(pillars, bottom)), run_time=0.8)
