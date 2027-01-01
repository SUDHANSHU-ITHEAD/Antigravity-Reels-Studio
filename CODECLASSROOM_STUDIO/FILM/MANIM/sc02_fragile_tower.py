"""Manim Community scene: SC02 — Fragile Copy-Paste Tower vs Interlocked Mental Model."""
from manim import *

NAVY = "#142B3A"
TEAL = "#278F88"
GOLD = "#D8B879"
IVORY = "#F3F0E8"
SLATE = "#607581"
CORAL = "#E05A5A"
MINT = "#3BC49C"


class FragileTowerScene(Scene):
    def construct(self):
        self.camera.background_color = NAVY

        # Title accent
        kicker = Text("THE REALITY OF LEARNING", font="Montserrat", weight=BOLD, font_size=18, color=GOLD)
        kicker.to_edge(UP, buff=0.45)
        rule = Line(LEFT * 2.2, RIGHT * 2.2, color=GOLD, stroke_width=2).next_to(kicker, DOWN, buff=0.12)
        self.play(FadeIn(kicker, shift=DOWN * 0.15), Create(rule), run_time=0.9)

        # Left column: Copy-Paste Tower
        left_title = Text("COPY-PASTE HABIT", font="Montserrat", weight=BOLD, font_size=22, color=CORAL)
        left_title.move_to(LEFT * 3.4 + UP * 2.0)
        self.play(FadeIn(left_title), run_time=0.6)

        labels = ["COPY SNIPPET", "PASTE LINE", "RUN TUTORIAL", "MEMORIZE SYNTAX", "HOPE IT WORKS"]
        blocks = VGroup()
        for i, lbl in enumerate(labels):
            rect = RoundedRectangle(corner_radius=0.1, width=3.3, height=0.62,
                                    fill_color="#1D3849", fill_opacity=0.95,
                                    stroke_color=SLATE if i > 0 else CORAL, stroke_width=2)
            txt = Text(lbl, font="Poppins", font_size=15, color=IVORY)
            blk = VGroup(rect, txt).move_to(LEFT * 3.4 + DOWN * 1.55 + UP * i * 0.72)
            blocks.add(blk)

        self.play(LaggedStart(*[FadeIn(b, shift=DOWN * 0.3) for b in blocks], lag_ratio=0.18), run_time=1.8)
        self.wait(0.8)

        # Divider
        divider = DashedLine(UP * 2.1, DOWN * 2.1, color=SLATE, stroke_width=1.5, dash_length=0.12)
        self.play(Create(divider), run_time=0.5)

        # Right column: Mental Model System
        right_title = Text("MENTAL MODEL", font="Montserrat", weight=BOLD, font_size=22, color=MINT)
        right_title.move_to(RIGHT * 3.4 + UP * 2.0)
        self.play(FadeIn(right_title), run_time=0.6)

        nodes = VGroup()
        node_specs = [
            ("CONCEPT", RIGHT * 3.4 + UP * 0.95, TEAL),
            ("LOGIC", RIGHT * 2.1 + DOWN * 0.55, GOLD),
            ("PATTERN", RIGHT * 4.7 + DOWN * 0.55, MINT),
            ("DEBUG", RIGHT * 3.4 + DOWN * 1.65, TEAL),
        ]
        for label, pos, col in node_specs:
            circ = Circle(radius=0.62, fill_color="#1A3546", fill_opacity=0.95, stroke_color=col, stroke_width=3)
            txt = Text(label, font="Poppins", weight=SEMIBOLD, font_size=13, color=IVORY)
            nodes.add(VGroup(circ, txt).move_to(pos))

        edges = VGroup(
            Line(nodes[0].get_center(), nodes[1].get_center(), color=TEAL, stroke_width=2.5),
            Line(nodes[0].get_center(), nodes[2].get_center(), color=GOLD, stroke_width=2.5),
            Line(nodes[1].get_center(), nodes[2].get_center(), color=SLATE, stroke_width=2),
            Line(nodes[1].get_center(), nodes[3].get_center(), color=TEAL, stroke_width=2.5),
            Line(nodes[2].get_center(), nodes[3].get_center(), color=MINT, stroke_width=2.5),
        )
        self.play(Create(edges), LaggedStart(*[GrowFromCenter(n) for n in nodes], lag_ratio=0.18), run_time=1.8)
        self.wait(1.0)

        # Introduce 1 tiny requirement change -> left tower collapses, right adapts!
        change_tag = VGroup(
            RoundedRectangle(corner_radius=0.12, width=4.1, height=0.55, fill_color=CORAL, fill_opacity=0.2, stroke_color=CORAL, stroke_width=2),
            Text("⚡ 1 Small Requirement Change", font="Poppins", weight=SEMIBOLD, font_size=15, color=CORAL),
        ).to_edge(DOWN, buff=0.45)
        self.play(FadeIn(change_tag, shift=UP * 0.2), run_time=0.7)

        # Shake and collapse left tower
        collapse_anims = [
            blocks[0].animate.shift(LEFT * 0.6 + DOWN * 0.35).rotate(-0.18),
            blocks[1].animate.shift(RIGHT * 0.45 + DOWN * 0.65).rotate(0.24),
            blocks[2].animate.shift(LEFT * 0.9 + DOWN * 1.15).rotate(-0.36),
            blocks[3].animate.shift(RIGHT * 0.7 + DOWN * 1.65).rotate(0.42),
            blocks[4].animate.shift(LEFT * 0.35 + DOWN * 2.1).rotate(-0.55),
        ]
        # Right side glows smoothly
        pulse_anims = [
            nodes[0][0].animate.set_stroke(GOLD, width=5),
            nodes[3][0].animate.set_stroke(MINT, width=5),
        ]
        self.play(*collapse_anims, *pulse_anims, run_time=1.5, rate_func=rate_functions.ease_in_out_cubic)
        self.wait(1.5)

        # Closing realization caption
        insight = Text("Syntax breaks. Thinking adapts.", font="Montserrat", weight=BOLD, font_size=30, color=GOLD)
        insight.move_to(ORIGIN + DOWN * 0.05)
        bg_box = RoundedRectangle(corner_radius=0.15, width=7.2, height=1.1, fill_color=NAVY, fill_opacity=0.92, stroke_color=GOLD, stroke_width=2)
        bg_box.move_to(insight)
        self.play(
            blocks.animate.set_opacity(0.22),
            edges.animate.set_opacity(0.3),
            nodes.animate.set_opacity(0.3),
            FadeIn(bg_box), FadeIn(insight, scale=0.92),
            run_time=1.1,
        )
        self.wait(2.8)
