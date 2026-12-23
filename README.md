# Ads Studio — V6.1

A platform-independent AI UGC advertising skill for research, customer psychology, natural Hinglish copywriting, character and expression references, video generation prompts, audiovisual review, and targeted video repair.

## Contents

- [SKILL.md](SKILL.md): Complete creative workflow and operating instructions.
- [scripts/video_vision.py](scripts/video_vision.py): Local timestamped frame extraction and authorized Watch installation helper.
- [scripts/audio_bridge.py](scripts/audio_bridge.py): Local audio extraction, acoustic measurements, Audio Ear preflight and configuration generator.
- [SETUP.md](SETUP.md): Optional vision and audio setup, security and verification.

## Install in Codex

Clone this repository or download and extract its ZIP. Open it in Codex. To install as a reusable skill, ask Codex to copy SKILL.md and the scripts directory together into your user skills directory (typically ~/.agents/skills/ads-studio; on Windows, .agents/skills/ads-studio in your user profile). Confirm the actual skill path for your installed Codex version before copying. Do not overwrite existing skills without checking them.

Copy this request into Codex:

> Read the complete SKILL.md in https://github.com/v1kramofficialog-coder/Ads-Studio. Install it as the ads-studio skill, keeping both bundled scripts with it. Follow SETUP.md and sections 2A and 2B of SKILL.md to check and configure optional audiovisual tools only when necessary. Ask for approval before third-party installations or sending media to remote services. Preserve existing configuration. Verify each installed capability and report what remains unavailable.

Invoke the skill as $ads-studio where supported, or explicitly ask the agent to follow SKILL.md.

## Use with other AI agents

Upload SKILL.md and ask the agent to follow it. For compatible coding agents, retain the scripts directory and use SETUP.md. Text-only workflows need no audio or video tools. Select Google Flow, Muse AI, or another video generation platform yourself; Ads Studio adapts to your instructions and does not generate media unless the host provides an appropriate authorized tool.

## Security and limitations

No API keys, third-party server code, model weights or user media are bundled. Installing this repository does not automatically install or verify MCP servers. Media access and semantic analysis depend on the host, backend, permissions and tests. Keep credentials in secure local environment variables. This repository is public; do not commit private media, client assets or secrets.

The V6.1 creative methodology is preserved; the skill name and branding have been changed to Ads Studio. The two original Python helpers are retained without functional modifications.
