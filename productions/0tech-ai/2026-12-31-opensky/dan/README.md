# Opensky reel, DAN look

A second version of the Opensky reel: real app screens and scanned objects on near-black. Same voice as `../src`.

Needs the `dan-video-designer` skill. It has no licence file, so it is not in this repository: unzip it, run its `setup.sh`, set `KIT` to its folder.

- `app.cjs`: draws the real Opensky screens from `design/prototype.html` in github.com/saadkamal/opensky (MIT). The text in the command bar is changed to our example.
- `pages/cards.html`: our own drawn cards (bills, $0 tag, Downloads folder, phone).
- `reel.py`: the scenes. `still.sh`: test pictures. `make_cues.py`: sounds.
- Models: Poly Haven, CC0 (`classic_laptop`, `CashRegister_01`, `sledgehammer_01`, `WetFloorSign_01`), light `photo_studio_01`. Font: Inter, OFL.
- `shop1.png`, `shop2.png`, `answer.png`: frames of the project's own demo video (JB Hi-Fi shop page, Fujifilm camera). The reviewer's name is blurred. Both brands belong to their owners.

## Final video

`opensky-dan.mp4`: 26.7 s, 1080x1920, 30 fps. `final.sh` renders the frames (about 3 hours on 4 cores), `assemble.py` adds captions and sound. `caption.txt` is the Instagram text.

Voice: ElevenLabs, "Samay - Clear Social Media Explainer". Music and effects: original, `skills/repo-of-the-day/scripts/sound.py`. Opensky is by Saad Kamal (MIT). Skydive and ChatGPT are products of OpenAI. Not affiliated with them.
