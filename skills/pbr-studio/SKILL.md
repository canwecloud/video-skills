---
name: pbr-studio
description: Build product-style 3D reels in a real-looking room, with physically based (PBR) wood, metal, paint and fabric, refracting glass cards, a blurred background and a layout check. Use when a video looks flat, plastic or messy, when the background needs work, or when the user asks for PBR, glass, a studio look or better 3D.
---

# PBR studio

`studio.js` gives a three.js scene four things that flat 3D lacks: light with a direction, materials with fine detail, a background with depth, and glass that bends what is behind it. It is made for pages that draw one frame at a time with `window.seek(t)`.

Working example: `productions/0tech-ai/2026-12-30-old-phone/src/`.

## Start

```bash
skills/video-studio/scripts/setup.sh ui-kit     # fonts, esbuild
cd skills/pbr-studio && npm i                   # three, CC0 lighting maps
```

```js
import { THREE, studio, deskRoom, material, box, smooth } from 'pbr-studio'
import hdri from '@pmndrs/assets/hdri/studio.exr'
const st = await studio({ canvas, hdri, shift: 175, blur: 17 }), room = deskRoom(st)
st.scene.add(box(9, .3, 4.6, .06, material('wood', 0xc48a55, { repeat: [1.6, .9] }), 0, -.15, 0))
const title = st.card('title', 920, 230, (x, w) => { /* draw text on a 2D canvas */ })
window.seek = t => { st.begin(); room.paint(0x2f66ff); title.at(540, 285); st.render() }
```

Then `scripts/build.sh PATH/main.js`, and render with `skills/video-studio/ui-kit/render.cjs`. Without a graphics card a 60 fps video takes about 30 minutes for 24 seconds, so check stills first and add `--frames DIR`: a stopped render then continues where it was.

## What is in it

| Need | Use |
|---|---|
| Wood, plaster, fabric, metal, paint, plastic, ceramic, rubber | `material(name, colour, { repeat })` |
| Brighter reflections on chosen metal | `st.shine(1.1, gold, chrome)` |
| Background room with shelves, lamps and LED strips | `deskRoom(st)`, then `room.paint(colour)` in each scene |
| Glass card with text | `st.card(name, width, height, draw)`, then `card.at(x, y, scale)` in video pixels |
| Low-poly model with ugly facets | `smooth(model, 1.15)` |
| Room for captions under the scene | `shift`: moves the 3D picture up by that many pixels |

## Layout: one job for each area

| Area (1080 x 1920) | Holds |
|---|---|
| y 145–430 | One glass title: a big line and a small line |
| x 750–1020, y 450–980 | Up to three small fact cards |
| y 430–1430 | Characters and products, standing on the desk |
| y 1440–1550 | Captions |
| below 1560 | Desk front only. Instagram covers it |

Check it before every full render:

```bash
node skills/pbr-studio/scripts/check_layout.cjs PATH/index.html --step 0.3
```

It opens the page, reads `window.LAYOUT(t)` through the whole video, and lists text that leaves the safe area, overlaps other text, or covers a character. It exits with 1 if it finds a problem. It measures boxes, not exact shapes, so look at the still before you move something. It cannot see that an object hides part of a screen: check stills for that. Let `seek(t, draw = true)` skip `st.render()` and call `seek(t, false)` in `LAYOUT`: the check needs positions only, and takes seconds instead of minutes. Give a payoff (a price that drops, a reveal) at least 0.6 s on screen; add a short pause in the voice if the words leave less.

GSAP works in the same scene: `import { gsap } from 'gsap'` (`build.sh` finds it in the UI kit). Example with a headline, a microphone that turns into a pointer on a 3D monitor and a crossed-out price: `productions/0tech-ai/2026-12-31-opensky/src/main.js`.

## Rules that made the difference

1. Metal is 0 or 1, never between. Painted metal counts as paint.
2. Roughness always has some variation. One flat value looks like plastic.
3. Key light about three times the fill, plus a rim light in the colour of the room.
4. Keep the room darker than the subject. If colours look washed out, lower `environmentIntensity` first.
5. Glass needs something behind it. On a flat colour it looks like grey plastic.
6. Put a dark tint under text on glass, so white text stays readable.
7. Round every edge a little, so it catches light.
8. Anything important on a background screen goes in the part that nothing covers.
9. A hand or prop enters and leaves without crossing the character.

## Credits

The material values, light ratios and glass rules follow guides found through [awesome-claude-video-skills](https://github.com/zhuyansen/awesome-claude-video-skills): [staryone/motlab](https://github.com/staryone/motlab) (lighting and materials) and [WoYun520/codefilm-studio](https://github.com/WoYun520/codefilm-studio) (glass). No code was copied. Lighting maps: `@pmndrs/assets` (CC0). three.js is MIT.
