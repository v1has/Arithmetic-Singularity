# Shared fate
A creative experiment, December 2026: two ways into a world made only of one rule, *sort the digits, then subtract*. Open `index.html`; there is nothing to build. The research it grew from is frozen at commit `d3975d6`.

![Four views: two cloths and two places in the hollow](gallery.jpg)

## The two rooms
- **Cloth.** Every place wears the colour of the place it will be in after *n* steps. Your brush marks a future, so it marks every place that shares it. "Let it fall" runs the rule forwards and the ornament turns back into the drawing that made it. Where that drawing stays faint, nothing ever arrives: those futures have no past. Tap a place to hear it fall.
- **Hollow.** Pick a hole. Every number that ever falls into it is cut away, one colour per step. The walls are the numbers that never fall. "Obey the law" applies the rule to where you stand: space creases along its mirrors, and you are one step nearer. At a number that the rule leaves alone, this can go on for ever.
- **The law map** (corner) changes the rule itself: across, a middle digit fades in; up, the base grows without end. Its picture is computed: each spot shows where one fixed place ends up under that law.

## Why it works
Sorting is a mirror, and subtracting the reverse is a second fold that stretches by at most two. Repeated folding is what kaleidoscopes and folding fractals do, so Kaprekar's routine already is a pattern maker. Nothing had to be added.

## What is derived and what is chosen
| Derived from the rule | Chosen by us |
|---|---|
| Every position, fold, shape, repeat and seam | Reading the rule between whole numbers |
| Exact Kaprekar arithmetic at whole numbers in base ten, borrows included | The fading middle digit (only none and full are real digits) |
| Which places share a future; which futures have no past | Mirrors beyond the edge of the map |
| Which step cuts each wall; how many steps you are from the hole | A round hole, and its size |
| The octave: one step at most doubles a distance | Colours, light, haze, brush, scale of notes, timing |

## Four sketches, and what became of them
In `sketches/`. They ignore some borrows and are kept as they were.
| Sketch | Verdict |
|---|---|
| `echo` | Became the cloth. A few marks turn into woven pattern without any being designed |
| `hollow` | Became the hollow. It looked like paper cut-outs, not outer space, so we followed that |
| `choir` (clock laws settling into rhythm) | The picture was notation. We kept the idea of hearing convergence |
| `rope` (10,000 fates merging) | Handsome, but a chart. Dropped |

## Prior work
Folding fractals: [Knighty, 2010](https://www.fractalforums.com/sierpinski-gasket/kaleidoscopic-(escape-time-ifs)/120), and [Christensen's articles](https://blog.hvidtfeldts.net/index.php/2011/08/distance-estimated-3d-fractals-iii-folding-space/) on drawing them. Points that never fall into a hole: open dynamical systems, for example [this paper](https://arxiv.org/pdf/1710.06491). A brief search found no earlier use of digit sorting as the fold. That is weak evidence and not a claim of novelty.

## Checks
```
node worlds/test/law.test.js gl     # 355,951 numbers against real arithmetic; graphics card against the script
node worlds/test/hands.js           # draws, taps, falls, obeys, walks and carves in a real browser (needs Playwright)
node worlds/test/phone.js           # smoothness on a simulated phone; speed.js gives the cost per pixel
node worlds/test/rays.js            # walls drawn in the hollow against a slow, tiny-step march
```
The cloth on screen agrees with a direct calculation at every sampled place. From 40 random places, obeying reached the hole in exactly the number of steps shown.

## Fix of 26 December
On a phone the hollow took seconds per frame. Sharpness was never lowered when a frame took over half a second, and frames queued up. Now the picture adapts at once, a frame is sent only when the last one is finished, and each pixel costs about a fifth. On a simulated phone without a graphics card: 0.2 to 18 frames a second. The first version also drew walls that are not there, where rays stalled at borrow seams; that is fixed too.

## Limits
- Very thin gaps are drawn closed: in the ray check no ray passed through a wall, but many stopped at passages the slow march could still squeeze through, most often in base ten. While moving, the picture is coarser still.
- Tested in Chromium with software rendering only: not on a real graphics card, Safari or Firefox. The phone checks are simulated. The picture gets coarser while moving on slow machines and sharpens when still.
- The sound has not been judged by ear.
- In the hollow, safe step lengths come from sampling the rule's stretch, not from a proof, so a thin wall could occasionally be missed.
- Zoom ends near a millionth of the map, where the graphics card runs out of digits.
