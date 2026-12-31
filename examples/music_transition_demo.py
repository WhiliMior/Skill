"""Synthetic counterexamples for simultaneous music layers. No audio or external data.

The score editor has explicitly approved one repeating three-bar design, simple
meter, constant quarter-note tempo, with both sources meant to play the SAME
position in the form. These are exact arithmetic examples for that one contract.
A passing check asks for listening. It never grants musical approval.
"""
from dataclasses import dataclass, replace
from fractions import Fraction as Q


@dataclass(frozen=True)
class Position:
    bpm: int
    quarters_per_bar: int
    bars: int
    cursor_s: Q
    first_downbeat_s: Q
    form: str

    def phase(self):
        """Allow a pickup before the declared downbeat. Return a location in quarters."""
        period = self.quarters_per_bar * self.bars
        return ((self.cursor_s - self.first_downbeat_s) * self.bpm / 60) % period


def inspect(old, new):
    for p in (old, new):
        if min(p.bpm, p.quarters_per_bar, p.bars) <= 0 or min(p.cursor_s, p.first_downbeat_s) < 0:
            return "invalid"
    if (old.bpm, old.quarters_per_bar, old.bars) != (new.bpm, new.quarters_per_bar, new.bars):
        return "different-grid"
    if not old.form or old.form != new.form:
        return "unapproved-pair"
    if old.phase() % 1 != new.phase() % 1:
        return "displaced-pulse"
    if old.phase() != new.phase():
        return "different-bar-position"
    return "listen"


def main():
    # At 100 quarter notes per minute each bar lasts 1.8 seconds here.
    a = Position(100, 3, 3, Q("1.8"), Q(0), "blue")
    b = replace(a, cursor_s=Q("2.1"), first_downbeat_s=Q(".3"))
    cases = [
        ("counted pickup", b, "listen"),
        ("full loop later", replace(b, cursor_s=Q("7.5")), "listen"),
        ("ignored pickup", replace(b, first_downbeat_s=Q(0)), "displaced-pulse"),
        ("same beat in wrong bar", replace(b, cursor_s=Q("3.9")), "different-bar-position"),
        ("same clock, unknown harmony", replace(b, form=""), "unapproved-pair"),
        ("different meter", replace(b, quarters_per_bar=2), "different-grid"),
        ("other tempo", replace(b, bpm=120), "different-grid"),
        ("invalid period", replace(b, bars=0), "invalid"),
    ]
    for name, candidate, expected in cases:
        result = inspect(a, candidate)
        if result != expected:
            raise AssertionError((name, expected, result))
        print(name, "->", result)


if __name__ == "__main__":
    main()
