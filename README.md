# Ads Video Studio — V6.4

A platform-independent UGC video production skill for supplied scripts and visual briefs, character and expression references, video generation prompts, audiovisual review, and targeted video repair. Bring your own spoken script, reference ad, or existing prompt, or choose visual-only UGC. Product evidence research is optional.

## Contents

- [SKILL.md](SKILL.md): Complete creative workflow and operating instructions.
- [scripts/video_vision.py](scripts/video_vision.py): Local timestamped frame extraction and authorized Watch installation helper.
- [scripts/audio_bridge.py](scripts/audio_bridge.py): Local audio extraction, acoustic measurements, Audio Ear preflight and configuration generator.
- [SETUP.md](SETUP.md): Optional vision and audio setup, security and verification.

## Install in Codex

Clone this repository or download and extract its ZIP. Open it in Codex. To install as a reusable skill, ask Codex to copy SKILL.md and the scripts directory together into your user skills directory (typically ~/.agents/skills/ads-video-studio; on Windows, .agents/skills/ads-video-studio in your user profile). Confirm the actual skill path for your installed Codex version before copying. Do not overwrite existing skills without checking them.

Copy this request into Codex:

> Read the complete SKILL.md in https://github.com/v1kramofficialog-coder/Ads-Studio. Install it as the ads-video-studio skill, keeping both bundled scripts with it. Follow SETUP.md and sections 2A and 2B of SKILL.md to check and configure optional audiovisual tools only when necessary. Ask for approval before third-party installations or sending media to remote services. Preserve existing configuration. Verify each installed capability and report what remains unavailable.

Invoke the skill as $ads-video-studio where supported, or explicitly ask the agent to follow SKILL.md. If upgrading an existing ads-studio installation, migrate its folder and registration to ads-video-studio using your host's supported process; avoid duplicate installations.

## Normal AI chat — no installation required

Download [SKILL.md](SKILL.md) using GitHub's Raw or download option and attach it to a compatible AI chat (ChatGPT, Claude, Gemini or another assistant that can read the complete file). Alternatively paste the complete instructions or use supported project instructions.

Copy this activation message:

> Read the attached SKILL.md completely and follow it as my Ads Video Studio video creative director. Preserve my supplied dialogue without rewriting it. Work directly in this chat without installing tools or attempting image generation. Give complete copy-ready prompts and ask only the relevant next question.

No Python, MCP, API key or terminal is required for normal creative work. Media inspection depends on the host's actual capabilities. This activates instructions in the chat; it does not guarantee permanent installation or memory. Image generation and editing are always performed externally by the user.

## Use with other AI agents

Upload SKILL.md and ask the agent to follow it. For compatible coding agents, retain the scripts directory and use SETUP.md. Text-only workflows need no audio or video tools. Select Google Flow, Muse AI, or another video generation platform yourself; Ads Video Studio adapts to your instructions. Image generation and editing remain external; video generation requires an appropriate authorized tool.

## Security and limitations

No API keys, third-party server code, model weights or user media are bundled. Installing this repository does not automatically install or verify MCP servers. Media access and semantic analysis depend on the host, backend, permissions and tests. Keep credentials in secure local environment variables. This repository is public; do not commit private media, client assets or secrets.

V6.4 removes the dedicated script-writing workspace, copywriting engine and script-generation commands. UGC Video Studio is the sole production workspace. Supplied dialogue handling, timing, optional product research, reference design, visual-only production, video analysis and repair are retained. The two original Python helpers are unchanged.
