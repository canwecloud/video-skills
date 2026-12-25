# Captain Overboard — "now YOU have to do it" short (9:16, ~58 s)

Situation: the captain fell overboard and you're alone on the boat.

## Script (178 words, 32 sentences, voice 57.8 s)

1. If the captain falls overboard, you're driving now.
2. You might think: jump in after him.
3. But it won't, because nobody's driving.
4. You're still racing away.
5. Pull the throttle lever back to the middle.
6. It slows.
7. But he's already hard to see.
8. Throw him the orange ring.
9. It floats and marks the spot.
10. But you have to turn back.
11. So you spin the wheel away from him.
12. Wrong.
13. That swings the propeller at him.
14. Turn the wheel toward his side.
15. The stern swings clear.
16. But the waves keep hiding him.
17. Press the button marked M O B.
18. The screen saves his exact position.
19. But nobody knows you need help.
20. On the radio, lift the red flap.
21. Hold the button for five seconds.
22. It sends your position to every boat.
23. Without a single word.
24. Then say Mayday on channel sixteen.
25. Now steer back, nose into the wind.
26. Click the throttle into neutral.
27. The boat coasts up to him.
28. But the propeller is still dangerous.
29. Turn the key off.
30. Drop the ladder.
31. He climbs aboard.
32. Now you have rescued the captain.

## Research: steps kept, and where each was confirmed

| Step in the video | Confirmed by |
|---|---|
| Don't jump in ("reach, throw, don't go") | Safe Transport Victoria handbook; Boating Magazine; US Army "Reach, Throw, Row, Don't Go" |
| Slow down promptly | Motor Boat & Yachting (single-handed MOB); Transport Canada |
| Throw something buoyant, it also marks the spot | Transport Canada; Safe Transport Victoria |
| Turn toward the side he fell, so stern and propeller swing away | AceBoater crew-overboard procedure; Boat-Ed |
| Keep him in sight / press MOB on the plotter | Motor Boat & Yachting; Boating Magazine |
| DSC distress: lift cover, hold the red button (3-5 s by model), alert carries your GPS position | Icom, Raymarine and Garmin manuals; Jersey Coastguard |
| Then voice Mayday on channel 16 | UK MCA "GMDSS VHF DSC procedures for small boat users" |
| Approach from downwind, bow into the wind, mostly in neutral | Chieftain Training powerboat MOB drill; Boating Magazine |
| Engine off before he's at the stern / no reverse near him | Chieftain Training; Boat-Ed; Motor Boat & Yachting |
| Recover by ladder or stern platform | Wikipedia "Man overboard"; Motor Boat & Yachting |

Dropped because I could not confirm them: "the boat drifts faster than he can swim" and "you lose sight of him within seconds".

Sources:
- https://www.mby.com/specials/how-to-recover-a-man-overboard-single-handed-134326
- https://chieftain.training/step-by-step-man-overboard-drill-for-powerboats-ribs/
- https://aceboater.com/usa/crew-overboard
- https://www.boat-ed.com/blog/what-to-do-when-someone-falls-overboard/
- https://handbook.safetransport.vic.gov.au/boating-essentials/emergency-procedures/person-overboard/
- https://boatingmag.com/how-to/what-to-do-when-someone-falls-overboard-off-your-boat/
- https://www.army.mil/article/51402/reach-throw-row-dont-go
- https://www.gov.uk/government/publications/gmdss-sea-areas-and-procedures-for-small-boat-users/gmdss-vhf-dsc-procedures-for-small-boat-users
- https://docs.raymarine.com/81377/en-US/latest/MakingADistressCall-570BCB37.html
- https://www8.garmin.com/manuals/webhelp/GUID-376DCF06-863E-4772-9B73-834F8852F379/EN-US/GUID-43C1BD2C-B0EE-4C03-86F6-BBA8DAA2BE18.html
- https://www.ports.je/jerseycoastguard/emergency/at-sea/
- https://en.wikipedia.org/wiki/Man_overboard

## Rebuild

```bash
pip install bpy kokoro-onnx soundfile pillow numpy
python3 src/tts.py am_michael 1.1 0.17        # voice + sentence timing (needs the Kokoro model files)
python3 src/audio.py                           # soundtrack -> audio/mix.wav
python3 src/render.py --out frames --samples 8 # every frame is its own PNG; rerun to resume
python3 src/compose.py --frames frames --out captain-overboard.mp4
```

Caption font: Barlow Condensed ExtraBold (SIL OFL). Voice: Kokoro (Apache-2.0), run locally.
