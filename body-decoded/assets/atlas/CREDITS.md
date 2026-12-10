# Anatomy atlas credits and licences

The body figure is drawn from two open-source atlases. Originals are in `source/`. `graves.json` and `omm.json` are converted copies (coordinates normalised, fills removed) made by `scripts/tools/build_atlas.py`.

## graves: "Human Anatomy Component System (Community)" by Ryan Graves
- Licence: Creative Commons Attribution 4.0 International (CC BY 4.0). Attribution is REQUIRED wherever the art is shown.
- Obtained via the open-source `flutter-body-atlas` repository (github.com/kit-g/flutter-body-atlas, BSD-3-Clause code), whose CREDITS.md states the artwork is based on Ryan Graves's Figma Community file and is CC BY 4.0. The licence statement is taken from that repository and the Figma Community listing should be re-checked before commercial use.
- Changes: SVG structure converted to JSON, IDs preserved, fills replaced with theme colours, line art recoloured.
- Credit line (added automatically to `caption.txt`): "Muscle chart art adapted from Ryan Graves, Human Anatomy Component System (Community), CC BY 4.0".
- Ryan Graves also sells a larger paid kit (skeleton, bones, organs). It is not included here.

## omm: "Open Muscle Map" by PerspicaciousGuy
- Licence: MIT (see `source/LICENSE-open-muscle-map.txt`). Github.com/PerspicaciousGuy/Open-Muscle-Map.
- The project documents that its muscle labels are interpretations of stylised artwork and are only partly verified against anatomy sources. This skill excludes the panel it marks as uncertain (brachialis) and restricts soleus to the back view.

## Not used on purpose
- OpenStax Anatomy and Physiology tables and images: the site's terms restrict reuse (non-commercial, share-alike, no AI ingestion without permission). Used only as a place to look facts up.

## Z-Anatomy crops (assets/atlas/zanat/, assets/anatomy-map-z.json)
Z-Anatomy (https://github.com/Z-Anatomy/Models-of-human-anatomy, commit 44ccea2), CC BY-SA 4.0, built on BodyParts3D (CC BY-SA 2.1 Japan). Baked/derived files are share-alike: credit and licence any output that uses them the same way.

Part 4 additions (elbow.json, wrist_hand.json, foot.json, chest.json, skull.json) come from the same Z-Anatomy source and commit, CC BY-SA 4.0 (BodyParts3D, CC BY-SA 2.1 Japan). They are share-alike: any post, slide or file using these renders must carry the credit line (`zart.CREDIT`) and be shared under CC BY-SA 4.0.
