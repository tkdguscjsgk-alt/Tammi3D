"""A worked example for one drawing only. No shared character template."""
from tammi3d.atelier.weave import begin

import arms
import crown
import outfit
import portrait


def sculpt(width, height):
    if (width, height) != (1024, 1536):
        raise ValueError("Pipra uses a 1024 by 1536 canvas. Author a new design for other art.")
    begin(width, height, origin=512, spine=780, hips=920)
    arms.create()
    art = portrait.create()
    crown.create()
    outfit.create()
    return dict(name="Pipra", floor=1528, metres_per_pixel=.001, line=2.1, art=art)
