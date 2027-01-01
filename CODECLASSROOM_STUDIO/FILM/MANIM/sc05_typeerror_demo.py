"""Manim Community scene: SC05 — Real Python TypeError Memory Visualization.

Visually explains WHY `message = "Age: " + age` fails with TypeError when
age = 16 (int), and HOW `str(age)` creates a string copy `"16"` so both
types match and concatenate cleanly into "Age: 16".
"""
from manim import *

NAVY = "#142B3A"
TEAL = "#278F88"
GOLD = "#D8B879"
IVORY = "#F3F0E8"
SLATE = "#607581"
CORAL = "#E05A5A"
MINT = "#3BC49C"


class TypeErrorDemoScene(Scene):
    def construct(self):
        self.camera.background_color = NAVY

        title = Text("INSIDE PYTHON MEMORY — WHY TypeError HAPPENS", font="Montserrat", weight=BOLD, font_size=19, color=GOLD)
        title.to_edge(UP, buff=0.42)
        rule = Line(LEFT * 4.2, RIGHT * 4.2, color=GOLD, stroke_width=2).next_to(title, DOWN, buff=0.1)
        self.play(FadeIn(title), Create(rule), run_time=0.8)

        # Code line display at top
        code_panel = RoundedRectangle(
            corner_radius=0.12, width=9.4, height=1.15,
            fill_color="#0D1D28", fill_opacity=0.98, stroke_color=SLATE, stroke_width=1.8,
        ).move_to(UP * 2.0)
        code_txt = Text('age = 16    |    message = "Age: " + age', font="JetBrains Mono", font_size=22, color=IVORY).move_to(code_panel)
        self.play(FadeIn(code_panel), Write(code_txt), run_time=1.2)
        self.wait(0.8)

        # Two distinct typed memory boxes
        str_box = RoundedRectangle(corner_radius=0.16, width=3.5, height=2.0, fill_color="#163B43", fill_opacity=0.96, stroke_color=TEAL, stroke_width=4).move_to(LEFT * 2.9 + DOWN * 0.25)
        str_type = Text("type: str (text)", font="JetBrains Mono", weight=BOLD, font_size=15, color=TEAL).next_to(str_box.get_top(), DOWN, buff=0.22)
        str_val = Text('"Age: "', font="JetBrains Mono", weight=BOLD, font_size=34, color=IVORY).move_to(str_box.get_center() + DOWN * 0.15)
        str_grp = VGroup(str_box, str_type, str_val)

        int_box = RoundedRectangle(corner_radius=0.16, width=3.5, height=2.0, fill_color="#3A2F1F", fill_opacity=0.96, stroke_color=GOLD, stroke_width=4).move_to(RIGHT * 2.9 + DOWN * 0.25)
        int_type = Text("type: int (number)", font="JetBrains Mono", weight=BOLD, font_size=15, color=GOLD).next_to(int_box.get_top(), DOWN, buff=0.22)
        int_val = Text("16", font="JetBrains Mono", weight=BOLD, font_size=40, color=IVORY).move_to(int_box.get_center() + DOWN * 0.15)
        int_grp = VGroup(int_box, int_type, int_val)

        plus = Text("+", font="Montserrat", weight=BOLD, font_size=48, color=IVORY).move_to(DOWN * 0.25)

        self.play(FadeIn(str_grp, shift=RIGHT * 0.3), FadeIn(int_grp, shift=LEFT * 0.3), FadeIn(plus), run_time=1.3)
        self.wait(1.0)

        # Attempt concatenation -> TypeError flash!
        err_ring = Circle(radius=0.65, color=CORAL, stroke_width=5).move_to(plus)
        err_banner = RoundedRectangle(corner_radius=0.12, width=10.6, height=0.82, fill_color="#381A1F", fill_opacity=0.96, stroke_color=CORAL, stroke_width=2.5).to_edge(DOWN, buff=0.48)
        err_msg = Text('TypeError: can only concatenate str (not "int") to str', font="JetBrains Mono", weight=BOLD, font_size=18, color=CORAL).move_to(err_banner)

        self.play(
            str_grp.animate.shift(RIGHT * 0.45),
            int_grp.animate.shift(LEFT * 0.45),
            plus.animate.set_color(CORAL),
            Create(err_ring),
            FadeIn(err_banner), FadeIn(err_msg),
            run_time=0.8,
        )
        # Rebound apart
        self.play(
            str_grp.animate.shift(LEFT * 0.45),
            int_grp.animate.shift(RIGHT * 0.45),
            FadeOut(err_ring),
            run_time=0.5,
        )
        self.wait(2.2)

        # Introduce str(age) conversion bridge!
        new_code = Text('age = 16    |    message = "Age: " + str(age)', font="JetBrains Mono", font_size=22, color=MINT).move_to(code_panel)
        bridge_lbl = Text("str(age) converts copy → text", font="Poppins", weight=SEMIBOLD, font_size=16, color=GOLD).next_to(int_box, UP, buff=0.22)
        conv_box = RoundedRectangle(corner_radius=0.16, width=3.5, height=2.0, fill_color="#163B43", fill_opacity=0.96, stroke_color=MINT, stroke_width=4).move_to(int_box.get_center())
        conv_type = Text("type: str (text)", font="JetBrains Mono", weight=BOLD, font_size=15, color=MINT).next_to(conv_box.get_top(), DOWN, buff=0.22)
        conv_val = Text('"16"', font="JetBrains Mono", weight=BOLD, font_size=34, color=IVORY).move_to(conv_box.get_center() + DOWN * 0.15)
        conv_grp = VGroup(conv_box, conv_type, conv_val)

        self.play(
            Transform(code_txt, new_code),
            FadeOut(err_banner), FadeOut(err_msg),
            FadeIn(bridge_lbl, shift=DOWN * 0.15),
            run_time=1.0,
        )
        self.play(Transform(int_grp, conv_grp), plus.animate.set_color(MINT), run_time=1.2)
        self.wait(1.0)

        # Snap together cleanly -> Verified output!
        result_box = RoundedRectangle(corner_radius=0.18, width=6.6, height=1.55, fill_color="#143D37", fill_opacity=0.98, stroke_color=MINT, stroke_width=4).move_to(DOWN * 0.25)
        result_lbl = Text('Output:  Age: 16', font="JetBrains Mono", weight=BOLD, font_size=36, color=IVORY).move_to(result_box)
        ok_banner = RoundedRectangle(corner_radius=0.12, width=8.4, height=0.78, fill_color="#143D37", fill_opacity=0.96, stroke_color=MINT, stroke_width=2.2).to_edge(DOWN, buff=0.48)
        ok_msg = Text("✓ Both types match — Mental model unlocked!", font="Poppins", weight=SEMIBOLD, font_size=19, color=MINT).move_to(ok_banner)

        self.play(
            FadeOut(bridge_lbl),
            FadeOut(plus),
            Transform(VGroup(str_grp, int_grp), VGroup(result_box, result_lbl)),
            FadeIn(ok_banner), FadeIn(ok_msg),
            run_time=1.3,
        )
        self.wait(3.0)
