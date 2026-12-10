"""Exercise slide: three see-through frames of a back squat with the quadriceps lit.
Swap "back_squat" for deadlift / biceps_curl / overhead_press / push_up, and `muscle=` for any key of mannequin.MUSCLES."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "scripts"))
import mannequin


def draw(c, br, x, top, w, h, hp):
    mannequin.sequence(c, br, x, top, w, h, hp, "back_squat", frames=["stand", "mid", "bottom"], muscle="quadriceps")
