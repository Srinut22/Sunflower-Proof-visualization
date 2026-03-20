from manim import *
import numpy as np

# ── LaTeX template (avoids standalone.cls — use article for minimal TeX) ────────
# Requires: latex + dvisvgm in PATH (e.g. export PATH="/usr/local/texlive/.../bin:$PATH")
# On Mac: brew install dvisvgm if missing. Full MacTeX includes both.
MATH_TEMPLATE = TexTemplate()
MATH_TEMPLATE.documentclass = r"\documentclass[preview]{article}"
MATH_TEMPLATE.add_to_preamble(r"\usepackage{amsmath}")
MATH_TEMPLATE.add_to_preamble(r"\usepackage{amssymb}")

_USE_LATEX = None  # Lazy: try once, cache result

def _latex_available():
    global _USE_LATEX
    # Force Text fallback if LaTeX is broken (e.g. TeX Live basic, mktexfmt fails)
    if __import__("os").environ.get("MANIM_NO_LATEX", "").lower() in ("1", "true", "yes"):
        return False
    if _USE_LATEX is not None:
        return _USE_LATEX
    try:
        MathTex(r"2^k", font_size=24, tex_template=MATH_TEMPLATE)
        _USE_LATEX = True
    except Exception:
        _USE_LATEX = False
    return _USE_LATEX

# ── Shared constants ──────────────────────────────────────────────────────────
PETAL_COLOR        = BLUE
CORE_COLOR         = YELLOW
PETAL_FILL_OPACITY = 0.4
PETAL_STROKE_WIDTH = 2

# Scene 3 — GreedyAlgorithm layout
UNIVERSE_CENTER = LEFT * 2.3 + UP * 0.3
SELECTED_CENTER = RIGHT * 2.9 + UP * 0.3
GREEDY_PICKS    = [0, 3, 6]   # S₁, S₄, S₇ — visually non-overlapping

# Scene 4 — RecursionSetup layout
U_CENTER    = RIGHT * 0.5 + DOWN * 0.1   # U circle — screen center
U_RADIUS    = 1.65
BLOB_DIST   = U_RADIUS + 0.15            # surrounding set centers (closer = more overlap)
SHARED_R    = U_RADIUS - 0.2             # shared dot radius (inside U boundary)
F_BOX_CENTER = LEFT * 5.0 + UP * 1.5    # ℱ box — top-left
RING_ANGLES = [30, 100, 175, 250, 320]
RING_NAMES  = ["S₂", "S₃", "S₅", "S₆", "S₇"]
# Popular element: multiple sets share this point (for pigeonhole argument)
# POPULAR_POS inside U (dist from center ≈ 1.02 < U_RADIUS); blobs for S₂,S₃,S₇
# are placed so their center is POPULAR_BLOB_OFFSET outward from it — guarantees
# the point is geometrically inside those blobs.
POPULAR_POS         = U_CENTER + np.array([0.85, 0.55, 0])
POPULAR_SETS       = [0, 1, 4]   # S₂, S₃, S₇ contain the popular element
POPULAR_BLOB_OFFSET = 0.55       # blob center = POPULAR_POS + this * unit


# ── Helper ────────────────────────────────────────────────────────────────────
def make_rose_petal(petal_index, n_petals, scale=1.0):
    """
    Each petal is a narrow ellipse whose base sits at the origin,
    rotated CCW by i * TAU / n_petals (Manim's default direction).
    Returns (petal, tip_world) where tip_world is the actual tip position in scene coords.
    """
    angle  = petal_index * TAU / n_petals
    half_h = scale * 0.5
    width  = scale * 0.24

    petal = Ellipse(
        width=width,
        height=half_h * 2,
        color=PETAL_COLOR,
        fill_color=PETAL_COLOR,
        fill_opacity=PETAL_FILL_OPACITY,
        stroke_width=PETAL_STROKE_WIDTH,
    )
    petal.shift(UP * half_h)
    petal.rotate(angle, about_point=ORIGIN)

    c, s = np.cos(angle), np.sin(angle)
    tip_world = np.array([
        -s * (2 * half_h),
         c * (2 * half_h),
        0.0,
    ])
    return petal, tip_world


# ── Scene 1 ───────────────────────────────────────────────────────────────────
class SunflowerDefinition(Scene):
    """
    Definition of an r-sunflower.
    Each set S_i = Core ∪ Petal_i, where petals are disjoint outside the core.
    So S_i ∩ S_j = Core for all i ≠ j.
    """

    def construct(self):
        r = 6
        scale = 1.0

        title = Text("What is an r-sunflower?", font_size=48)
        title.to_edge(UP)
        self.play(Write(title))
        self.wait(0.5)

        caption = Text(
            "An r-sunflower is a family of r sets whose only intersection is a shared core.",
            font_size=28,
        )
        caption.next_to(title, DOWN, buff=0.4)
        self.play(FadeIn(caption))
        self.wait(0.5)

        core = Circle(radius=0.18, color=CORE_COLOR, fill_opacity=0.95, stroke_width=2)
        core.set_z_index(5)
        self.play(GrowFromCenter(core))
        self.wait(0.2)

        petals = []
        labels = []

        for i in range(r):
            petal, tip = make_rose_petal(i, r, scale=scale)
            petals.append(petal)
            lbl_pos = tip * 1.3
            lbl = Text(f"S{i + 1}", font_size=26).move_to(lbl_pos)
            labels.append(lbl)
            self.play(Create(petal), Write(lbl), run_time=0.7)
            self.wait(0.4)

        core_label = Text("common core", font_size=24, color=CORE_COLOR)
        core_label.next_to(core, RIGHT, buff=0.2)
        core_arrow = Arrow(core_label.get_left(), core.get_right(), buff=0.08, color=CORE_COLOR)

        self.play(core.animate.scale(1.6), run_time=0.25)
        self.play(
            core.animate.scale(1 / 1.6),
            Write(core_label),
            GrowArrow(core_arrow),
            run_time=0.4,
        )
        self.wait(0.8)
        self.play(FadeOut(core_label), FadeOut(core_arrow))

        self.play(FadeOut(caption))

        t_si     = Text("Sᵢ",                font_size=32, color=PETAL_COLOR)
        t_inter  = Text(" ∩ ",               font_size=32)
        t_sj     = Text("Sⱼ",                font_size=32, color=PETAL_COLOR)
        t_eq     = Text(" = ",               font_size=32)
        t_core   = Text("Core",              font_size=32, color=CORE_COLOR)
        t_suffix = Text("  for every i ≠ j", font_size=28, color=GREEN)

        formal = VGroup(t_si, t_inter, t_sj, t_eq, t_core, t_suffix)
        formal.arrange(RIGHT, buff=0.05)
        formal.to_edge(DOWN, buff=0.5)

        self.play(Write(formal))
        self.wait(2.5)

        self.play(FadeOut(formal), FadeOut(core))

        outward_shift = 0.35
        self.play(
            *[
                VGroup(petals[i], labels[i]).animate.shift(
                    outward_shift * np.array([
                        np.cos(i * TAU / r),
                        np.sin(i * TAU / r),
                        0.0,
                    ])
                )
                for i in range(r)
            ],
            run_time=0.8,
        )

        empty_cap = Text(
            "Special case: disjoint sets are by definition an r-sunflower with Core = ∅",
            font_size=26,
        )
        empty_cap.to_edge(DOWN, buff=0.5)
        self.play(Write(empty_cap))
        self.wait(2)
        self.play(*[FadeOut(m) for m in self.mobjects])


# ── Scene 2 ───────────────────────────────────────────────────────────────────
class SunflowerConjecture(Scene):
    """
    Erdős-Rado Sunflower conjecture: bounds and our goal.
    """

    def construct(self):

        title = Text("Erdős-Rado Sunflower Conjecture", font_size=36)
        attribution = Text("Paul Erdős & Richard Rado, 1960", font_size=20, color=GRAY)
        header = VGroup(title, attribution).arrange(DOWN, buff=0.15)
        header.to_edge(UP, buff=0.35)

        self.play(Write(title))
        self.play(FadeIn(attribution))
        self.wait(0.5)

        defn = Text(
            "N(r,k)  =  largest family of k-element sets containing no r-sunflower",
            font_size=26,
            color=GRAY,
        )
        defn.next_to(header, DOWN, buff=0.4)
        self.play(FadeIn(defn))
        self.wait(2)

        conj_label = Text("Conjecture  (Erdős-Rado, 1960)", font_size=26, color=WHITE)
        conj_line  = Text(
            "N(r,k) < Cᵣᵏ   for some constant Cᵣ depending only on r",
            font_size=28,
        )
        conj_group = VGroup(conj_label, conj_line).arrange(DOWN, buff=0.18)
        conj_group.next_to(defn, DOWN, buff=0.45)

        conj_box = SurroundingRectangle(
            conj_group, color=BLUE, buff=0.22, corner_radius=0.1, stroke_width=2,
        )

        self.play(Write(conj_label))
        self.play(Write(conj_line))
        self.play(Create(conj_box))
        self.wait(0.8)

        open_label = Text("Still open as of 2025.", font_size=22, color=GRAY)
        open_label.next_to(conj_box, DOWN, buff=0.25)
        self.play(FadeIn(open_label))
        self.wait(2.5)

        self.play(FadeOut(open_label))

        bridge = Text(
            "In the same paper, Erdős and Rado proved the following bounds:",
            font_size=26,
        )
        bridge.next_to(conj_box, DOWN, buff=0.35)
        self.play(Write(bridge))
        self.wait(1.5)

        self.play(
            FadeOut(attribution),
            defn.animate.set_opacity(0.35),
            conj_label.animate.set_opacity(0.35),
            conj_line.animate.set_opacity(0.35),
            conj_box.animate.set_opacity(0.35),
            bridge.animate.set_opacity(0.35),
        )

        t_lower = Text("2ᵏ",          font_size=48)
        t_lt1   = Text("<",           font_size=48)
        t_nrk   = Text("N(r,k)",      font_size=48)
        t_lt2   = Text("<",           font_size=48)
        t_upper = Text("(r−1)ᵏ · k!", font_size=48)

        full_ineq = VGroup(t_lower, t_lt1, t_nrk, t_lt2, t_upper)
        full_ineq.arrange(RIGHT, buff=0.25)
        full_ineq.to_edge(DOWN, buff=1.6)

        box = SurroundingRectangle(
            full_ineq, color=YELLOW, buff=0.25, corner_radius=0.1, stroke_width=2,
        )

        self.play(Write(full_ineq))
        self.play(Create(box))
        self.wait(0.8)

        arrow = Arrow(
            start=t_lower.get_bottom() + DOWN * 0.75,
            end=t_lower.get_bottom() + DOWN * 0.05,
            color=YELLOW,
            buff=0.0,
        )
        cap_line1 = Text(
            "Lower bound: partition 2k elements into k subsets,",
            font_size=22, color=YELLOW,
        )
        cap_line2 = Text(
            "keeping the family sunflower-free",
            font_size=22, color=YELLOW,
        )
        lb_caption = VGroup(cap_line1, cap_line2).arrange(DOWN, buff=0.12)
        lb_caption.next_to(arrow, DOWN, buff=0.12)

        self.play(GrowArrow(arrow), Write(lb_caption))
        self.wait(4)

        self.play(FadeOut(arrow), FadeOut(lb_caption))

        upper_group = VGroup(t_nrk, t_lt2, t_upper)
        self.play(
            FadeOut(t_lower),
            FadeOut(t_lt1),
            FadeOut(box),
            upper_group.animate.move_to(full_ineq.get_center()),
        )

        new_box = SurroundingRectangle(
            upper_group, color=YELLOW, buff=0.25, corner_radius=0.1, stroke_width=2,
        )
        self.play(Create(new_box))
        self.wait(0.5)

        focus_caption = Text(
            "The proof of this upper bound will be the focus of this video.",
            font_size=26, color=YELLOW,
        )
        focus_caption.next_to(new_box, DOWN, buff=0.4)
        self.play(Write(focus_caption))
        self.wait(3)

        self.play(*[FadeOut(mob) for mob in self.mobjects])


# ── Scene 3 ───────────────────────────────────────────────────────────────────
class GreedyAlgorithm(Scene):
    """
    Panel 3: Greedy construction of a sunflower via disjointness.
    """

    def construct(self):
        r = 3

        # ── Intro slide ───────────────────────────────────────────────────────
        intro_title = Text("The Plan", font_size=36)
        intro_title.to_edge(UP, buff=0.45)
        self.play(Write(intro_title))
        self.wait(0.4)

        why = Text("We focus on r = 3 — the simplest non-trivial case.", font_size=26)
        why.next_to(intro_title, DOWN, buff=0.5)
        self.play(FadeIn(why))
        self.wait(1.0)

        why2 = Text(
            "For r = 2, any two sets always form a 2-sunflower — trivial.",
            font_size=24, color=GRAY,
        )
        why2.next_to(why, DOWN, buff=0.25)
        self.play(FadeIn(why2))
        self.wait(1.5)

        goal_label = Text("We want to show:", font_size=24, color=GRAY)
        goal_label.next_to(why2, DOWN, buff=0.5)
        self.play(FadeIn(goal_label))
        self.wait(0.3)

        t_nr   = Text("N(r,k)",   font_size=32)
        t_leq  = Text("  ≤  ",    font_size=32)
        t_rm1  = Text("(r−1)",    font_size=32)
        t_exp  = Text("ᵏ · k!",   font_size=32)
        eq_general = VGroup(t_nr, t_leq, t_rm1, t_exp).arrange(RIGHT, buff=0.05)
        eq_general.next_to(goal_label, DOWN, buff=0.35)

        gen_box = SurroundingRectangle(
            eq_general, color=YELLOW, buff=0.22, corner_radius=0.1, stroke_width=2,
        )
        self.play(Write(eq_general))
        self.play(Create(gen_box))
        self.wait(1.5)

        t_n3 = Text("N(3,k)", font_size=32, color=YELLOW)
        t_n3.move_to(t_nr.get_center())
        self.play(ReplacementTransform(t_nr, t_n3), run_time=0.6)
        self.wait(0.8)

        t_2 = Text("2", font_size=32, color=YELLOW)
        t_2.move_to(t_rm1.get_center())
        self.play(
            ReplacementTransform(t_rm1, t_2),
            gen_box.animate.set_color(YELLOW),
            run_time=0.6,
        )
        self.wait(1.2)

        eq_simplified = VGroup(t_n3, t_leq, t_2, t_exp).copy()
        eq_simplified.arrange(RIGHT, buff=0.05)
        eq_simplified.move_to(eq_general.get_center())
        self.play(
            Transform(VGroup(t_n3, t_leq, t_2, t_exp), eq_simplified),
            run_time=0.4,
        )

        equiv = Text(
            "Equivalently: any family with more than 2ᵏ · k! sets of size k",
            font_size=24, color=GRAY,
        )
        equiv2 = Text("must contain a 3-sunflower.", font_size=24, color=GRAY)
        equiv_grp = VGroup(equiv, equiv2).arrange(DOWN, buff=0.15)
        equiv_grp.next_to(eq_simplified, DOWN, buff=0.4)
        self.play(FadeIn(equiv_grp))
        self.wait(1.5)

        step = Text(
            "First step: greedily build a disjoint sub-family. If |ℱ| ≥ 3 — done.",
            font_size=24, color=GREEN,
        )
        step.next_to(equiv_grp, DOWN, buff=0.35)
        self.play(FadeIn(step))
        self.wait(2.5)

        self.play(*[FadeOut(m) for m in self.mobjects])
        self.wait(0.3)

        # ── Diagram ───────────────────────────────────────────────────────────
        title = Text("Step 1: Greedy Disjoint Sub-collection", font_size=30)
        title.to_edge(UP, buff=0.25)
        self.play(Write(title))
        self.wait(0.5)

        universe_box = DashedVMobject(
            RoundedRectangle(
                width=5.0, height=4.6,
                corner_radius=0.2,
                color=GRAY,
                stroke_width=1.5,
            ),
            num_dashes=62,
        )
        universe_box.move_to(UNIVERSE_CENTER)
        universe_label = Text("Family  𝒮", font_size=20, color=GRAY)
        universe_label.next_to(universe_box, UP, buff=0.08)
        self.play(Create(universe_box), FadeIn(universe_label))

        selected_box = DashedVMobject(
            RoundedRectangle(
                width=3.1, height=4.6,
                corner_radius=0.2,
                color=GREEN,
                stroke_width=1.5,
            ),
            num_dashes=44,
        )
        selected_box.move_to(SELECTED_CENTER)
        selected_label = Text("Disjoint sub-family  ℱ", font_size=20, color=GREEN)
        selected_label.next_to(selected_box, UP, buff=0.08)
        self.play(Create(selected_box), FadeIn(selected_label))
        self.wait(0.5)

        cap = Text("Every set in 𝒮 has exactly k elements.", font_size=24)
        cap.to_edge(DOWN, buff=0.4)
        self.play(FadeIn(cap))
        self.wait(2)

        blob_specs = [
            ("S₁", LEFT*1.25 + UP*1.4,    1.2, 0.68,  10),  # 0 — greedy pick
            ("S₂", LEFT*0.2  + UP*1.3,    1.2, 0.68, -10),  # 1 — overlaps S₁
            ("S₃", RIGHT*0.65 + UP*1.05,  1.05, 0.60, 15),  # 2 — overlaps S₂
            ("S₄", RIGHT*1.3 + UP*0.1,    1.1, 0.64,  -8),  # 3 — greedy pick
            ("S₅", LEFT*0.15 + DOWN*0.8,  1.2, 0.66,   5),  # 4 — overlaps S₆
            ("S₆", RIGHT*0.9 + DOWN*0.95, 1.1, 0.64, -12),  # 5 — overlaps S₅
            ("S₇", LEFT*1.35 + DOWN*1.6,  1.1, 0.62,   8),  # 6 — greedy pick
        ]

        blobs       = []
        blob_labels = []

        for name, offset, w, h, ang in blob_specs:
            pos = UNIVERSE_CENTER + offset
            ellipse = Ellipse(
                width=w, height=h,
                color=BLUE,
                fill_color=BLUE,
                fill_opacity=0.25,
                stroke_width=2,
            )
            ellipse.rotate(ang * DEGREES)
            ellipse.move_to(pos)
            lbl = Text(name, font_size=20).move_to(pos)
            blobs.append(ellipse)
            blob_labels.append(lbl)

        self.play(
            *[Create(b) for b in blobs],
            *[Write(l) for l in blob_labels],
            run_time=1.4,
        )
        self.wait(1.0)

        greedy_cap = Text(
            "Pick sets one by one — keep only if disjoint from all chosen.",
            font_size=22,
        )
        greedy_cap.to_edge(DOWN, buff=0.4)
        self.play(ReplacementTransform(cap, greedy_cap))
        self.wait(2)
        self.play(FadeOut(greedy_cap))

        slot_positions = [
            SELECTED_CENTER + UP  * 1.5,
            SELECTED_CENTER,
            SELECTED_CENTER + DOWN * 1.5,
        ]

        selected_blobs = []
        prev_count_mob = None

        for slot_idx, pick_idx in enumerate(GREEDY_PICKS):
            blob  = blobs[pick_idx]
            label = blob_labels[pick_idx]
            target = slot_positions[slot_idx]

            self.play(
                blob.animate.set_color(YELLOW).set_fill(YELLOW, opacity=0.5),
                run_time=0.3,
            )
            self.wait(0.15)

            self.play(
                blob.animate.move_to(target).set_width(0.8),
                label.animate.move_to(target),
                run_time=0.7,
            )
            selected_blobs.append(blob)

            new_count = Text(f"|ℱ| = {slot_idx + 1}", font_size=21, color=GREEN)
            new_count.next_to(selected_box, DOWN, buff=0.12)
            if prev_count_mob is None:
                self.play(FadeIn(new_count))
            else:
                self.play(ReplacementTransform(prev_count_mob, new_count))
            prev_count_mob = new_count
            self.wait(0.6)

        for _ in range(2):
            self.play(*[b.animate.set_fill(WHITE,  opacity=0.9) for b in selected_blobs], run_time=0.2)
            self.play(*[b.animate.set_fill(YELLOW, opacity=0.6) for b in selected_blobs], run_time=0.2)

        self.wait(0.3)

        success_cap = Text(
            "|ℱ| = 3  →  done! These sets form a 3-sunflower with Core = ∅.",
            font_size=22, color=GREEN,
        )
        success_cap.to_edge(DOWN, buff=0.4)
        self.play(FadeIn(success_cap))
        self.wait(2.5)

        lucky = Text("But here, we got lucky.", font_size=26, color=WHITE)
        lucky.to_edge(DOWN, buff=0.4)
        self.play(ReplacementTransform(success_cap, lucky))
        self.wait(1.5)

        unlucky = Text(
            "What if the best we could find was |ℱ| = 2 < 3 ?",
            font_size=25,
        )
        unlucky.to_edge(DOWN, buff=0.4)
        self.play(ReplacementTransform(lucky, unlucky))
        self.wait(2)

        clever = Text(
            "That's where the real cleverness of the algorithm comes in.",
            font_size=24, color=YELLOW,
        )
        clever.to_edge(DOWN, buff=0.4)
        self.play(ReplacementTransform(unlucky, clever))
        self.wait(3)

        self.play(*[FadeOut(m) for m in self.mobjects])


# ── Scene 4 ───────────────────────────────────────────────────────────────────
class RecursionSetup(Scene):
    """
    Panel 4: Recursion setup — style-matched to Scene 3.
    """

    def construct(self):

        title = Text("Step 2: What Happens When |ℱ| < 3?", font_size=30)
        title.to_edge(UP, buff=0.25)
        self.play(Write(title))
        self.wait(0.4)

        cap_open = Text(
            "Suppose the greedy process stops at |ℱ| = 2.  Now things get interesting.",
            font_size=24,
        )
        cap_open.to_edge(DOWN, buff=0.4)
        self.play(FadeIn(cap_open))
        self.wait(2.5)
        self.play(FadeOut(cap_open))

        # ── ℱ box ─────────────────────────────────────────────────────────────
        f_box = DashedVMobject(
            RoundedRectangle(
                width=2.6, height=3.2,
                corner_radius=0.2,
                color=GREEN,
                stroke_width=1.5,
            ),
            num_dashes=38,
        )
        f_box.move_to(F_BOX_CENTER)

        f_label = Text("Disjoint sub-family  ℱ", font_size=20, color=GREEN)
        f_label.next_to(f_box, UP, buff=0.08)

        fa = Ellipse(
            width=0.9, height=0.52,
            color=CORE_COLOR, fill_color=CORE_COLOR,
            fill_opacity=0.5, stroke_width=PETAL_STROKE_WIDTH,
        )
        fa.move_to(f_box.get_center() + UP * 0.7)
        la = Text("S₁", font_size=20).move_to(fa.get_center())

        fb = Ellipse(
            width=0.9, height=0.52,
            color=CORE_COLOR, fill_color=CORE_COLOR,
            fill_opacity=0.5, stroke_width=PETAL_STROKE_WIDTH,
        )
        fb.move_to(f_box.get_center() + DOWN * 0.4)
        lb = Text("S₄", font_size=20).move_to(fb.get_center())

        f_count = Text("|ℱ| = 2 < 3", font_size=20, color=GREEN)
        f_count.next_to(f_box, DOWN, buff=0.12)

        self.play(Create(f_box), FadeIn(f_label))
        self.play(Create(fa), Write(la), Create(fb), Write(lb))
        self.play(FadeIn(f_count))
        self.wait(0.5)

        # ── Arrow ℱ → U ───────────────────────────────────────────────────────
        f_to_u = Arrow(
            start=f_box.get_right() + RIGHT * 0.05,
            end=U_CENTER + LEFT * (U_RADIUS + 0.08),
            color=CORE_COLOR,
            buff=0.08,
            stroke_width=2,
        )
        self.play(GrowArrow(f_to_u), run_time=0.5)

        # ── U circle ──────────────────────────────────────────────────────────
        u_circle = Circle(
            radius=U_RADIUS,
            color=CORE_COLOR,
            fill_color=CORE_COLOR,
            fill_opacity=0.07,
            stroke_width=2.5,
        )
        u_circle.move_to(U_CENTER)

        u_title = Text("U = S₁ ∪ S₄", font_size=22, color=CORE_COLOR)
        u_title.move_to(U_CENTER + UP * 0.4)

        u_size = Text("|U| ≤ 2k", font_size=20, color=CORE_COLOR)
        u_size.next_to(u_circle, DOWN, buff=0.2)

        self.play(Create(u_circle))
        self.play(Write(u_title), FadeIn(u_size))
        self.wait(1.0)

        # ── Interior dots ─────────────────────────────────────────────────────
        interior_offsets = [
            LEFT  * 0.55 + DOWN * 0.45,
            RIGHT * 0.25 + DOWN * 0.65,
            LEFT  * 0.15 + UP   * 0.15,
        ]
        interior_dots = [
            Dot(point=U_CENTER + off, radius=0.07, color=WHITE)
            for off in interior_offsets
        ]
        self.play(*[FadeIn(d) for d in interior_dots], run_time=0.5)

        # ── Surrounding sets + shared dots ────────────────────────────────────
        # S₂, S₃, S₇ share a "popular" element (for pigeonhole); S₅, S₆ have their own
        blob_specs = [
            (1.55, 0.88,  15),
            (1.55, 0.88, -10),
            (1.55, 0.88,   5),
            (1.55, 0.88,  20),
            (1.55, 0.88, -20),
        ]

        ring_blobs  = []
        ring_labels = []
        shared_dots = []
        shared_lbls = []

        for i, (deg, name, (w, h, rot)) in enumerate(zip(RING_ANGLES, RING_NAMES, blob_specs)):
            rad  = deg * DEGREES
            unit = np.array([np.cos(rad), np.sin(rad), 0])

            if i in POPULAR_SETS:
                bpos = POPULAR_POS + POPULAR_BLOB_OFFSET * unit
            else:
                bpos = U_CENTER + BLOB_DIST * unit
            blob = Ellipse(
                width=w, height=h,
                color=PETAL_COLOR,
                fill_color=PETAL_COLOR,
                fill_opacity=PETAL_FILL_OPACITY,
                stroke_width=PETAL_STROKE_WIDTH,
            )
            blob.rotate(rot * DEGREES)
            blob.move_to(bpos)
            lbl = Text(name, font_size=20).move_to(bpos)
            ring_blobs.append(blob)
            ring_labels.append(lbl)

        # Popular dot — S₂, S₃, S₇ all share this (aligns with pigeonhole argument)
        popular_dot = Dot(point=POPULAR_POS, radius=0.09, color=ORANGE)
        popular_lbl = Text("u₄", font_size=13, color=ORANGE).next_to(popular_dot, RIGHT, buff=0.05)
        shared_dots.append(popular_dot)
        shared_lbls.append(popular_lbl)

        # Extra dots near popular (many sets overlap here)
        for off in [(0.12, 0.08), (-0.1, 0.12), (0.08, -0.1)]:
            ed = Dot(point=POPULAR_POS + np.array([off[0], off[1], 0]), radius=0.06, color=ORANGE)
            shared_dots.append(ed)
            shared_lbls.append(None)

        # S₅, S₆ each have their own dot
        extra_offsets_pool = [(0.12, 0.08), (-0.1, 0.15), (0.08, -0.12)]
        for idx, (deg, sname) in enumerate([(175, "u₅"), (250, "u₆")]):
            rad  = deg * DEGREES
            unit = np.array([np.cos(rad), np.sin(rad), 0])
            tgt  = np.array([-np.sin(rad), np.cos(rad), 0])
            dpos = U_CENTER + SHARED_R * unit
            d    = Dot(point=dpos, radius=0.09, color=ORANGE)
            dlbl = Text(sname, font_size=13, color=ORANGE).next_to(d, RIGHT, buff=0.05)
            shared_dots.append(d)
            shared_lbls.append(dlbl)
            for j, (dr, dt) in enumerate(extra_offsets_pool[:2]):
                ep = U_CENTER + (SHARED_R + dr) * unit + dt * tgt
                ed = Dot(point=ep, radius=0.06, color=ORANGE)
                shared_dots.append(ed)
                shared_lbls.append(None)

        self.play(
            *[Create(b) for b in ring_blobs],
            *[Write(l) for l in ring_labels],
            run_time=1.2,
        )
        self.play(
            *[FadeIn(d) for d in shared_dots],
            *[FadeIn(l) for l in shared_lbls if l is not None],
            run_time=0.8,
        )
        self.wait(1.0)

        # ── Caption 1 ─────────────────────────────────────────────────────────
        cap1  = Text("Every remaining set must intersect U —", font_size=24)
        cap1a = Text(
            "otherwise we would have added it to ℱ.",
            font_size=24, color=CORE_COLOR,
        )
        cap_grp1 = VGroup(cap1, cap1a).arrange(DOWN, buff=0.15)
        cap_grp1.to_edge(DOWN, buff=0.4)
        self.play(FadeIn(cap_grp1))
        self.wait(2.5)
        self.play(FadeOut(cap_grp1))

        # ── Highlight S₂ ──────────────────────────────────────────────────────
        s2  = ring_blobs[0]
        sd  = shared_dots[0]
        sdl = shared_lbls[0]

        self.play(
            s2.animate.set_color(RED).set_fill(RED, opacity=0.5),
            sd.animate.set_color(RED).scale(1.5),
            sdl.animate.set_color(RED),
            run_time=0.4,
        )

        s2c    = s2.get_center()
        dc     = sd.get_center()
        d_unit = (dc - s2c) / np.linalg.norm(dc - s2c)
        arr    = Arrow(
            start=s2c + d_unit * 0.78,
            end=dc   - d_unit * 0.16,
            color=RED, buff=0.0, stroke_width=2.5,
        )
        arr_cap = Text("S₂ shares u₄ with U", font_size=22, color=RED)
        arr_cap.next_to(title, DOWN, buff=0.3)

        self.play(GrowArrow(arr), FadeIn(arr_cap))
        self.wait(2)
        self.play(FadeOut(arr), FadeOut(arr_cap))

        # ── Flash all ─────────────────────────────────────────────────────────
        self.play(
            *[b.animate.set_color(RED).set_fill(RED, opacity=0.4) for b in ring_blobs],
            *[d.animate.set_color(RED) for d in shared_dots],
            run_time=0.5,
        )
        cap2 = Text(
            "Every set in 𝒮 \\ ℱ shares at least one element with U.",
            font_size=22, color=RED,
        )
        cap2.to_edge(DOWN, buff=0.4)
        self.play(FadeIn(cap2))
        self.wait(2.5)
        self.play(FadeOut(cap2))

        # ── Maximally disjoint ────────────────────────────────────────────────
        max_tag = Text("(maximally disjoint)", font_size=18, color=GREEN)
        max_tag.next_to(f_count, DOWN, buff=0.1)
        self.play(FadeIn(max_tag))

        cap3 = Text(
            "ℱ is maximally disjoint: no set outside ℱ is disjoint from all of ℱ.",
            font_size=22, color=GREEN,
        )
        cap3.to_edge(DOWN, buff=0.4)
        self.play(FadeIn(cap3))
        self.wait(2)

        cap4 = Text(
            "Why this helps: we induct on k — restricting to U gives us (k−1)-uniform subproblems.",
            font_size=20, color=YELLOW,
        )
        cap4.to_edge(DOWN, buff=0.4)
        self.play(FadeOut(cap3), FadeIn(cap4))
        self.wait(3)

        self.play(*[FadeOut(m) for m in self.mobjects])

class Pigeonhole(Scene):
    """
    Panel 7: Pigeonhole + induction step.
    Phase 1: diagram + pigeonhole math side by side.
    Phase 2: zoom to popular sets, recursion steps build on the right.
    """

    def construct(self):

        # ── Title ─────────────────────────────────────────────────────────────
        title = Text("Step 3: The Recursive Argument", font_size=30)
        title.to_edge(UP, buff=0.28)
        self.play(Write(title))
        self.wait(0.4)

        # ── Diagram ───────────────────────────────────────────────────────────
        u_circle = Circle(
            radius=U_RADIUS,
            color=CORE_COLOR, fill_color=CORE_COLOR,
            fill_opacity=0.07, stroke_width=2.5,
        )
        u_circle.move_to(U_CENTER)
        u_label = Text("U", font_size=26, color=CORE_COLOR)
        u_label.move_to(U_CENTER + UP * 0.2)
        u_size = Text("|U| ≤ 2k", font_size=20, color=CORE_COLOR)
        u_size.next_to(u_circle, DOWN, buff=0.2)

        self.play(Create(u_circle), Write(u_label), FadeIn(u_size))

        interior_dots = [
            Dot(point=U_CENTER + off, radius=0.07, color=WHITE)
            for off in [LEFT*0.55+DOWN*0.45, RIGHT*0.25+DOWN*0.65, LEFT*0.15+UP*0.15]
        ]
        self.play(*[FadeIn(d) for d in interior_dots], run_time=0.4)

        blob_specs = [
            (1.55, 0.88,  15),
            (1.55, 0.88, -10),
            (1.55, 0.88,   5),
            (1.55, 0.88,  20),
            (1.55, 0.88, -20),
        ]
        ring_blobs  = []
        ring_labels = []
        for i, (deg, name, (w, h, rot)) in enumerate(zip(RING_ANGLES, RING_NAMES, blob_specs)):
            rad  = deg * DEGREES
            unit = np.array([np.cos(rad), np.sin(rad), 0])
            bpos = (POPULAR_POS + POPULAR_BLOB_OFFSET * unit
                    if i in POPULAR_SETS else U_CENTER + BLOB_DIST * unit)
            blob = Ellipse(width=w, height=h, color=PETAL_COLOR,
                           fill_color=PETAL_COLOR, fill_opacity=PETAL_FILL_OPACITY,
                           stroke_width=PETAL_STROKE_WIDTH)
            blob.rotate(rot * DEGREES)
            blob.move_to(bpos)
            lbl = Text(name, font_size=20).move_to(bpos)
            ring_blobs.append(blob)
            ring_labels.append(lbl)

        popular_dot = Dot(point=POPULAR_POS, radius=0.09, color=ORANGE)
        satellite_dots = [
            Dot(point=POPULAR_POS + np.array([dx, dy, 0]), radius=0.06, color=ORANGE)
            for dx, dy in [(0.12, 0.08), (-0.1, 0.12), (0.08, -0.1)]
        ]
        other_dots = []
        for deg in [175, 250]:
            rad  = deg * DEGREES
            unit = np.array([np.cos(rad), np.sin(rad), 0])
            tgt  = np.array([-np.sin(rad), np.cos(rad), 0])
            other_dots.append(Dot(point=U_CENTER + SHARED_R * unit, radius=0.09, color=ORANGE))
            for dr, dt in [(0.12, 0.08), (-0.1, 0.15)]:
                other_dots.append(Dot(
                    point=U_CENTER + (SHARED_R + dr) * unit + dt * tgt,
                    radius=0.06, color=ORANGE,
                ))

        self.play(*[Create(b) for b in ring_blobs], *[Write(l) for l in ring_labels], run_time=1.0)
        self.play(*[FadeIn(d) for d in [popular_dot] + satellite_dots + other_dots], run_time=0.5)
        self.wait(0.8)

        # ── Phase 1: pigeonhole math ───────────────────────────────────────────
        cap_open = Text(
            "Every set in 𝒮 intersects U,  and  |U| ≤ 2k.",
            font_size=23,
        )
        cap_open.to_edge(DOWN, buff=0.4)
        self.play(FadeIn(cap_open))
        self.wait(2)
        self.play(FadeOut(cap_open))

        diagram_group = VGroup(
            u_circle, u_label, u_size, *interior_dots,
            *ring_blobs, *ring_labels,
            popular_dot, *satellite_dots, *other_dots,
        )
        self.play(diagram_group.animate.shift(LEFT * 1.5), run_time=0.6)

        # Math column — anchored right but shifted left for balance
        line1 = Text("|𝒮| sets each touch U", font_size=22, color=GRAY)
        line1.to_edge(RIGHT, buff=1.4).shift(UP * 1.8)
        t_pig = Text("By pigeonhole:", font_size=22, color=GRAY)
        t_pig.next_to(line1, DOWN, buff=0.3)
        t_pig.align_to(line1, LEFT)

        ineq1 = MarkupText(
            '∃ x ∈ U  in  ≥  <span color="#EAB308">|𝒮| / |U|</span>  sets',
            font_size=22,
        )
        ineq1.next_to(t_pig, DOWN, buff=0.25)
        ineq1.align_to(line1, LEFT)

        ineq2 = MarkupText(
            '≥  <span color="#EAB308">|𝒮| / 2k</span>  sets',
            font_size=22,
        )
        ineq2.next_to(ineq1, DOWN, buff=0.2)
        ineq2.align_to(ineq1, LEFT)

        self.play(FadeIn(line1))
        self.play(FadeIn(t_pig))
        self.play(Write(ineq1))
        self.wait(0.5)
        self.play(FadeIn(ineq2))
        self.wait(0.8)

        pig_box = SurroundingRectangle(
            VGroup(ineq1, ineq2), color=YELLOW, buff=0.22, corner_radius=0.1, stroke_width=2,
        )
        self.play(Create(pig_box))
        self.wait(0.8)

        # Highlight popular element
        X_COLOR = "#FFD700"
        self.play(popular_dot.animate.set_color(X_COLOR).scale(1.35), run_time=0.4)
        for idx in POPULAR_SETS:
            self.play(ring_blobs[idx].animate.set_color(RED).set_fill(RED, opacity=0.5), run_time=0.2)
        self.wait(0.6)

        # ── Phase 2: zoom + recursion steps ───────────────────────────────────
        non_popular = (
            [ring_blobs[2], ring_blobs[3], ring_labels[2], ring_labels[3]]
            + interior_dots + other_dots + satellite_dots
        )
        math_group = VGroup(line1, t_pig, ineq1, ineq2, pig_box)
        self.play(FadeOut(math_group), *[FadeOut(m) for m in non_popular], run_time=0.5)

        zoom_group = VGroup(
            u_circle, u_label, u_size,
            ring_blobs[0], ring_blobs[1], ring_blobs[4],
            ring_labels[0], ring_labels[1], ring_labels[4],
            popular_dot,
        )
        zoom_group.generate_target()
        zoom_group.target.scale(1.55).move_to(LEFT * 3.0 + DOWN * 0.2)
        self.play(MoveToTarget(zoom_group), run_time=0.9)

        x_ring = Circle(radius=0.18, color=X_COLOR, stroke_width=2)
        x_ring.move_to(popular_dot.get_center())
        x_label = Text("x", font_size=22, color=X_COLOR)
        x_label.next_to(popular_dot, UP, buff=0.1)
        self.play(Create(x_ring), FadeIn(x_label))
        self.wait(0.4)

        # ── Recursion steps — right column, font_size=20 ─────────────────────
        STEP_LEFT = RIGHT * 0.6
        STEP_TOP  = UP * 2.1

        def step_line(text, color=WHITE, ref=None, buff=0.28):
            mob = Text(text, font_size=20, color=color)
            if ref is None:
                mob.move_to(STEP_LEFT + STEP_TOP, aligned_edge=LEFT)
            else:
                mob.next_to(ref, DOWN, buff=buff)
                mob.align_to(STEP_LEFT, LEFT)
            return mob

        s1   = step_line("1.  Restrict to sets containing x.")
        s1b  = step_line("    Remove x from each set.", color=GRAY, ref=s1, buff=0.18)
        s1c  = step_line("    Call this family  F'  (size k−1).", color=GRAY, ref=s1b, buff=0.15)

        s2   = step_line("2.  By induction, if F' has a 3-sunflower {A', B', C'} with core Y,", color=YELLOW, ref=s1c, buff=0.32)
        s2b  = step_line("    then {A, B, C} are also a 3-sunflower, with core Y∪{x}.", color=GREEN, ref=s2, buff=0.18)

        payoff = Text(
            "Adding x back puts x in the core.",
            font_size=21, color=YELLOW,
        )
        payoff.next_to(s2b, DOWN, buff=0.38)
        payoff.align_to(STEP_LEFT, LEFT)

        steps_and_waits = [
            (s1, 1.2), (s1b, 0.8), (s1c, 1.5),
            (s2, 1.2), (s2b, 1.5),
        ]
        for mob, wait in steps_and_waits:
            self.play(Write(mob), run_time=0.6)
            self.wait(wait)

        self.play(Write(payoff))
        self.wait(3)

        self.play(*[FadeOut(m) for m in self.mobjects])


class FactorialArises(Scene):
    """
    Panel 8: Why k! appears.
    Uses MarkupText with <sup> tags for superscripts — no LaTeX required.
    Visuals: none — pure text/equation manipulation.
    """

    def construct(self):

        # ── Title ─────────────────────────────────────────────────────────────
        title = Text("Why Does k! Appear?", font_size=36)
        title.to_edge(UP, buff=0.35)
        self.play(Write(title))
        self.wait(0.4)

        # ── Bridge from Pigeonhole ────────────────────────────────────────────
        bridge1 = Text(
            "We just showed: each recursion step needs  |𝒮| / 2k  sets.",
            font_size=25,
        )
        bridge1.next_to(title, DOWN, buff=0.55)
        self.play(FadeIn(bridge1))
        self.wait(1.2)

        bridge2 = Text(
            "So the bound must survive division by 2k at every level.",
            font_size=24, color=GRAY,
        )
        bridge2.next_to(bridge1, DOWN, buff=0.28)
        self.play(FadeIn(bridge2))
        self.wait(1.5)

        cheat = Text(
            "Erdős and Rado told us the answer: N(r,k) ≤ (r−1)ᵏ · k!",
            font_size=25, color=YELLOW,
        )
        cheat.next_to(bridge2, DOWN, buff=0.38)
        self.play(FadeIn(cheat))
        self.wait(1.0)

        cheat2 = Text(
            "Let's just verify the algebra works out.",
            font_size=24, color=GRAY,
        )
        cheat2.next_to(cheat, DOWN, buff=0.25)
        self.play(FadeIn(cheat2))
        self.wait(2)

        self.play(FadeOut(bridge1), FadeOut(bridge2), FadeOut(cheat), FadeOut(cheat2))
        self.wait(0.3)

        # ── Setup ─────────────────────────────────────────────────────────────
        setup = Text(
            "We need: dividing the bound by 2k still meets the k−1 threshold.",
            font_size=24,
        )
        setup.next_to(title, DOWN, buff=0.55)
        self.play(FadeIn(setup))
        self.wait(1.2)

        # ── Key equation — single MarkupText so Pango renders it uniformly ────
        eq_lbl = Text("Check:", font_size=24, color=GRAY)
        eq_lbl.next_to(setup, DOWN, buff=0.45)
        self.play(FadeIn(eq_lbl))
        self.wait(0.3)

        eq = MarkupText(
            '<span color="#EAB308">2<sup>k</sup> · k!</span>'
            '  ÷  2k  =  '
            '<span color="#22c55e">2<sup>k−1</sup> · (k−1)!</span>',
            font_size=32,
        )
        eq.next_to(eq_lbl, DOWN, buff=0.3)
        self.play(Write(eq))
        self.wait(1.2)

        res_box = SurroundingRectangle(
            eq, color=GREEN, buff=0.2, corner_radius=0.1, stroke_width=2,
        )
        self.play(Create(res_box))

        s4 = Text(
            "Exactly the threshold for the k−1 case.  The recursion closes.",
            font_size=24, color=GREEN,
        )
        s4.next_to(eq, DOWN, buff=0.42)
        self.play(FadeIn(s4))
        self.wait(2)

        # ── Cascade ───────────────────────────────────────────────────────────
        self.play(FadeOut(eq_lbl), FadeOut(eq), FadeOut(res_box), FadeOut(s4))

        cascade_title = Text(
            "Each recursion level peels off one factor of k! :",
            font_size=24, color=GRAY,
        )
        cascade_title.next_to(setup, DOWN, buff=0.5)
        self.play(FadeIn(cascade_title))
        self.wait(0.4)

        # (level_text, bound_markup, cost_text) — build cascade, then center to fit frame
        steps = [
            ("k",   "2<sup>k</sup>·k!",           "÷2k"),
            ("k−1", "2<sup>k−1</sup>·(k−1)!",     "÷2(k−1)"),
            ("k−2", "2<sup>k−2</sup>·(k−2)!",     "÷2(k−2)"),
            ("⋮",   "⋮",                           ""),
            ("1",   "2<sup>1</sup>·1!=2",          ""),
        ]

        rows = []
        for level, bound_markup, cost in steps:
            lbl = Text(level, font_size=21, color=GRAY)
            if "<sup>" in bound_markup:
                bound_t = MarkupText(bound_markup, font_size=21, color=YELLOW)
            else:
                bound_t = Text(bound_markup, font_size=21, color=YELLOW)
            cost_t = Text(cost, font_size=19, color=GRAY)
            row = VGroup(lbl, bound_t, cost_t).arrange(RIGHT, buff=0.35)
            rows.append((row, bound_t, lbl, cost_t))

        cascade_block = VGroup(*[r[0] for r in rows]).arrange(DOWN, buff=0.5, aligned_edge=LEFT)
        cascade_block.next_to(cascade_title, DOWN, buff=0.45)
        cascade_block.to_edge(LEFT, buff=1.2)  # Keep left-aligned with margin so full expressions fit

        for (row, bound_t, lbl, cost_t), (level, _, cost) in zip(rows, steps):
            if cost:
                self.play(Write(bound_t), FadeIn(lbl), FadeIn(cost_t), run_time=0.5)
            else:
                self.play(Write(bound_t), FadeIn(lbl), run_time=0.4)
            self.wait(0.3)

        self.wait(0.8)

        payoff = Text(
            "The factorial arises as the cost of removing one element at a time.",
            font_size=23, color=YELLOW,
        )
        payoff.to_edge(DOWN, buff=0.5)
        self.play(Write(payoff))
        self.wait(3)

        self.play(*[FadeOut(m) for m in self.mobjects])


class BaseCase(Scene):
    """
    Panel 9: Base case k = 1.
    Visuals: dots + drift + highlight — unchanged.
    """

    def construct(self):

        title = Text("Base Case: k = 1", font_size=36)
        title.to_edge(UP, buff=0.35)
        self.play(Write(title))
        self.wait(0.3)

        bridge = Text(
            "The recursion closes for k ≥ 2.  We just need k = 1 to hold.",
            font_size=25,
        )
        bridge.next_to(title, DOWN, buff=0.5)
        self.play(FadeIn(bridge))
        self.wait(1.2)

        need = Text(
            "Need: if  |𝒮| > 2¹ · 1! = 2,  then 𝒮 contains a 3-sunflower.",
            font_size=24, color=YELLOW,
        )
        need.next_to(bridge, DOWN, buff=0.28)
        self.play(FadeIn(need))
        self.wait(1.5)

        self.play(FadeOut(bridge), FadeOut(need))

        obs = Text(
            "Each set is just a single element.  Suppose we have at least 3.",
            font_size=24, color=GRAY,
        )
        obs.next_to(title, DOWN, buff=0.5)
        self.play(FadeIn(obs))
        self.wait(1.2)

        dot_positions = [
            LEFT  * 3.5 + UP   * 0.8,
            LEFT  * 1.5 + UP   * 1.2,
            RIGHT * 0.8 + UP   * 0.6,
            RIGHT * 3.0 + UP   * 1.0,
            LEFT  * 3.0 + DOWN * 0.9,
            RIGHT * 1.5 + DOWN * 0.4,
            LEFT  * 0.5 + DOWN * 1.2,
        ]
        dot_names = ["{a}", "{b}", "{c}", "{d}", "{e}", "{f}", "{g}"]

        dots  = []
        dlbls = []
        for pos, name in zip(dot_positions, dot_names):
            d   = Dot(point=pos, radius=0.12, color=WHITE)
            lbl = Text(name, font_size=22).next_to(d, UP, buff=0.12)
            dots.append(d)
            dlbls.append(lbl)

        self.play(*[FadeIn(d) for d in dots], *[FadeIn(l) for l in dlbls], run_time=1.0)
        self.wait(0.5)

        np.random.seed(42)
        drift = [
            0.22 * np.array([np.random.uniform(-1, 1), np.random.uniform(-1, 1), 0])
            for _ in dots
        ]
        self.play(
            *[VGroup(d, l).animate.shift(off) for d, l, off in zip(dots, dlbls, drift)],
            run_time=1.0, rate_func=there_and_back_with_pause,
        )
        self.wait(0.5)

        self.play(FadeOut(obs))

        obs2 = Text(
            "Distinct singletons can't share an element — any 3 are disjoint.",
            font_size=24,
        )
        obs2.to_edge(DOWN, buff=0.55)
        self.play(Write(obs2))
        self.wait(1.5)
        self.play(FadeOut(obs2))

        for idx in [0, 2, 5]:
            self.play(
                dots[idx].animate.set_color(YELLOW).scale(1.4),
                dlbls[idx].animate.set_color(YELLOW),
                run_time=0.3,
            )
            self.wait(0.15)
        self.wait(0.5)

        conc = Text(
            "{a},  {c},  {f}  are disjoint  →  3-sunflower with Core = ∅.",
            font_size=24, color=YELLOW,
        )
        conc.to_edge(DOWN, buff=0.55)
        self.play(Write(conc))
        self.wait(2)
        self.play(FadeOut(conc))

        conc2 = Text("N(3, 1)  ≤  2  —  base case holds.", font_size=27, color=GREEN)
        conc2.to_edge(DOWN, buff=0.5)
        self.play(Write(conc2))
        self.wait(3)

        self.play(*[FadeOut(m) for m in self.mobjects])


class ProofOverview(Scene):
    """
    Panel 10: High-level proof summary.
    Steps pop up one at a time with a short wait between each.
    Color-coded: gray = setup, white = key move, yellow = clever step, green = conclusion.
    """

    def construct(self):

        # ── Title ─────────────────────────────────────────────────────────────
        title = Text("Proof Summary", font_size=36)
        title.to_edge(UP, buff=0.35)
        self.play(Write(title))
        self.wait(0.5)

        # ── Steps ─────────────────────────────────────────────────────────────
        # Each entry: (number, text, color)
        steps = [
            ("1.",
             "Take any family 𝒮 of k-element sets with |𝒮| > 2ᵏ · k!.",
             GRAY),

            ("2.",
             "Greedily build a maximal disjoint sub-family ℱ ⊆ 𝒮.",
             WHITE),

            ("3.",
             "If |ℱ| ≥ 3: done — disjoint sets are a sunflower with Core = ∅.",
             GREEN),

            ("4.",
             "If |ℱ| < 3: let U = ∪ℱ.  Every other set must intersect U\n"
             "             (otherwise ℱ wasn't maximal).",
             YELLOW),

            ("5.",
             "By pigeonhole, some x ∈ U appears in ≥ |𝒮|/2k > 2ᵏ⁻¹·(k−1)! sets.",
             YELLOW),

            ("6.",
             "Restrict to sets containing x, remove x → (k−1)-element sets.",
             WHITE),

            ("7.",
             "By induction these contain a sunflower.  Adding x back\n"
             "             puts x in the core — giving a sunflower in 𝒮.",
             GREEN),
        ]

        # Layout: steps build downward from just below the title
        y_start = title.get_bottom()[1] - 0.55

        for i, (num, text, color) in enumerate(steps):
            num_mob  = Text(num,  font_size=24, color=GRAY)
            text_mob = Text(text, font_size=23, color=color)

            row = VGroup(num_mob, text_mob).arrange(RIGHT, buff=0.25, aligned_edge=UP)
            row.move_to(np.array([0, y_start - i * 0.78, 0]), aligned_edge=LEFT)
            row.shift(LEFT * 5.5)

            self.play(FadeIn(row), run_time=0.5)
            wait_time = 2.0 if color == GREEN else 1.4
            self.wait(wait_time)

        self.wait(2)

        # ── Final line ────────────────────────────────────────────────────────
        final = Text(
            "The factorial k! is exactly the cost of recursing k times, once per element removed.",
            font_size=22, color=YELLOW,
        )
        final.to_edge(DOWN, buff=0.4)
        self.play(FadeIn(final))
        self.wait(3.5)

        self.play(*[FadeOut(m) for m in self.mobjects])


class Spreadness(Scene):
    """
    Panel 11: Spreadness.
    Recap → δ-spread definition → chain visual → proof overview.
    Proof overview: full diagram first, highlight I* cluster, zoom + shift left,
    then proof steps write in on the right.
    """

    def construct(self):

        I_COLOR = "#FF8C00"

        # ── Title ─────────────────────────────────────────────────────────────
        title = Text("Beyond Erdős-Rado: Spreadness", font_size=34)
        title.to_edge(UP, buff=0.35)
        self.play(Write(title))
        self.wait(0.4)

        # ── Recap ─────────────────────────────────────────────────────────────
        recap = Text(
            "Erdős-Rado removes one element per step, shrinking the family by 1/2k each time.",
            font_size=23,
        )
        recap.next_to(title, DOWN, buff=0.5)
        self.play(FadeIn(recap))
        self.wait(1.2)

        recap2 = Text(
            "After k steps the total cost is k! — one factor per element removed.",
            font_size=23, color=GRAY,
        )
        recap2.next_to(recap, DOWN, buff=0.25)
        self.play(FadeIn(recap2))
        self.wait(1.5)

        self.play(FadeOut(recap), FadeOut(recap2))

        # ── δ-spread definition ───────────────────────────────────────────────
        defn_title = Text("What is δ-spread?", font_size=26, color=YELLOW)
        defn_title.next_to(title, DOWN, buff=0.5)
        self.play(FadeIn(defn_title))
        self.wait(0.3)

        defn1 = Text("F is δ-spread if for every set of elements I:", font_size=23)
        defn1.next_to(defn_title, DOWN, buff=0.3)
        self.play(FadeIn(defn1))
        self.wait(0.5)

        defn_eq = MarkupText(
            '|F<sub>I</sub>|  &lt;  δ<sup>−|I|</sup> · |F|',
            font_size=28, color=YELLOW,
        )
        defn_eq.next_to(defn1, DOWN, buff=0.25)
        self.play(Write(defn_eq))
        self.wait(1.0)

        defn2 = Text(
            "No set I is contained in too large a fraction of F.",
            font_size=22, color=GRAY,
        )
        defn2.next_to(defn_eq, DOWN, buff=0.28)
        self.play(FadeIn(defn2))
        self.wait(1.2)

        defn3 = Text(
            "Each element added to I multiplies the fraction by at most δ⁻¹ < 1.",
            font_size=22, color=YELLOW,
        )
        defn3.next_to(defn2, DOWN, buff=0.22)
        self.play(FadeIn(defn3))
        self.wait(2)

        self.play(
            FadeOut(defn_title), FadeOut(defn1),
            FadeOut(defn_eq), FadeOut(defn2), FadeOut(defn3),
        )

        # ── Chain visual ──────────────────────────────────────────────────────
        chain_title = Text(
            "Adding one element to the link at a time:",
            font_size=24, color=GRAY,
        )
        chain_title.next_to(title, DOWN, buff=0.5)
        self.play(FadeIn(chain_title))
        self.wait(0.3)

        chain_levels = [
            ("F",             0.70, BLUE),
            ("F_{i₁}",       0.52, BLUE_B),
            ("F_{i₁,i₂}",   0.37, BLUE_C),
            ("F_{i₁,i₂,i₃}", 0.25, BLUE_D),
        ]
        chain_y  = -0.3
        chain_xs = [-4.5, -1.8, 0.7, 3.0]
        costs    = ["× δ⁻¹", "× δ⁻¹", "× δ⁻¹"]

        circles = []
        for (lbl, r, col), cx in zip(chain_levels, chain_xs):
            circ = Circle(
                radius=r, color=col,
                fill_color=col, fill_opacity=0.18, stroke_width=2,
            )
            circ.move_to(np.array([cx, chain_y, 0]))
            n = max(1, int(r / 0.18))
            dot_grp = VGroup(*[
                Dot(
                    point=np.array([cx + (j - (n-1)/2) * r * 0.45, chain_y, 0]),
                    radius=0.05, color=WHITE,
                )
                for j in range(n)
            ])
            lbl_mob = Text(lbl, font_size=17, color=col)
            lbl_mob.next_to(circ, DOWN, buff=0.14)
            circles.append((circ, dot_grp, lbl_mob))

        for i, (circ, dot_grp, lbl_mob) in enumerate(circles):
            self.play(Create(circ), FadeIn(dot_grp), FadeIn(lbl_mob), run_time=0.45)
            if i < len(circles) - 1:
                next_circ = circles[i + 1][0]
                arr = Arrow(
                    start=circ.get_right() + RIGHT * 0.05,
                    end=next_circ.get_left() + LEFT * 0.05,
                    color=GRAY, buff=0.0, stroke_width=2,
                    max_tip_length_to_length_ratio=0.2,
                )
                cost_mob = Text(costs[i], font_size=18, color=YELLOW)
                cost_mob.next_to(arr, UP, buff=0.1)
                self.play(GrowArrow(arr), FadeIn(cost_mob), run_time=0.35)
            self.wait(0.2)

        self.wait(0.8)

        chain_cap = Text(
            "After adding s elements to I*, the subfamily shrinks by δ⁻ˢ total.",
            font_size=23, color=YELLOW,
        )
        chain_cap.to_edge(DOWN, buff=0.55)
        self.play(FadeIn(chain_cap))
        self.wait(1.5)

        chain_cap2 = Text(
            "Fewer elements needed than Erdős-Rado because δ = C·r·log k  (not 2k).",
            font_size=22, color=GRAY,
        )
        chain_cap2.to_edge(DOWN, buff=0.4)
        self.play(ReplacementTransform(chain_cap, chain_cap2))
        self.wait(2)

        self.play(*[FadeOut(m) for m in self.mobjects])
        self.wait(0.3)

        # ════════════════════════════════════════════════════════════════════
        # ── Proof overview — diagram first, then zoom + slide ────────────────
        # ════════════════════════════════════════════════════════════════════

        title2 = Text("Proof structure (mirrors Erdős-Rado)", font_size=30)
        title2.to_edge(UP, buff=0.3)
        self.play(Write(title2))
        self.wait(0.3)

        # ── Build full diagram at screen centre ───────────────────────────────
        u_circle = Circle(
            radius=U_RADIUS,
            color=CORE_COLOR, fill_color=CORE_COLOR,
            fill_opacity=0.07, stroke_width=2.5,
        )
        u_circle.move_to(U_CENTER)
        u_label = Text("U", font_size=26, color=CORE_COLOR)
        u_label.move_to(U_CENTER + UP * 0.2)
        u_size = Text("|U| ≤ 2k", font_size=20, color=CORE_COLOR)
        u_size.next_to(u_circle, DOWN, buff=0.18)

        self.play(Create(u_circle), Write(u_label), FadeIn(u_size))

        interior_dots = [
            Dot(point=U_CENTER + off, radius=0.07, color=WHITE)
            for off in [
                LEFT * 0.55 + DOWN * 0.45,
                RIGHT * 0.25 + DOWN * 0.65,
                LEFT * 0.15 + UP * 0.15,
            ]
        ]
        self.play(*[FadeIn(d) for d in interior_dots], run_time=0.4)

        blob_specs = [
            (1.55, 0.88,  15),
            (1.55, 0.88, -10),
            (1.55, 0.88,   5),
            (1.55, 0.88,  20),
            (1.55, 0.88, -20),
        ]
        ring_blobs  = []
        ring_labels = []
        for i, (deg, name, (w, h, rot)) in enumerate(
            zip(RING_ANGLES, RING_NAMES, blob_specs)
        ):
            rad  = deg * DEGREES
            unit = np.array([np.cos(rad), np.sin(rad), 0])
            bpos = (
                POPULAR_POS + POPULAR_BLOB_OFFSET * unit
                if i in POPULAR_SETS
                else U_CENTER + BLOB_DIST * unit
            )
            blob = Ellipse(
                width=w, height=h,
                color=PETAL_COLOR, fill_color=PETAL_COLOR,
                fill_opacity=PETAL_FILL_OPACITY, stroke_width=PETAL_STROKE_WIDTH,
            )
            blob.rotate(rot * DEGREES)
            blob.move_to(bpos)
            lbl = Text(name, font_size=20).move_to(bpos)
            ring_blobs.append(blob)
            ring_labels.append(lbl)

        # Individual dots for S₅, S₆
        other_dots = []
        for deg in [175, 250]:
            rad  = deg * DEGREES
            unit = np.array([np.cos(rad), np.sin(rad), 0])
            other_dots.append(
                Dot(point=U_CENTER + SHARED_R * unit, radius=0.08, color=ORANGE)
            )

        self.play(
            *[Create(b) for b in ring_blobs],
            *[Write(l) for l in ring_labels],
            run_time=1.0,
        )
        self.play(*[FadeIn(d) for d in other_dots], run_time=0.4)
        self.wait(0.6)

        # ── Highlight I* cluster ──────────────────────────────────────────────
        # Place I* dots at POPULAR_POS — inside S₂, S₃, S₇
        I_star_offsets = [
            np.array([ 0.00,  0.00, 0]),
            np.array([ 0.14,  0.08, 0]),
            np.array([-0.12,  0.10, 0]),
            np.array([ 0.06, -0.13, 0]),
        ]
        I_star_dots = [
            Dot(point=POPULAR_POS + off, radius=0.09, color=ORANGE)
            for off in I_star_offsets
        ]
        self.play(*[FadeIn(d) for d in I_star_dots], run_time=0.4)
        self.wait(0.3)

        # Flash I* and the three popular sets
        self.play(
            *[d.animate.set_color(I_COLOR).scale(1.5) for d in I_star_dots],
            run_time=0.4,
        )
        for idx in POPULAR_SETS:
            self.play(
                ring_blobs[idx].animate.set_color(RED).set_fill(RED, opacity=0.5),
                run_time=0.2,
            )

        I_label = Text("I*", font_size=24, color=I_COLOR)
        I_label.next_to(I_star_dots[0], UP, buff=0.14)
        self.play(FadeIn(I_label))

        cap_istar = Text(
            "I* — a set of elements shared by many sets in F.",
            font_size=23, color=I_COLOR,
        )
        cap_istar.to_edge(DOWN, buff=0.4)
        self.play(FadeIn(cap_istar))
        self.wait(2)
        self.play(FadeOut(cap_istar))

        # ── Zoom in on the popular cluster and shift left ─────────────────────
        # Collect only the objects we want to keep after the zoom:
        # U circle, the 3 popular blobs + their labels, I* dots + label, u_label
        zoom_group = VGroup(
            u_circle, u_label, u_size,
            ring_blobs[0], ring_blobs[1], ring_blobs[4],
            ring_labels[0], ring_labels[1], ring_labels[4],
            *I_star_dots, I_label,
        )

        # Fade out everything NOT in the zoom group
        non_zoom = (
            [ring_blobs[2], ring_blobs[3], ring_labels[2], ring_labels[3]]
            + interior_dots + other_dots
        )
        self.play(*[FadeOut(m) for m in non_zoom], run_time=0.5)

        # Scale up slightly and move to left third of screen
        zoom_group.generate_target()
        zoom_group.target.scale(1.45).move_to(LEFT * 3.2 + DOWN * 0.15)
        self.play(MoveToTarget(zoom_group), run_time=0.9)
        self.wait(0.4)

        # ── Proof steps write in on the right ─────────────────────────────────
        STEP_L = RIGHT * 0.5
        STEP_TOP = UP * 2.1

        def rline(text, color=WHITE, ref=None, buff=0.28):
            mob = Text(text, font_size=21, color=color)
            mob.set_max_width(5.8)
            if ref is None:
                mob.move_to(STEP_L + STEP_TOP, aligned_edge=LEFT)
            else:
                mob.next_to(ref, DOWN, buff=buff)
                mob.align_to(STEP_L, LEFT)
            return mob

        lemma_lbl = rline("Main Spreadness Lemma:", color=GREEN)
        lemma_body = rline(
            "If F is δ-spread (δ = C·r·log k),",
            color=GRAY, ref=lemma_lbl, buff=0.15,
        )
        lemma_body2 = rline(
            "then F contains r disjoint sets.",
            color=GRAY, ref=lemma_body, buff=0.12,
        )
        lemma_box = SurroundingRectangle(
            VGroup(lemma_lbl, lemma_body, lemma_body2),
            color=GREEN, buff=0.18, corner_radius=0.1, stroke_width=1.8,
        )

        self.play(
            Write(lemma_lbl), run_time=0.5,
        )
        self.play(FadeIn(lemma_body), FadeIn(lemma_body2), run_time=0.4)
        self.play(Create(lemma_box))
        self.wait(0.8)

        c1 = rline(
            "Case 1: F is δ-spread  →  done.",
            color=GREEN, ref=lemma_box, buff=0.32,
        )
        self.play(Write(c1), run_time=0.5)
        self.wait(1.0)

        c2_hdr = rline("Case 2: F is NOT δ-spread", color=YELLOW, ref=c1, buff=0.28)
        self.play(Write(c2_hdr), run_time=0.5)
        self.wait(0.6)

        c2_b1 = MarkupText(
            '∃ I*  with  |F<sub>I*</sub>| ≥ δ<sup>−|I*|</sup>·|F|',
            font_size=21,
        )
        c2_b1.next_to(c2_hdr, DOWN, buff=0.18)
        c2_b1.align_to(STEP_L, LEFT)
        self.play(Write(c2_b1), run_time=0.55)
        self.wait(1.0)

        c2_b2 = rline(
            "F_{I*} meets the induction threshold for k−|I*|.",
            color=YELLOW, ref=c2_b1, buff=0.18,
        )
        self.play(Write(c2_b2), run_time=0.55)
        self.wait(1.0)

        c2_b3 = rline(
            "Induction → sunflower in F_{I*}.",
            color=GREEN, ref=c2_b2, buff=0.15,
        )
        self.play(Write(c2_b3), run_time=0.5)
        self.wait(0.8)

        c2_b4 = rline(
            "Add I* back → sunflower in F.",
            color=GREEN, ref=c2_b3, buff=0.15,
        )
        self.play(Write(c2_b4), run_time=0.5)
        self.wait(1.5)

        caveat = Text(
            "Proof of the Main Spreadness Lemma is the hard part — omitted here.",
            font_size=20, color=GRAY,
        )
        caveat.to_edge(DOWN, buff=0.4)
        self.play(FadeIn(caveat))
        self.wait(2.5)

        self.play(*[FadeOut(m) for m in self.mobjects])
        self.wait(0.3)

        # ── Final bound ───────────────────────────────────────────────────────
        title3 = Text("The Current Best Bound", font_size=34)
        title3.to_edge(UP, buff=0.4)
        self.play(Write(title3))
        self.wait(0.3)

        bound = MarkupText(
            '<span color="#6b7280">2<sup>k</sup></span>'
            '  &lt;  N(r, k)  &lt;  '
            '<span color="#22c55e">(C · r · log k)<sup>k</sup></span>',
            font_size=40,
        )
        bound.move_to(ORIGIN + UP * 0.5)
        bound_box = SurroundingRectangle(
            bound, color=GREEN, buff=0.28, corner_radius=0.12, stroke_width=2,
        )
        self.play(Write(bound))
        self.play(Create(bound_box))
        self.wait(1.0)

        attr = Text(
            "ALWZ 2020, with several independent refinements since then. Current best as of 2026.",
            font_size=21, color=GRAY,
        )
        attr.next_to(bound_box, DOWN, buff=0.4)
        self.play(FadeIn(attr))
        self.wait(1.2)

        open_note = Text(
            "The conjecture  N(r,k) < Cᵣᵏ  remains open.",
            font_size=23, color=YELLOW,
        )
        open_note.next_to(attr, DOWN, buff=0.3)
        self.play(FadeIn(open_note))
        self.wait(2.0)
        self.play(*[FadeOut(m) for m in self.mobjects])


class ReferencesPanel(Scene):
    """
    Final citations panel (TCS-style numbered references).
    """

    def construct(self):
        refs_title = Text("References", font_size=34, color=BLUE)
        refs_title.to_edge(UP, buff=0.4)

        refs = VGroup(
            Text(
                "[1] P. Erdos and R. Rado.\n"
                "Intersection theorems for systems of sets.\n"
                "J. Lond. Math. Soc. 35 (1960), 85-90.",
                font_size=18,
                color=GRAY,
            ),
            Text(
                "[2] R. Alweiss, S. Lovett, K. Wu, J. Zhang.\n"
                "Improved bounds for the sunflower lemma.\n"
                "arXiv:1908.08483 (2021); arxiv.org/abs/1908.08483.",
                font_size=18,
                color=GRAY,
            ),
            Text(
                "[3] A. Rao.\n"
                "Coding for Sunflowers.\n"
                "arXiv:1909.04774 (2020); arxiv.org/abs/1909.04774.",
                font_size=18,
                color=GRAY,
            ),
            Text(
                "[4] T. Tao.\n"
                "The sunflower lemma via Shannon entropy.\n"
                "Blog post (2020): terrytao.wordpress.com/2020/07/20/the-sunflower-lemma-via-shannon-entropy/",
                font_size=18,
                color=GRAY,
            ),
            Text(
                "[5] K. Frankston, J. Kahn, B. Narayanan, J. Park.\n"
                "Thresholds versus fractional expectation-thresholds?\n"
                "arXiv:1910.13433 (2019); arxiv.org/abs/1910.13433.",
                font_size=18,
                color=GRAY,
            ),
        ).arrange(DOWN, aligned_edge=LEFT, buff=0.18)

        refs_grp = VGroup(refs_title, refs).arrange(DOWN, aligned_edge=LEFT, buff=0.25)
        refs_grp.to_edge(LEFT, buff=0.55)
        refs_grp.to_edge(DOWN, buff=0.2)
        refs_grp.scale(0.98)

        self.play(FadeIn(refs_title))
        self.play(LaggedStart(*[FadeIn(m) for m in refs], lag_ratio=0.08), run_time=2.4)
        self.wait(5.0)

        self.play(*[FadeOut(m) for m in self.mobjects])