# All tools

Checked 30 and 31 Dec 2026. "Works" means it was installed and rendered here, in a cloud machine without a graphics card.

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
| Lightricks/LTX-2 (LTX-2.5) | Weights have their own terms, not checked | Needs a graphics card. Its makers recommend it over the older LTX-Video repo |
| Wan-Video/Wan2.1 | Apache-2.0 | Needs a graphics card: the small model wants about 8 GB and makes 5 s at 480p |
| Tencent-Hunyuan/HunyuanVideo | Own licence, not valid in the EU, UK or South Korea | Needs a graphics card. Not used |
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
| juliangarnier/anime | MIT | Direct: timeline in `src/alive.js` |
| greensock/GSAP | Own "no charge" licence, commercial use allowed | Direct: split text, shape morphs, drawn lines and curved paths in `src/gsap.js` |
| airbnb/lottie-web | MIT | Installed in `ui-kit`, not tried with a real file yet |
| cabralorenzo/bencho | MIT, some blocks paid | Its 30 sounds are in use through `ui-sounds`. Blocks not used |
| legions-developer/evilcharts | MIT | Idea only: our own bar chart |
| starc007/ui-components (beUI) | MIT, Pro is paid | Websites. Free MCP server |
| cosscom/ui (coss ui) | MIT | Websites |
| BoardUI/boardui | MIT, Pro is paid | Websites: AI chat and dashboards |
| uiarc.dev (Arc UI) | Free part MIT, Pro is paid | Websites. Do not use the GitHub copies of its Pro code |
| Jakubantalik/transitions.dev | Free in projects, no republishing as a library | Websites. Never commit the collection here |
| Mdx2025/horizonx-ui | MIT; horizonx.so itself is paid | Websites |
| ui.aceternity.com | Own licence: videos and sites allowed, source must not be redistributed | Reference only |
| devault.design | Paid; bans bulk collection by AI agents | Not used |
| grainient.supply | Paid gradients | Not used: our style has no gradients |
| recordmee.com | Paid; commercial use needs permission | Not used |

## Animation engines and other links

| Tool | Licence | Status |
|---|---|---|
| csdjk/GameDev-AI | MIT | Works through `vfx`: water slash plus 13 of 16 others tried. `lava-flow`, `rose-shafts` and `vfx-dark-lightning` were too slow without a graphics card. Effects with a character load a model whose licence is not stated |
| motion-canvas/motion-canvas | MIT | Not added: same job as Remotion |
| pmndrs/react-three-fiber | MIT | In use by `video-render-engine` |
| theatre-js/theatre | Apache-2.0 | Not added: last update August 2024, and its editor needs a person at the screen |
| BabylonJS/Babylon.js | Apache-2.0 | Not added: same job as three.js |
| remotion-dev/skills | Not stated on GitHub | Not added: official guides for `video-render-engine` |
| ManimCommunity/manim | MIT | Not added: only for maths scenes |
| jonobr1/two.js, konvajs/konva, jeremyckahn/shifty, franciscop/ola | MIT | Not added: anime.js and Motion cover them |
| CreateJS/TweenJS | MIT | Not added: last update 2023 |
| lume/lume | MIT | Not added: still an alpha version |
| mattdesl/gifenc | MIT | Not needed: FFmpeg makes GIFs |
| blender/blender | GPL | Needs your own computer |
| fontshare.com | ITF Free Font License: commercial video allowed, no redistribution | In use: Clash Display, General Sans |
| mobbin.com, realtimecolors.com | Not checked | Websites for finding app screens and testing colours, nothing to install |
| wowui.dev | Not checked | Templates; the shared link was an affiliate link |
