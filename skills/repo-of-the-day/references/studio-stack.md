# Studio stack

Which open-source tools to use at each step. Checked 29 Dec 2026 from each repository's page and README.
"Tested" means run in the cloud session, which has no graphics card.

| Step | Use | Status | Notes |
|---|---|---|---|
| Study a viral video | JuneYaooo/rea-video (Apache-2.0) | Tested: a 27 s reel took 82 s | Reports shots, cuts, sounds. Free offline; shot labels are low-confidence until reviewed by eye |
| Animation styles | doorlessai/explainer-video (MIT) | Tested: two 9:16 styles render | 133 templates; `kinetic-stomp-drums` suits hooks. Needs Node and Chrome |
| 3D scenes and host | mrdoob/three.js (MIT) | In use | The Zero robot reels |
| Voice | Cartesia, Sagar | In use | See `productions/0tech-ai/voice.md` |
| Music and effects | `scripts/sound.py` | In use | Original sound, nothing to license |
| Final video | FFmpeg | In use | |

Install a tool into its own folder with `npm ci --ignore-scripts` or a Python venv, and read its scripts first.

    CHROME_PATH=<chrome> node core/render/render-video.mjs kinetic-stomp-drums --aspect 9:16 --out out.mp4
    rea-video decompose video.mp4 -o out --lang en && rea-video summary out/breakdown.json

## Not tested

- Worth trying next: artemnovitckii/claude-animation-skills (16 cartoon styles, MIT), xikhar/papercraft (MIT),
  fahniazz/shorts-studio-skills (MIT, bring your own Minecraft textures), JDhruv14/line-art-animation (MIT),
  petergpt/cpp-3d-styles (MIT), sarpstar/cinecode (MIT, wants a GPU).
- Better on a computer with a GPU: Comfy-Org/ComfyUI (GPL-3.0), jamiepine/voicebox (MIT, OmniVoice weights are
  non-commercial), ACE-Music/ACE-Step-1.5 (MIT), ahujasid/mcp-for-blender (GPL-3.0, needs Blender).
- Only with long recordings: Forward-Future/scarlet (MIT, desktop app), iamajmeena/neonclipping (AGPL-3.0).
- Overlap with what we have: heygen-com/hyperframes (Apache-2.0), remotion-dev/remotion, 3b1b/manim (MIT).

## Licence limits

- Remotion is free for individuals and companies of up to 3 employees; larger companies need a paid licence.
- Popost is free for our own videos. Selling it or hosting it for others needs permission. AI video models cost extra.
- Remake a viral video's structure, never its footage, voice or characters.
