"""Manim Community scene: SC04 — Connected 6-Stage Learning Journey.

Renders a continuous luminous pathway (NOT six disconnected static cards):
UNDERSTAND -> VISUALISE -> EXPLORE -> IMPLEMENT -> DEBUG -> BUILD
"""
from manim import *

NAVY = "#142B3A"
TEAL = "#278F88"
GOLD = "#D8B879"
IVORY = "#F3F0E8"
SLATE = "#607581"
MINT = "#3BC49C"


class SixStagesJourney(Scene):
    def construct(self):
        self.camera.background_color = NAVY

        header = Text("HOW CODECLASSROOM TEACHES", font="Montserrat", weight=BOLD, font_size=20, color=GOLD)
        header.to_edge(UP, buff=0.45)
        sub = Text("Six Connected Stages — One Continuous Journey", font="Poppins", font_size=16, color=SLATE)
        sub.next_to(header, DOWN, buff=0.12)
        self.play(FadeIn(header, shift=DOWN * 0.15), FadeIn(sub), run_time=0.9)

        stages = [
            ("01", "UNDERSTAND", "Ask WHY before HOW"),
            ("02", "VISUALISE", "Turn logic into mental models"),
            ("03", "EXPLORE", "Change inputs & test curiosity"),
            ("04", "IMPLEMENT", "Write real code yourself"),
            ("05", "DEBUG", "Read tracebacks, find root cause"),
            ("06", "BUILD", "Ship working projects"),
        ]

        # Sinusoidal flowing path across the screen
        xs = [-5.0, -3.0, -1.0, 1.0, 3.0, 5.0]
        ys = [0.65, -0.55, 0.75, -0.45, 0.70, -0.25]
        pts = [np.array([x, y, 0.0]) for x, y in zip(xs, ys)]

        # Smooth background guide curve
        path_curve = VMobject(color=SLATE, stroke_width=3, stroke_opacity=0.38).set_z_index(-2)
        path_curve.set_points_smoothly(pts)
        self.play(Create(path_curve), run_time=1.0)

        # Glowing tracer dot that travels between stages
        tracer = Dot(pts[0], radius=0.11, color=GOLD)
        node_groups = []

        for idx, ((num, title, desc), pt) in enumerate(zip(stages, pts)):
            col = GOLD if idx in (0, 5) else (MINT if idx == 4 else TEAL)
            ring = Circle(radius=0.52, fill_color="#193647", fill_opacity=0.96, stroke_color=col, stroke_width=3.5).move_to(pt)
            ntxt = Text(num, font="Montserrat", weight=BOLD, font_size=18, color=col).move_to(pt)
            node = VGroup(ring, ntxt)

            above = (idx % 2 == 0)
            t_lbl = Text(title, font="Montserrat", weight=BOLD, font_size=18, color=IVORY)
            d_lbl = Text(desc, font="Poppins", font_size=12.5, color=SLATE)
            if above:
                t_lbl.next_to(ring, UP, buff=0.22)
                d_lbl.next_to(t_lbl, UP, buff=0.08)
            else:
                t_lbl.next_to(ring, DOWN, buff=0.22)
                d_lbl.next_to(t_lbl, DOWN, buff=0.08)

            # Segment highlight from previous node
            if idx > 0:
                seg = Line(pts[idx - 1], pt, color=TEAL if idx < 5 else GOLD, stroke_width=4.5).set_z_index(-1)
                self.play(
                    MoveAlongPath(tracer, seg),
                    Create(seg),
                    run_time=0.85,
                    rate_func=rate_functions.ease_in_out_cubic,
                )
            else:
                self.play(FadeIn(tracer, scale=0.4), run_time=0.4)

            self.play(
                GrowFromCenter(node),
                FadeIn(t_lbl, shift=UP * 0.1 if above else DOWN * 0.1),
                FadeIn(d_lbl),
                ring.animate.set_stroke(width=5),
                run_time=0.75,
            )
            # Soft pulse and calm previous highlight
            self.play(ring.animate.set_stroke(width=3.5), run_time=0.35)
            node_groups.append(VGroup(node, t_lbl, d_lbl))
            self.wait(0.65)

        # Final unified golden pulse along the entire curve
        final_banner = RoundedRectangle(
            corner_radius=0.14, width=8.6, height=0.75,
            fill_color="#1A3648", fill_opacity=0.95, stroke_color=GOLD, stroke_width=2,
        ).to_edge(DOWN, buff=0.45)
        final_txt = Text("Coding stops feeling scary — it starts feeling logical.", font="Poppins", weight=SEMIBOLD, font_size=18, color=IVORY).move_to(final_banner)

        self.play(
            path_curve.animate.set_stroke(color=GOLD, width=5, opacity=0.85),
            FadeIn(final_banner), FadeIn(final_txt),
            run_time=1.3,
        )
        self.wait(2.8)
