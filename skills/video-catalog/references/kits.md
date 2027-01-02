# The 18 kits

Checked on 2 January 2027 in a Linux container without a graphics card. **Ran** = it made real frames there. "Licence not stated" = fine for your own videos, do not re-publish the files.

General setup: Node 22+, Python 3, ffmpeg with libx264, Chrome. When the kit cannot start Chrome as root, point `CHROME_PATH` at a two-line script that runs Chrome with `--no-sandbox`.

## Ready to render

### fern-style
3D documentary shorts: blank mannequins, dark sets, red accents, typewriter stamps, evidence board. 9:16, 30 fps.
- **Ran:** three stills in 4 s. `npm i` in `engine/`, then `node engine/render.mjs projects/antwerp/shotlist.json --stills 0:2,2:2`
- 10 scene types. A new kind of place needs a new scene in `engine/fern.js`. Voice comes from you.
- By zesh (@zeshflow), MIT. Our skill `true-tech-story` is built on it, with tech scenes added.

### ghost-cutaway
The ground is cut open and something sinks, hides or changes. Music and sound effects are generated. 9:16.
- **Ran:** stills at half size. `python3 scripts/render.py blueprints/school_bus_bunker.json out.mp4 --scale 0.5 --stills 14,22` (needs `playwright` and `numpy`)
- 7 blueprints; a new story is a new JSON file, explained in `SPEC.md`. Simple shapes, so it lives on the idea and the captions.
- Licence not stated; three.js MIT and fonts OFL inside.

### history-shorts
Cartoon people drawn in code, free local voice, word captions. 12 to 60 s, 9:16.
- **Ran:** stills at half size, without its voice. In `template/`: `npm i`, then `npx remotion still src/index.ts Short out/x.png --frame=60 --scale=0.5 --props='{"mute":true}'`
- The voice and timing need `setup.sh` (about 3 GB) and Python 3.10 to 3.12. New topics need new scenes drawn in code.
- Licence not stated. Remotion is free for people and companies of up to 3; bigger companies pay.

### paper-collage-film
Real 3D paper: newsprint cut-outs, torn edges, one colour hero, a camera that dives through holes.
- **Ran** on 30 December, vertical with `W=1080 H=1920`, about 8 s a still here. `new.sh` makes the project, `node scripts/cap.cjs still ...` the frames.
- Wide by default: pull the camera back for vertical. The bundled people are dressed for 1900 to 1915. Each photo you add has its own licence.
- By @Aygramm_. Own and paid films are fine; do not resell the skill.

### ricksclips-style
2D bean-head characters in an inked 3D world, one flying camera. Strong notes on hooks and scripts in `docs/`.
- **Ran** on 30 December, 3 frames, 2 s a frame. Starts from `tools/new_project.py`; voice needs an ElevenLabs key.
- Its `setup.sh` downloads another MIT project. `reference/` holds frames and a transcript of other people's videos: for study, never in a video.
- By @caesarscales, MIT.

### atlas-pitch-drop
A realistic 3D man, a science experiment, voice, captions. 29.8 s, 9:16.
- **Ran:** 6 frames in 8 s. `npm i puppeteer-core@24`, `python3 scripts/build.py`, `node scripts/render.mjs out.mp4 540 24 0.25 16 PitchDrop.html`
- One finished story. Small changes are easy; a new story means new props, voice and timing.
- Licence stated only for the parts (HumanForge MIT, MakeHuman CC0, Montserrat OFL).

### atlas-first-light
An oyster farmer before dawn, then a flash: film-like light and faces. 30 s, twice as wide as tall.
- **Ran:** 6 frames twice. `npm i puppeteer-core@26.1.0`, `node scripts/render.mjs out.mp4 960 24 0.25 17.5 1`; quick changes with `scripts/scene.py`
- Not vertical. The story is fiction: never present it as a real event. Licence stated only for three.js.

### orbit-reveal
Space documentary opening: seal, cut-out object, quote. 8 s, 1920x1080.
- **Ran in full:** 22 s. `node render.cjs out.mp4 my.json subject.png`
- All texts change in the JSON, with strict length limits, and the object is any transparent PNG. Use a real, sourced quote or your own words.
- Licence not stated; Inter font OFL. Unofficial: no NASA link may be suggested.

### map-timeline
Flight over a map, US flag, photo cut-outs, a taped print and a timeline. 14.9 s, 1920x1080, 60 fps.
- **Ran in full:** 895 frames in under 5 minutes. `node render.cjs out.mp4 map.json`
- Only the caption, a note and six years can change. The map, pictures and sound are fixed to the US.
- Licence not stated; the pictures are public domain, keep `CREDITS.md` with the video.

### stickman-advanced
Stick people with drawn costumes in full 3D sets, 55 to 66 s, 9:16, free local voice.
- **Not run:** needs Blender 5.2. The maker measured about 97 minutes of rendering on an RTX 3070.
- The 129 drawings cover a European town around 1900. Other worlds need your own drawings.
- `kit/rater/` is useful for any video: a blind score on 8 points. MIT.

## Guides: Claude writes the film from scratch

These hold prompts, steps and checks, not a ready engine. Expect several hours and review rounds.

### cutaway-animation-builder
A big object opens, the camera travels through its rooms, it closes again. The cruise ship demo is C++ and needs a Mac with Metal. By Ariitor, MIT.

### mechanical-animation-builder
Exploded view with gears that really move at the right ratios. The watch demo needs a Mac with Metal. By Marina (@itsmarinasid), MIT; the watch models have their own notices.

### anatomy-animation-builder
Medical shorts with a source for every caption and openly licensed body models (BodyParts3D needs a credit). Only the heart film was made by its author. By Marina, MIT.

### animation-builder
General method: study a reference, write the style down, test motion, render. Useful when no kit fits. By Marina, MIT.

### horror-animation
One handheld take at a familiar place, a creature half seen in mist. Five prompts plus a demo that needs a Mac with Metal. By Marina, MIT.

## Needs paid services or an account

### ai-ugc-creators
Invented, labelled AI presenter that looks filmed on a phone.
- **Ran:** the two helper tools, `tools/phone_look.sh` (hand movement, grain, phone sound) and `tools/make_ass.py` (word captions). Both are useful on any clip.
- The presenter needs a voice service and a video service. The maker's estimate is $1.90 to $5 for 30 s: check prices first.
- Read `references/compliance.md` first: no fake customers, no results claims, always an AI label. Licence not stated.

### ghost-prompts
100 text files: 10 cartoon stories, 10 anime, 30 video prompts, 50 episode outlines in 5 series. Written for an image model plus Kling. Good as an idea list even without paying. Leave out prompts that lean on someone else's characters. Licence not stated.

### google-flow
Runs a signed-in Google Flow account in a hidden browser, with made-up mouse movement and with the "automated browser" sign switched off. Google may limit or close the account for that. **Recommendation: do not use it;** make pictures in Flow by hand, or use an official API. `catalog.py add` skips it. Not run. Licence not stated.
