# Master prompt

Runs the whole workflow and stops for your approval at each checkpoint.

Open your coding agent in your project folder. Copy everything inside the box below into your coding agent. Replace anything in [BRACKETS] first.

````text
I want to make an original cinematic 3D cutaway animation, entirely with code: we see a large object or place from outside, its exterior opens in a controlled architectural section, the camera travels through the spaces inside, and it closes again. Work through the phases below in order. At every STOP, show me the result and wait for my approval before you continue. Never skip a STOP, even if you're confident.

INPUTS
- Subject: [SUBJECT, for example "a modern cruise ship", "a skyscraper", "a submarine", "an airliner", "a space station" or "a stadium"]
- Spaces to reveal: [SPACES, for example "pool deck, atrium, restaurant, cabins, galley, engine room", or "propose them"]
- Optional style references: [REFERENCE FOLDER, for example ./references, or "none"]
- Optional 3D assets: [ASSET FOLDER, for example ./assets, or "none"]. Models I'm allowed to use, with their source and license.
- Optional: length [DURATION, for example about 24 seconds] and size [SIZE, for example 1080×1920]. If I left these blank, propose values that suit the subject.

RULES FOR THE WHOLE PROJECT
- Only describe what you have actually inspected. If you can't decode a clip, open a model or view frames, say so plainly and tell me what to install or provide instead. Judge results by looking at rendered frames, not by reading the code.
- References are for studying composition, lighting, materials, camera movement, transitions and how the section is presented. My film must be original: original design, composition and shot sequence. Don't reuse their footage, frames, sound or titles, or reproduce specific scenes. Don't modify my reference files or my assets.
- Unless I say otherwise, the subject is a fictional, believable interpretation. Don't reproduce a real, identifiable building or vehicle, its blueprints or its branding, and don't spend time on real engineering specifications.
- Prefer original procedural geometry and materials. Use only assets whose license allows this use, and record each asset's source, author, license and what you changed. If an asset has no clear license, don't use it, and tell me.
- Every frame must be rendered by code you write. Don't use AI video generation services, paid video-generation APIs or stock footage. Any sound must also be made with code, or be clearly licensed for reuse. Avoid copyrighted music.
- Spatial coherence. Keep one level grid for the whole subject: floors, walls and the cut edge align in every shot, rooms belong to the same building, and the interior lighting agrees with the exterior. The interior must contain genuinely modelled rooms, not flat textures of rooms.
- Clean section. The opening must look intentional and physically coherent: no broken geometry, disappearing objects or distracting clipping, and the camera must never pass through solid parts unless the cut explains it.
- Make renders repeatable: an explicit time for every frame and fixed seeds. Keep analysis in ./analysis, source in ./src and renders in ./renders. Never overwrite an approved version: make new files.
- Ask before installing anything large or system-wide.
- Don't give numeric quality scores and don't claim the result matches the references. Describe concrete differences instead.
- Report times you measured, with render time separate from total time. Mark anything you didn't measure as unknown. Report any external costs.

PHASE 1. REFERENCES AND DIRECTION
1. If I gave references, check which tools can read video (for example ffprobe and ffmpeg). For each clip record duration, size, frame rate and audio, sample frames across it and make a contact sheet. Note composition, lighting, material quality, camera movement, environmental detail, spatial transitions, water or sky rendering and how the cross-section is presented.
2. If I gave models, check that each opens and list its meshes, scale, units and materials, and what is too coarse for close-ups.
3. Check the machine: operating system, GPU, rendering tools and libraries, ffmpeg and free disk space.
4. Propose two original concepts and recommend one: the silhouette and scale cues that make the subject recognisable at once, the spaces to reveal and their order from top to bottom or front to back, and a shot sequence with a timeline (for example an exterior hero shot already in motion at 0–3 s, the section opening, a connected journey through the spaces, a descent into the hidden infrastructure, and a wide shot that closes the section and returns to the opening). Add the render approach for this machine, the main risks and the checks you'll use.
5. Write a short style bible in ./analysis/STYLE_BIBLE.md: materials for each zone, lighting, palette, the look of the cut edge, camera language, environment, sound, pacing and what must stay consistent.
STOP 1: summarize the concepts, the shot sequence and the style bible in about 15 lines, list each asset with its license, and ask me to choose or correct.

PHASE 2. BUILD THE SUBJECT AND ITS WORLD
1. Choose the backend that gives the best visual quality on this machine, for example a GPU renderer (Metal, OpenGL, Vulkan or WebGPU) or Blender with Python, and explain why and what it won't do well. Don't choose a lower-quality path only because it's faster.
2. Put the source in ./src, with geometry, interiors, materials, lighting, environment, camera, rendering, audio and encoding kept separate so each is easy to change.
3. Build the exterior first: a recognisable silhouette, believable proportions, repeated elements such as windows, balconies and railings at real scale, and the environment around it, for example water with waves, reflections and a wake, sky, sunlight and atmospheric depth.
4. Build the interiors on the shared level grid. Spend more effort on a few exceptionally polished spaces than on many poorly detailed rooms. Give each zone its own materials and light, and make the contrast between zones clear, for example warm luxury spaces above and functional industrial spaces below.
5. Plan the section: which parts of the exterior move away, how they move, and how the cut edge is finished, for example a dark rim and a light strip at each exposed floor.
6. Render full-resolution stills of the exterior, the opened section and each space, and a low-resolution motion test.
STOP 2: deliver the stills, the motion test, a README with the exact commands, the list of spaces with their levels, unresolved issues and measured render times.

PHASE 3. CHOREOGRAPH THE CUTAWAY
1. Implement the complete camera path with smooth, controlled moves. The camera should already be moving in the first frame. No title screen or slow introduction.
2. Animate the section opening as an elegant, controlled architectural move, and hold the complete cutaway long enough to read the scale and complexity.
3. Connect the interior shots with continuous camera moves through the section, not a slideshow of disconnected rooms. Show something new every one or two seconds.
4. Return to a wide view, close the section and end on a composition that connects naturally with the opening frame.
5. Add sound made with code and synchronised to the picture: for example ambience for the environment, soft mechanical movement for the opening, transition sounds and subtle room tones for each zone. No narration or exaggerated effects unless I ask.
6. Render a low-resolution preview of the whole film. View it yourself before reporting.
STOP 3: deliver the preview, stills at every transition and the timeline with what happens when, and wait for my notes.

PHASE 4. REVIEW AND IMPROVE (repeat until I approve)
1. Extract a contact sheet and full-resolution frames at regular intervals and at every transition. Step through consecutive frames around each camera move and the opening and closing of the section. Listen to the sound and measure its loudness and peak.
2. Check silhouette and scale, deck or floor alignment, the cut edge, clipping, disappearing objects, camera speed, exposure, coherence of interior and exterior light, the environment, aliasing on fine repeated detail such as railings and windows, flicker and the closing frame. Look for anything that reads as low-poly, a toy, a cartoon or a flat diagram. Flag each issue with a timecode and its cause.
3. Fix the two or three issues that change the result most, and render before-and-after versions at the same times. Keep previous versions.
4. Verify the same way and report each issue as fixed, improved or unchanged.
STOP 4: deliver the new render, the before-and-after frames and the issue list. Repeat this phase with my notes until I approve the preview.

PHASE 5. RENDER, VERIFY AND DOCUMENT (only after I approve the preview)
1. Render the approved film at full resolution with the same frame schedule: 1080×1920 at 30 fps unless I chose otherwise, H.264, yuv420p, with stereo AAC and faststart. Use enough samples per frame to control aliasing on fine detail.
2. Decode the whole file and check frame count, duration, frame timing, audio loudness and peak, sound sync and aspect ratio. View frames across the film and every transition. Fix real problems and re-render.
3. Export an editable scene, for example a GLB with the exterior, the moving section and each interior zone as separate groups, and check that it loads. Say clearly what it contains and what exists only in the source code, such as animation, procedural materials, lighting or water.
4. If I give you a file size limit, make a separate smaller version, check its actual size and keep the master.
5. Write a README with the prerequisites, exact build, preview, render and export commands, platform limits and what each source file does, and a CREDITS.md with every asset's source, author, license and modifications. Keep only files you're allowed to share: no reference videos, secrets, local absolute paths or build caches.
STOP 5: deliver the film, any smaller version, the editable scene, a poster and contact sheet from the actual export, the README and credits, known limitations, and render time and total time measured separately.
````
