# Optional media tooling setup

Follow sections 2A and 2B of SKILL.md. Native host vision and audio are preferred when verified.

## Preflight

From the repository directory:

    python scripts/video_vision.py check
    python scripts/audio_bridge.py check

Python 3.11+, FFmpeg and FFprobe are needed for local evidence extraction. Git and uv/uvx are needed for the optional Audio Ear MCP server. Obtain approval before installing missing dependencies.

## Video evidence

    python scripts/video_vision.py extract "input.mp4" --output "evidence/video" --interval 0.5 --max-frames 120

Inspect the actual frames and manifest. Sampled frames are not continuous playback. Review https://github.com/bradautomates/claude-video before any authorized Watch installation; use only a host-supported route. The FFmpeg fallback works independently of Watch.

## Audio Ear MCP

Upstream: https://github.com/VOfficial404/audio-ear-mcp
Setup guide: https://raw.githubusercontent.com/VOfficial404/audio-ear-mcp/main/BOT_SETUP.md

Review the upstream source and dependencies and pin a reviewed full 40-character commit SHA. Obtain explicit approval before running third-party code. Reuse a healthy existing registration when possible.

Choose a backend with the user. For Gemini, securely set AUDIO_EAR_GEMINI_API_KEY and AUDIO_EAR_GEMINI_MODEL in the host environment. Never commit credentials. Cloud media transfer and possible API charges require consent. Passthrough requires verified native audio and MCP AudioContent support.

Create a specific local media directory (evidence in this example). Replace REVIEWED_40_HEX_SHA with the reviewed commit:

    python scripts/audio_bridge.py config --host codex --provider gemini --media-dir "./evidence" --revision REVIEWED_40_HEX_SHA

Merge the generated template into the host's supported MCP configuration, preserving existing entries and restricting media access. For compatible JSON hosts use --host json and verify host-specific variable substitution. Generating a template does not register a server.

Optional CLI smoke test, only after actual user approval:

    python scripts/audio_bridge.py install-check --revision REVIEWED_40_HEX_SHA --approved

Local audio extraction and measurement:

    python scripts/audio_bridge.py extract "input.mp4" --output "evidence/audio"
    python scripts/audio_bridge.py measure "evidence/audio/audio.wav"

Local PCM measurement is not semantic listening. Verify audio/video alignment before interpreting timestamps.

## Verification

Check MCP registration and tool discovery in the target host. Reload if required. Test actual semantic listening on an authorized known sample. Report installed dependencies, registration, and tested capabilities separately.

Codex MCP documentation: https://developers.openai.com/codex/mcp
