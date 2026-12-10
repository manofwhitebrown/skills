def draw(c, br, x, top, w, h, hp):
    hp["kit"].lever(x, top, w, h, kind=3, fulcrum="Elbow joint", effort="Biceps pulls here", load="Weight in the hand",
                    note="Schematic: forces and distances are not to scale")
