"""60-second animation for the polygonal pairing manuscript. Render: see README.md."""
from pathlib import Path

import numpy as np
from manim import *

from pairing import POLYGON, solve

BG, EDGE, MUTED = "#0B1020", "#5CC8FF", "#AAB4C8"
EXT, SAD, RECT = "#FFC857", "#FF6B9A", "#7CE38B"
config.background_color = BG

SHIFT = np.array([1.31, 0.21, 0.0])  # centres the polygon between title and caption
SCALE = 1.1


def pos(p):
    return SCALE * (np.array([p[0], p[1], 0.0]) + SHIFT) + 0.05 * DOWN


def rect_mob(r):
    v = [pos(p) for p in r]
    body = VMobject(color=RECT, stroke_width=4).set_points_as_corners(v + [v[0]])
    body.set_fill(RECT, opacity=0.16)
    return VGroup(body, *[Dot(p, radius=0.075, color=WHITE) for p in v])


class Family:
    """A traced path, parametrised by the distance its vertices have travelled."""

    def __init__(self, path):
        self.path = path
        step = np.linalg.norm(np.diff(path, axis=0), axis=2).sum(axis=1)
        self.d = np.concatenate([[0], np.cumsum(step)])
        self.d /= self.d[-1]

    def at(self, u):
        i = int(np.clip(np.searchsorted(self.d, u) - 1, 0, len(self.d) - 2))
        w = (u - self.d[i]) / max(self.d[i + 1] - self.d[i], 1e-12)
        return (1 - w) * self.path[i] + w * self.path[i + 1]


class Pairing(Scene):
    def construct(self):
        self.clock, self.caption = 0.0, VMobject()
        dias, arcs = solve(POLYGON)
        assert len(arcs) == 4 and sorted(a[1] for a in arcs) == [
            i for i, d in enumerate(dias) if d["kind"] == "saddle"]
        fams = [Family(a[2]) for a in arcs]
        assert Path("media/narration.wav").exists(), "run narration.py first"
        self.add_sound("media/narration.wav")

        def chord(d, width=5):
            col = SAD if d["kind"] == "saddle" else EXT
            return VGroup(Line(pos(d["p"]), pos(d["q"]), color=col, stroke_width=width),
                          Dot(pos(d["p"]), radius=0.07, color=col), Dot(pos(d["q"]), radius=0.07, color=col))

        def moving(k, tracker):
            return always_redraw(lambda: rect_mob(fams[k].at(tracker.get_value())))

        # 0-3.8  paper title
        def paper_title():
            lines = ["Extremum\u2013saddle pairing for", "polygonal rectangle families"]
            return VGroup(*[Text(x, font_size=40) for x in lines]).arrange(DOWN, buff=0.25)

        notice = VGroup(paper_title(), Text("Leo H. M. Arruda  \u00b7  December 9, 2026", font_size=26, color=MUTED)).arrange(DOWN, buff=0.6)
        self.go(FadeIn(notice), t=0.4)
        self.until(3.8)
        self.go(FadeOut(notice), t=0.3)

        # 3.8-6  title
        title = Text("Rectangles inside a polygon", font_size=40).to_edge(UP, buff=0.28)
        poly = Polygon(*[pos(p) for p in POLYGON], color=EDGE, stroke_width=5)
        corners = VGroup(*[Dot(pos(p), radius=0.06, color=EDGE) for p in POLYGON])
        self.go(Write(title), t=0.7)
        self.say("On Schwartz's Saddle Conjecture: a candidate proof", 1.2,
                 extra=[Create(poly), FadeIn(corners)])
        self.until(6)

        # 6-13  one inscribed rectangle
        u = ValueTracker(0.45)
        self.say("Put all four corners of a rectangle on the boundary", 0.6)
        r = moving(0, u)
        self.go(FadeIn(r), t=1.0)
        self.until(10)
        self.say("It is not alone: the corners can slide, keeping it a rectangle", 0.6)
        self.add(r)
        self.go(u.animate.set_value(0.75), t=2.4)
        self.until(13.4)

        # 13.4-24  to both ends of the family
        self.go(u.animate.set_value(0.2), t=3.2)
        self.say("Follow the family to one end: the rectangle flattens into a chord", 0.6)
        self.go(u.animate.set_value(0.0), t=2.0)
        c0 = chord(dias[arcs[0][0]])
        self.go(FadeIn(c0), t=0.6)
        self.until(20.6)
        self.say("The other end is a chord too", 0.5)
        self.go(u.animate.set_value(1.0), t=2.6, rate_func=smooth)
        c1 = chord(dias[arcs[0][1]])
        self.go(FadeIn(c1), t=0.6)
        self.until(25)

        # 25-33  the diameters
        r.clear_updaters()
        self.say("Such chords are called diameters. This polygon has eight stable ones.", 0.6)
        chords = [chord(d, 4) for d in dias]
        self.go(FadeOut(r), FadeOut(c0), FadeOut(c1), t=0.5)
        self.go(LaggedStart(*[FadeIn(c) for c in chords], lag_ratio=0.25), t=1.8)
        legend = VGroup(*[VGroup(Line(ORIGIN, 0.5 * RIGHT, color=c, stroke_width=6),
                                 Text(s, font_size=22, color=c)).arrange(RIGHT, buff=0.15)
                          for s, c in [("extremum (4)", EXT), ("saddle (4)", SAD)]]
                        ).arrange(DOWN, aligned_edge=LEFT, buff=0.25).move_to(5.0 * RIGHT + 1.6 * UP)
        self.go(FadeIn(legend), t=0.5)
        self.until(29)
        self.say("Extremum: the chord length is a local max or min. Saddle: it is neither.", 0.6)
        self.until(33.5)

        # 33.5-47  the four families
        self.say("Conjecture: for generic polygons, each two-ended family joins an extremum to a saddle", 0.6)
        self.go(*[c.animate.set_opacity(0.15) for c in chords], t=0.5)
        tally = VGroup()
        for k, (i, j, _, _) in enumerate(arcs):
            u = ValueTracker(0.0)
            self.go(chords[i].animate.set_opacity(1), t=0.3)
            r = moving(k, u)
            self.add(r)
            self.go(u.animate.set_value(1.0), t=2.2, rate_func=smooth)
            r.clear_updaters()
            row = Text(f"family {k + 1}:  extremum → saddle", font_size=20, color=WHITE)
            row.move_to(5.0 * RIGHT + (0.2 - 0.45 * k) * UP)
            tally.add(row)
            self.go(chords[j].animate.set_opacity(1), FadeOut(r), FadeIn(row), t=0.4)
            self.go(chords[i].animate.set_opacity(0.15), chords[j].animate.set_opacity(0.15), t=0.2)
        self.until(47)

        # 47-54.5  the idea of the proof
        old = [poly, corners, legend, tally, *chords]
        self.say("Idea of the candidate proof: give every family a direction, using determinants", 0.6,
                 extra=[FadeOut(m) for m in old])
        line = Line(4 * LEFT, 4 * RIGHT, color=RECT, stroke_width=6)
        ends = VGroup(Dot(line.get_start(), radius=0.14, color=EXT), Dot(line.get_end(), radius=0.14, color=SAD))
        labels = VGroup(Text("extremum end\nthe direction points in", font_size=22, color=EXT).next_to(ends[0], DOWN, 0.35),
                        Text("saddle end\nthe direction points out", font_size=22, color=SAD).next_to(ends[1], DOWN, 0.35))
        arrows = VGroup(*[Arrow(x * RIGHT + 0.45 * UP, (x + 1.1) * RIGHT + 0.45 * UP, buff=0, color=WHITE)
                          for x in (-3.6, -1.9, -0.2, 1.5)])
        head = Text("one family of rectangles", font_size=24, color=RECT).move_to(1.5 * UP)
        self.go(Create(line), FadeIn(ends), FadeIn(head), t=1.0)
        self.go(LaggedStart(*[GrowArrow(a) for a in arrows], lag_ratio=0.3), t=1.6)
        self.go(FadeIn(labels), t=0.6)
        self.until(51.2)
        self.say("An interval has one way in and one way out: so one end of each kind", 0.6)
        self.until(54.5)

        # 54.5-60  scope
        card = VGroup(
            paper_title(),
            Text("A candidate proof for an open dense set of simple polygons", font_size=26, color=EXT),
            Text("Leo H. M. Arruda  ·  Zenodo (v1.0): 10.5281/zenodo.25022328", font_size=24, color=MUTED),
        ).arrange(DOWN, buff=0.45)
        self.go(*[FadeOut(m) for m in [title, line, ends, labels, arrows, head, self.caption]], t=0.5)
        self.go(FadeIn(card), t=0.8)
        self.until(60)

    def go(self, *anims, t, **kw):
        self.play(*anims, run_time=t, **kw)
        self.clock += t

    def until(self, when):
        gap = when - self.clock
        assert gap > -1e-9, f"over time at {when}: {self.clock}"
        if gap > 1e-9:
            self.wait(gap)
            self.clock = when

    def say(self, text, t, extra=()):
        new = Text(text, font_size=24, color=MUTED).to_edge(DOWN, buff=0.25)
        self.go(FadeOut(self.caption), FadeIn(new), *extra, t=t)
        self.caption = new
