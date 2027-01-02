# 01 · References and direction

Studies your references and machine, then proposes concepts, a shot sequence and a style bible.

Use this first. Copy everything inside the box below into your coding agent. Replace anything in [BRACKETS] first.

````text
Plan an original cinematic 3D cutaway animation, made entirely with code: an exterior hero shot, a controlled architectural section that opens, a camera journey through the spaces inside, and the section closing again. Don't build anything yet.

Subject: [SUBJECT, for example "a modern cruise ship"]
Spaces to reveal: [SPACES, for example "pool deck, atrium, restaurant, cabins, galley, engine room", or "propose them"]
Style references: [REFERENCE FOLDER, for example ./references, or "none"]
3D assets: [ASSET FOLDER, for example ./assets, or "none"]
Length and size: [DURATION, for example about 24 seconds] and [SIZE, for example 1080×1920]

1. REFERENCES
If I gave references, check which tools can read video (for example ffprobe and ffmpeg). For each clip, record duration, size, frame rate and audio, sample frames across it and make a contact sheet, for analysis only. Note composition, lighting, material quality, camera movement, environmental detail, spatial transitions, water or sky rendering and how the cross-section is presented. Don't modify the clips, and don't plan to copy any shots, footage, sound or distinctive designs.

2. ASSETS
If I gave models, check that each opens and list its meshes, scale, units and materials, and note what is too coarse for close-ups. Record each asset's source, author and license. If an asset has no clear license, don't plan to use it, and tell me. Original procedural geometry is preferred.

3. THIS MACHINE
Check the operating system, GPU, available renderers and libraries, ffmpeg and free disk space.

4. DIRECTION
Unless I say otherwise, the subject is fictional and believable, not a copy of a real, identifiable building or vehicle. Propose two original concepts and recommend one. For it, describe the silhouette and scale cues that make the subject recognisable at once, the spaces to reveal and their order, and a shot sequence with a timeline: an exterior hero shot already in motion, the section opening, a connected journey through a few polished spaces, a descent into the hidden infrastructure and a wide shot that closes the section and returns to the opening composition. Add the render approach for this machine, the risks and the checks you'll use. Write a short style bible in ./analysis/STYLE_BIBLE.md: materials for each zone, lighting, palette, the look of the cut edge, camera language, environment, sound, pacing and what must stay consistent.

Then stop and wait for my approval before implementing anything.
````
