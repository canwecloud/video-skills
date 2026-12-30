# All tools

Checked 30 Dec 2026. "Works" means it was installed and rendered here, in a cloud machine without a graphics card.

## Video

| Tool | Licence | Status |
|---|---|---|
| JuneYaooo/rea-video | Apache-2.0 | Works |
| doorlessai/explainer-video | MIT | Works |
| artemnovitckii/claude-animation-skills | MIT | Works (`/roblox` stills). `/ps2`, `/sims` and the rest not tried |
| xikhar/papercraft | MIT | Works (2D still). The 3D template loads three.js from a CDN |
| JDhruv14/line-art-animation | MIT | Works |
| petergpt/cpp-3d-styles | MIT | Works (style 507 stills) |
| mrdoob/three.js | MIT | In use for the Zero robot reels |
| FFmpeg/FFmpeg | LGPL/GPL | In use |
| remotion-dev/remotion | Own licence | In use by `video-render-engine`. Free for individuals and companies up to 3 people |
| fahniazz/shorts-studio-skills | MIT | In setup.sh, not tried. Minecraft textures must come from your own copy of the game |
| sarpstar/cinecode | MIT | In setup.sh, not tried. Wants a graphics card |
| PopostAI/popost | Apache-2.0 plus extra terms | In setup.sh, not tried. Free for own videos; reselling or hosting needs permission |
| heygen-com/hyperframes | Apache-2.0 | In setup.sh. `animation-skills` already renders with it |
| 3b1b/manim | MIT | Not included: only for maths scenes |
| ahujasid/mcp-for-blender | GPL-3.0 | Needs Blender on your own computer |
| Comfy-Org/ComfyUI | GPL-3.0 | Needs a graphics card |
| jamiepine/voicebox | MIT, OmniVoice weights non-commercial | Desktop app |
| ACE-Music/ACE-Step-1.5 | MIT | Graphics card recommended |
| Forward-Future/scarlet | MIT | Desktop app, for long recordings of a person talking |
| iamajmeena/neonclipping | AGPL-3.0 | For long streams |

## UI motion

| Library | Licence | How we use it |
|---|---|---|
| motiondivision/motion | MIT | Direct: springs in `ui-kit` |
| barvian/number-flow | MIT | Direct: rolling digits in `ui-kit` |
| gre/bezier-easing | MIT | Direct: easing curves in `ui-kit` |
| rdev/liquid-glass-react | MIT | Tried: did not bend or blur the background in our renderer. `bendLens` does the job instead |
| clauderic/dnd-kit | MIT | Needs a real pointer, so not for video. `reorder` animates the same move. Use dnd-kit on websites |
| magicuidesign/magicui | MIT | Idea only: our own progress ring and tick. Use the library on websites |
| flohoeller/affectui | MIT, some parts paid | Not used yet. Good for scenes that show an AI agent working |
| DavidHDev/react-bits | MIT + Commons Clause | Idea only: our own moving words. Do not commit its components, even ported |
| imskyleen/animate-ui | MIT + Commons Clause | Idea only: our own switches. Do not commit its components |
