# Custom art slides

Use an `art` slide when a picture explains the idea better than text. Write a small Python file for the post (save it next to the content JSON) and point the slide at it:

```json
{"type": "art", "kicker": "In motion", "title": "How a curl works", "art_file": "art-curl.py", "body": "optional caption card under the art"}
```

The file must define `draw(c, br, x, top, w, h, H)` (`H` is the helpers dict, also called `hp` in the kit examples):

- `c`: the reportlab canvas. Coordinates are bottom-left based; use `H["Y"](top_coordinate)` to convert a distance from the TOP of the slide into a canvas y.
- `br`: the theme colours: `accent`, `text`, `muted`, `bg`, `card`, `line`, `danger`, `muscle_hi`, `muscle_lo`.
- `x, top, w, h`: the box you may draw in (`top` measured from the top of the slide). Stay inside it.
- `H`: helpers: `fit` (wrapped text that shrinks to fit), `tracked`, `rrect`, `arrow`, `check_icon`, `x_icon`, `draw_figure`, `spline`, `mix`, plus constants `W`, `H`, `M` and fonts `R`, `MED`, `B`.

Ideas that work well: movement arcs with start and end positions, an origin-to-insertion line drawn on a simplified limb, a "spring" diagram for tendons, a before/after posture, a muscle chain (which muscles fire in order), a grip or stance comparison, a simple load-vs-time curve.

Rules: keep text at 22px or larger, use theme colours only, highlight with `br["accent"]`, leave breathing room, and look at the rendered slide before delivering. A working example is `assets/art-example-curl.py`.

## Diagram kit (start here)

`H["kit"]` has ready-made, theme-aware diagrams so you do not hand-draw common ideas. All are schematic: say so in the slide text, and only label what is true.

| call | use it for |
|---|---|
| `kit.origin_insertion(x, top, w, h, origin=, insertion=, muscle=, joint=)` | two bones, a joint and a muscle across it; deep muscles the figure cannot show (`assets/art-kit-supraspinatus.py`) |
| `kit.joint_arc(x, top, w, h, start_label=, end_label=, angle_from=, angle_to=, fixed=, note=)` | a movement through a range (`assets/art-kit-arm-raise.py`) |
| `kit.fibre_pattern(x, top, w, h, kind=, label=)` | fibre layout: `parallel`, `fusiform`, `unipennate`, `bipennate`, `convergent` (`assets/art-kit-fibres.py`) |
| `kit.compare_bars(x, top, w, h, items=[(label, value)], unit=, highlight=)` | comparisons, only with numbers you can cite |
| `kit.chain_flow(x, top, w, h, steps=[...], vertical=True)` | muscle chains, force paths, nerve-to-muscle signal paths |
| `kit.lever(x, top, w, h, kind=1|2|3, fulcrum=, effort=, load=, note=)` | biomechanics: class 1, 2, 3 levers; a curl is class 3 (`assets/art-kit-lever.py`) |
| `kit.cross_section(x, top, w, h, parts=[(label, share)])` | limb compartments (schematic, not to scale) |

A kit-only art file is three lines:

```python
def draw(c, br, x, top, w, h, hp):
    hp["kit"].origin_insertion(x, top, w, h, origin="...", insertion="...", muscle="...", joint="...")
```
