"""Manim Community scene: SC06 — Python Flagship Learning Roadmap."""
from manim import *

NAVY = "#142B3A"
TEAL = "#278F88"
GOLD = "#D8B879"
IVORY = "#F3F0E8"
SLATE = "#607581"
MINT = "#3BC49C"


class PythonRoadmapScene(Scene):
    def construct(self):
        self.camera.background_color = NAVY

        kicker = Text("FLAGSHIP PROGRAMME: PYTHON", font="Montserrat", weight=BOLD, font_size=20, color=GOLD).to_edge(UP, buff=0.42)
        sub = Text("From Beginner to Builder — Step by Step", font="Poppins", font_size=16, color=SLATE).next_to(kicker, DOWN, buff=0.1)
        self.play(FadeIn(kicker), FadeIn(sub), run_time=0.8)

        milestones = [
            ("01", "Foundations", "Variables, memory & data types"),
            ("02", "Logic & Flow", "Conditions, loops & thinking"),
            ("03", "Data Structures", "Lists, dicts, sets & tuples"),
            ("04", "Functions & OOP", "Reusable, clean architecture"),
            ("05", "Files & Debugging", "Tracebacks, errors & databases"),
            ("06", "Real Projects", "Automation scripts & real tools"),
        ]

        cards = VGroup()
        positions = [
            LEFT * 4.0 + UP * 0.85, ORIGIN + UP * 0.85, RIGHT * 4.0 + UP * 0.85,
            LEFT * 4.0 + DOWN * 1.15, ORIGIN + DOWN * 1.15, RIGHT * 4.0 + DOWN * 1.15,
        ]
        for i, ((num, title, desc), pos) in enumerate(zip(milestones, positions)):
            col = GOLD if i == 5 else (MINT if i == 4 else TEAL)
            box = RoundedRectangle(corner_radius=0.14, width=3.55, height=1.45,
                                   fill_color="#183446", fill_opacity=0.95, stroke_color=col, stroke_width=2.5).move_to(pos)
            ntxt = Text(num, font="Montserrat", weight=BOLD, font_size=20, color=col).next_to(box.get_top(), DOWN, buff=0.22).align_to(box.get_left() + RIGHT * 0.25, LEFT)
            ttxt = Text(title, font="Montserrat", weight=BOLD, font_size=18, color=IVORY).next_to(ntxt, RIGHT, buff=0.18)
            dtxt = Text(desc, font="Poppins", font_size=13, color=SLATE).next_to(box.get_center(), DOWN, buff=0.12)
            cards.add(VGroup(box, ntxt, ttxt, dtxt))

        arrows = VGroup(
            Arrow(cards[0].get_right(), cards[1].get_left(), color=TEAL, buff=0.08, stroke_width=3),
            Arrow(cards[1].get_right(), cards[2].get_left(), color=TEAL, buff=0.08, stroke_width=3),
            Arrow(cards[2].get_bottom(), cards[3].get_top(), color=SLATE, buff=0.12, stroke_width=2.2),
            Arrow(cards[3].get_right(), cards[4].get_left(), color=MINT, buff=0.08, stroke_width=3),
            Arrow(cards[4].get_right(), cards[5].get_left(), color=GOLD, buff=0.08, stroke_width=3),
        )

        self.play(FadeIn(cards[0], shift=UP * 0.2), run_time=0.6)
        for i in range(5):
            self.play(Create(arrows[i]), FadeIn(cards[i + 1], shift=UP * 0.2), run_time=0.75)
            self.wait(0.45)

        self.play(cards[5][0].animate.set_stroke(GOLD, width=5), run_time=0.8)
        self.wait(2.8)
