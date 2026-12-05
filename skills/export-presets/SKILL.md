---
name: export-presets
description: Final export of an edited video with tested presets (YouTube 1080p/4K, Instagram reel, WhatsApp, archive, quick review draft), including HDR-to-SDR for iPhone footage. Use as the last step, or when the user asks to export, compress, make it smaller, or get it ready to upload.
---

# Export presets

`python3 scripts/export.py "<video>" --preset <name> [--sdr]` -> `<video-name>_<preset>.mp4`

| Preset | Use for | Size guide |
|---|---|---|
| `youtube-1080` | Long-form YouTube (default) | ~1.5-3 GB per 20 min |
| `youtube-4k` | 4K source going to YouTube (`--hevc` halves the size) | ~6-10 GB per 20 min |
| `reel` | Instagram reels / Shorts, 1080x1920 60 fps ~19 Mbps | ~70 MB per 30 s |
| `whatsapp` | Sending a preview to someone | ~40 MB per 2 min |
| `archive` | Keeping a master copy small (H.265) | ~1/3 of the source |
| `review` | Fast draft to check the cut on a phone | tiny |

## Rules
- `probe.json` says `hdr: true` -> always add `--sdr` (unless the user wants HDR), or it looks washed out on most phones.
- Export once at the end. Every intermediate step in this repo already renders at high quality (CRF 18), so don't re-export between steps.
- Tell the user roughly how long it will take: `slow` preset at 1080p is about 1 to 2x real time on a laptop. If they're in a hurry, use `review` first to check, then the final.
- Always remind the user to watch the result before posting.
