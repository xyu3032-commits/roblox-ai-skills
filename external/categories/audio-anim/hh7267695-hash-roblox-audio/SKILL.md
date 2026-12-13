---
name: roblox-audio
description: Design and implement Roblox game audio. Use for modular AudioPlayer and Wire graphs, Sound and SoundGroup maintenance, positional cues, mixing, ambience, footsteps, environmental and creature sounds, horror stingers, adaptive music, and accessible playback.
---

# Audio design and engineering

1. Write a cue list from play beats, audience and location. Give each cue a source, reason to play, responsible side, listening distance, priority, variation, duration, volume category and fallback.
2. Inspect the existing audio architecture. Use the modular audio graph where spatial routing and processing justify it. Preserve a stable legacy `Sound` integration when changing it would exceed the task's scope or break existing content.
3. Mix in a representative scene with UI, dialogue, movement, threats and ambient layers active together. Leave room for overlaps and transient peaks. Tune spatial range based on where a cue should be noticed and understood.
4. Keep player settings and one-player presentation local. Associate shared cue timing with authoritative world state. Keep essential information available through captions, visible signals or equivalent cues.
5. Check licenses, target-experience permissions, output on multiple listening setups, and fallback behavior for missing or delayed audio.

Read [audio signal flow and production](references/audio-production.md). Use `roblox-horror-director` for pace and scare event selection, `roblox-cinematics` for shot timing, `roblox-asset-pipeline` for provenance, and `roblox-ui` for settings and captions.
