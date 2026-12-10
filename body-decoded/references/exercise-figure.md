# Exercise figure (scripts/mannequin.py)

One tested script draws the person for exercise slides. Never rebuild a figure in the chat.

**Look:** a see-through body (tinted fill, bright outline). The bone line, joint dots, the far leg and the highlighted muscle all show through it. The previous pose appears as a faint outline, a dashed arrow follows the moving joint to its next position, and the knee/hip/elbow bend is marked in degrees. Equipment is drawn end-on and to scale (a 450 mm plate).

**Exercises built in:** `back_squat`, `deadlift`, `biceps_curl`, `overhead_press`, `push_up` (push-up stacks its frames top to bottom so the figure stays large). Muscles: `quadriceps`, `gluteus_maximus`, `hamstrings`, `biceps`, `deltoid`, `pectoralis_major`, `erector_spinae`.

**Use in an `art` slide** (copy `assets/art-example-squat.py`):

```python
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "scripts"))  # adjust to where the file sits
import mannequin
def draw(c, br, x, top, w, h, hp):
    mannequin.sequence(c, br, x, top, w, h, hp, "deadlift", frames=["start", "mid", "lockout"], muscle="gluteus_maximus")
```

One frame per slide is also fine: pass `frames=["bottom"]` and make the slide a close-up. Preview alone: `python scripts/mannequin.py back_squat out.png --frames stand,bottom --muscle hamstrings`.

**Adding an exercise or muscle:** add poses to `exercises()` (angles use the convention in the module docstring; the planted ankle keeps feet on the floor) and landmarks to `MUSCLES`, then run `python scripts/mannequin.py --selftest`. Every new pose is checked for exact segment lengths, feet on the floor, bar position and muscle length. A new exercise is not usable until that passes AND you have looked at the render.

**Honesty:** the muscle is an approximate spindle between landmarks, not a dissection. Keep the words "Simplified illustration" in the slide caption. Say "the quads" are highlighted, never an exact fibre.

**Anatomy crops vs the figure:** use `exercise_figure.py` (Z-Anatomy crops) to show the real muscle and bone in each phase; use `mannequin.py` to show the whole body posture. A good exercise post uses both.
