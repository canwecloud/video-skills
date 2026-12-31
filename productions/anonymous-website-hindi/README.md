# Private website reel (Hindi): realistic 3D, 60 fps
Shares `lib.py`, studio helpers, GSAP blocks and the synth engine with `../undersea-cables-hindi/v2`.

    python3 tts.py && python3 timeline.py      # voice, then word timings
    node tex.cjs && python photo.py            # pictures on the 3D objects (all details in them are made up)
    ./go.sh                                    # 3D frames -> frames/
    python3 motion/build.py && node motion/render.cjs    # text layer (edit motion/film.js)
    python3 mix.py                             # sound; times come from motion/accents.json
    python finish/finish.py && finish/compose.sh && python finish/qa.py

Facts: WHOIS privacy hides details from the public, not from the registrar. A CDN hides the origin IP only if the server
accepts traffic from the CDN alone. A shared analytics ID is a known way to link sites (Bellingcat). Onion services need no
domain and hide the server IP (Tor Project).
