# Optional audiovisual setup

Read sections 2A and 2B of SKILL.md before installing anything. These instructions are a convenience guide, not a replacement for the original workflow.

## 1. Preflight

Use Python 3.11 or newer. From the repository directory run:

    python scripts/video_vision.py check
    python scripts/audio_bridge.py check

These check local availability only. Use native visual/audio understanding if demonstrably supported. For local extraction, install FFmpeg and FFprobe through an approved package manager if missing. For Audio Ear, check Git and uv/uvx. No external installation is needed for text-only creative work.

## 2. Video evidence

With user approval, review the optional Watch project and its current host-specific installation instructions:

https://github.com/bradautomates/claude-video

If the host does not support Watch, extract timestamped frames with FFmpeg:

    python scripts/video_vision.py extract ./media/example.mp4 --output ./evidence/frames --interval 0.5

The output directory must not already exist. Inspect the actual extracted images and manifest. Sampled frames are not continuous playback; do not infer audio from them.

## 3. Audio Ear MCP

Review the upstream code and setup documentation first:

- https://github.com/VOfficial404/audio-ear-mcp
- https://raw.githubusercontent.com/VOfficial404/audio-ear-mcp/main/BOT_SETUP.md

Choose an authorized audio-capable backend (Gemini or compatible OpenAI API; passthrough only with confirmed native audio support). Obtain a reviewed full 40-character commit SHA, select a specific existing authorized media directory, and obtain installation approval. Replace REVIEWED_COMMIT_SHA with the actual reviewed SHA:

    python scripts/audio_bridge.py install-check --approved --revision REVIEWED_COMMIT_SHA
    python scripts/audio_bridge.py config --host codex --provider gemini --media-dir ./media --revision REVIEWED_COMMIT_SHA

The second command prints a secret-free TOML configuration. It does not modify your system. Merge only the generated audio-ear entry into the appropriate Codex MCP configuration after checking existing settings. Do not overwrite other entries. Set required provider variables securely outside the repository, for example AUDIO_EAR_GEMINI_API_KEY and AUDIO_EAR_GEMINI_MODEL. Configure other providers according to the upstream documentation. Never paste keys in chat or commit them. Model choice, API access and charges depend on the backend.

For Codex configuration details, consult https://developers.openai.com/codex/mcp.

Restart or reload the host if needed. Check MCP discovery, then test real semantic listening with a short authorized sample. A successful launch or registration alone is not proof of hearing. Obtain specific permission before sending audio to any remote provider.

## 4. Local audio evidence (optional)

    python scripts/audio_bridge.py extract ./media/example.mp4 --output ./evidence/audio
    python scripts/audio_bridge.py measure ./evidence/audio/audio.wav

These operations provide local PCM and numerical evidence, not semantic transcription, prosody interpretation or perceptual listening.

## 5. Verify

Report Python/FFmpeg availability, visual evidence extraction, actual image inspection, MCP server registration, backend configuration, and actual semantic audio inference separately. Mark untested or blocked capabilities honestly. Never require the optional tools for scripting or prompt creation.
