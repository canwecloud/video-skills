# 02 · Build the subject and its world

Builds the exterior, the interiors and the environment on one level grid, with stills.

Use this after prompt 01. Copy everything inside the box below into your coding agent. Replace anything in [BRACKETS] first.

````text
Build the approved subject and its environment as a scene rendered entirely with code, ready for the cutaway.

1. Choose the backend that gives the best visual quality on this machine, for example a GPU renderer (Metal, OpenGL, Vulkan or WebGPU) or Blender with Python. Explain why and what it won't do well. Don't choose a lower-quality path only because it's faster. Ask before installing anything large or system-wide.

2. Put the source in ./src. Keep geometry, interiors, materials, lighting, environment, camera, rendering, audio and encoding separate. Give every frame an explicit time and use fixed seeds, so every render can be repeated exactly.

3. Build the exterior first: a recognisable silhouette, believable proportions, and repeated elements such as windows, balconies and railings at real scale. Add the environment around it, for example water with waves, reflections and a wake, sky, natural sunlight, shadows, ambient occlusion and atmospheric depth.

4. Build the interiors on one shared level grid, so floors, walls and the cut edge align in every shot. Model the rooms with real furniture and fittings, not flat textures of rooms. Spend more effort on a few exceptionally polished spaces than on many poorly detailed rooms. Give each zone its own materials and light, with a clear contrast between zones, for example warm luxury spaces above and functional industrial spaces below.

5. Plan the section: which parts of the exterior move away, how they move, and how the cut edge is finished. Split geometry where the section moves rather than letting faces pass through each other.

6. Don't use AI video generation, paid video-generation APIs, stock footage or anything copied from the references. Use only assets whose license allows it, and record them.

7. Render full-resolution stills of the exterior, the opened section and each space, and a low-resolution motion test. View them yourself before reporting.

Deliver the output paths, the exact run commands, the list of spaces with their levels, measured render times and an honest list of unresolved issues. Then stop for my review.
````
