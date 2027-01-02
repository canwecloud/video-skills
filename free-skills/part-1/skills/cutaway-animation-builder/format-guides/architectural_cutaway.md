# Cinematic architectural cutaway: format guide

Creative and technical notes for short, vertical films that open up a large object or place, rendered with code. They come from making one film, *What's Inside a Cruise Ship?*. The ideas for other subjects below are suggestions, not tested renderers.

## Make the subject readable in the first second

Open on the whole subject from a three-quarter aerial angle, with the camera already moving and the subject filling a large part of the vertical frame. Show the scale cues that make it recognisable at once: for a ship, the silhouette, decks of balconies, pools on top and a long wake. No title screen, no slow introduction.

## Treat the section as architecture

The cut is the moment the film is about. Open it as a controlled, deliberate move, as an architect's model would open, not as an explosion. Keep a finished cut edge, such as a dark rim with a narrow light strip at each exposed floor, so the viewer can count levels. Hold the complete section for a beat before going in: the viewer needs time to see that a whole city sits inside.

## How the cruise ship film is structured

- **0–3 s:** a three-quarter aerial view of the ship from the bow, already moving, with the wake behind it.
- **3–7 s:** the camera swings to the side as the two halves of the facade pull clear and slide toward bow and stern, opening a midship section, then holds.
- **7–14 s:** up to the pool deck, then down through the atrium with its glass lifts, the dining room with ocean-view windows and the suites with their balconies.
- **14–20 s:** down into the galley and the engine hall, a cooler, steel-and-pipework world below the teak and brass.
- **20–24 s:** out to a wide view astern as the facade closes, back to a composition like the opening.

## Keep it one building

- Put every space on one level grid, so floors line up in every shot. Rooms that span several levels, like an atrium, should still sit on that grid.
- Model rooms with real furniture and fittings. A few polished spaces beat many empty boxes.
- Give each zone its own materials and light, and make the contrast between them part of the story: warm passenger spaces above, functional machinery below.
- Connect the interior shots with continuous camera moves through the open section, so the viewer always knows where they are.

## Scale and environment

Water, sky and light carry a lot of the realism. A moving wave field with a bow wave, foam and a wake, hard sunlight with long shadows, ambient occlusion and some atmospheric depth make the subject feel large. Small repeated details at real scale, such as railings, lifeboats and loungers, tell the viewer how big everything is.

## How the demo's renderer works

An Objective-C++ program builds the whole ship procedurally in metres: a lofted hull, superstructure, balconies, pools and every interior, with the facade split into two sliding assemblies. Metal renders it with a cached directional shadow map, screen-space floor reflections and ambient occlusion, and a full-screen shader draws the procedural waves, wake, foam, sky and grade. The final render averages 12 jittered samples per frame for anti-aliasing and motion blur. A small C++ program synthesizes the stereo soundtrack, a separate exporter writes the static GLB, and FFmpeg encodes the film. Fine railings and repeated cabins can still alias during fast passes.

## Adapting it to other subjects

- **A skyscraper:** a facade that slides away floor by floor; lobby, offices, a sky garden, then plant rooms and foundations below.
- **An airliner or a submarine:** a long section along the fuselage or hull; cabins above, cargo, systems or ballast tanks below.
- **A stadium or a station:** a wedge cut from the bowl or concourse; stands and halls above, tunnels and services below.

None of these are included or tested. The cruise ship scene is specific to its ship: expect to build new geometry, camera keys and sound for a different subject.

## Avoid

Low-poly or toy-like geometry, flat textures standing in for rooms, floors that don't line up, a section that opens through solid geometry, objects that pop in or vanish, a slideshow of disconnected rooms, slow starts and title cards, overly dark interiors, copyrighted music, and copies of real, identifiable buildings or vehicles.
