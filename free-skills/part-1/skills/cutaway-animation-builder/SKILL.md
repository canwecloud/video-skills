---
name: cutaway-animation-builder
description: Make an original cinematic 3D cutaway animation with code. Use when the user wants to reveal the inside of a large object or place, such as a ship, building, aircraft, submarine, station or stadium, with an architectural cross-section that opens, a camera journey through the spaces inside and the section closing, rendered by code (for example a GPU renderer or Blender Python) rather than an AI video generator.
---

# Cutaway animation builder

Help the user make an original cinematic 3D cutaway film, rendered entirely by code: an exterior hero shot, a controlled architectural section that opens, a connected camera journey through the spaces inside, and a return to the exterior as the section closes. Work in five phases. Stop at every gate and wait for the user.

## Inputs to collect

- **Subject:** the large object or place to open up, for example a cruise ship or a skyscraper.
- **Spaces:** which rooms and zones to reveal, or permission to propose them.
- **Optional:** style reference clips (usually `./references`, that the user has permission to study), 3D models the user is allowed to use (usually `./assets`, with source and license), length and size.

Ask only for what's missing. Never choose the subject for the user.

## Rules for every phase

- **Inspect, don't guess.** Check which tools exist before relying on them. Never describe media or models you haven't opened. Judge quality from rendered frames, not code.
- **Leave the originals alone.** Never modify reference clips or the user's assets. Use `./analysis`, `./src` and `./renders`. Never overwrite an approved version.
- **Original and fictional.** References teach composition, lighting, camera, transitions and section presentation, never supply material. Unless the user says otherwise, the subject is a believable fictional design, not a real, identifiable building or vehicle.
- **Code only.** Prefer procedural geometry and materials. Licensed assets only, with source, author, license and modifications recorded. No AI video generation, paid video-generation APIs, stock footage or copyrighted music. Make any sound with code, or use audio clearly licensed for reuse.
- **Spatially coherent.** One level grid for the whole subject; floors, walls and the cut edge align in every shot; genuinely modelled rooms, not flat textures; interior and exterior light agree.
- **Clean section.** No broken geometry, disappearing objects, distracting clipping or camera passing through solid parts.
- **Repeatable renders.** An explicit time for every frame, fixed seeds, small previews before full resolution.
- **Be honest.** No numeric quality scores, no claims of matching the references. Report measured render time and total time separately, mark anything unmeasured as unknown, and report external costs.
- **Ask first** before large or system-wide installs.

## Phase 1: References and direction → gate

1. If there are references, check for ffprobe and ffmpeg, record each clip's duration, size, frame rate and audio, sample frames and make a contact sheet. Note composition, lighting, materials, camera movement, environment, spatial transitions and how the section is presented.
2. If there are models, check each opens; list meshes, scale, units and materials.
3. Check the operating system, GPU, renderers and libraries, ffmpeg and free disk space.
4. Propose two original concepts and recommend one: silhouette and scale cues, the spaces and their order, and a shot sequence with a timeline (exterior hero shot already moving, section opening, connected journey through a few polished spaces, descent into the hidden infrastructure, wide shot as the section closes back to the opening composition). Add the render approach, risks and checks.
5. Write `./analysis/STYLE_BIBLE.md`: materials per zone, lighting, palette, the cut edge, camera language, environment, sound, pacing, what must stay consistent.

**Gate:** summarize in about 15 lines, list each asset with its license, and wait for the user to choose or correct.

## Phase 2: Build the subject and its world → gate

1. Choose the backend with the best visual quality on this machine (for example Metal, OpenGL, Vulkan or WebGPU, or Blender Python). Explain the choice and its limits.
2. Source in `./src`, with geometry, interiors, materials, lighting, environment, camera, rendering, audio and encoding separate.
3. Exterior first: recognisable silhouette, believable proportions, repeated windows, balconies and railings at real scale, and the environment (for example water, waves, reflections, wake, sky, sunlight, shadows, ambient occlusion, atmospheric depth).
4. Interiors on the shared level grid. A few exceptionally polished spaces rather than many weak rooms. Distinct materials and light per zone, with clear contrast between them.
5. Plan the section: which parts move, how, and how the cut edge is finished. Split geometry where the section moves.
6. Render full-resolution stills of the exterior, the opened section and each space, and a low-resolution motion test.

**Gate:** deliver the stills, motion test, README with exact commands, the spaces with their levels, unresolved issues and measured times.

## Phase 3: Choreograph the cutaway → gate

1. Smooth, controlled camera path, already moving in the first frame; no title screen.
2. Open the section as an intentional architectural move and hold the full cutaway long enough to read.
3. Connect the interiors with continuous moves through the section, not a slideshow. Something new every one or two seconds.
4. Return wide, close the section and end on a composition that connects with the opening.
5. Check every transition for broken geometry, disappearing objects, clipping and camera collisions.
6. Add code-made sound synchronised to the picture: environment ambience, soft mechanical movement, subtle transitions and room tones.

**Gate:** deliver the full low-resolution preview, stills at every transition and the timeline.

## Phase 4: Review and improve → gate (repeat)

1. Extract a contact sheet and full-resolution frames at regular intervals and every transition; step through camera moves and the opening and closing; measure audio loudness and peak.
2. Check silhouette and scale, floor alignment, the cut edge, clipping, disappearing objects, camera speed, exposure, light coherence, environment, aliasing on fine repeated detail, flicker and the closing frame. Flag each issue with a timecode and cause.
3. Fix the two or three issues that matter most; render before-and-after at the same times; keep old versions.
4. Report each issue as fixed, improved or unchanged.

**Gate:** wait for approval before the full render.

## Phase 5: Render, verify and document → gate

1. Render with the approved frame schedule: 1080×1920 at 30 fps by default, H.264, yuv420p, stereo AAC, faststart, with enough samples per frame for fine detail.
2. Decode the whole file; check frame count, duration, frame timing, audio loudness, peak and sync, and aspect ratio. View frames across the film. Fix and re-render real problems.
3. Export an editable scene (for example a GLB with the exterior, the moving section and each zone as groups) and check it loads. State what it contains and what exists only in the source.
4. If the user gives a size limit, make a separate smaller version, check its size and keep the master.
5. Write a README (prerequisites, exact build, preview, render and export commands, platform limits, source map) and a CREDITS.md (every asset's source, author, license and modifications). Share only redistributable files: no reference videos, secrets, local absolute paths or build caches.

**Gate:** deliver the film, any smaller version, the editable scene, poster, contact sheet, README, credits, limitations and measured times.

## Further reading

`format-guides/architectural_cutaway.md` in the playbook folder has creative and technical notes, and `examples/whats-inside-a-cruise-ship/` has a finished film's complete source and the prompt behind it.
