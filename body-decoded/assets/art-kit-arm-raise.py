def draw(c, br, x, top, w, h, hp):
    hp["kit"].joint_arc(x, top, w, h, start_label="Arm by your side", end_label="Arm lifted out to the side", angle_from=0, angle_to=100,
                        fixed="Trunk", note="Simplified side-on diagram")
