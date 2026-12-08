# Phase 2 and Phase 3 Modernization Summary

## What changed

1. Startup lifecycle was moved to a modern `setup_hook` flow in [main.py](main.py).
2. Cogs are loaded once at startup instead of repeatedly in `on_ready`.
3. Lavalink node connection now uses environment-based settings (`LAVALINK_URL`, `LAVALINK_PASSWORD`).
4. Music cog was rewritten for a Wavelink v3-compatible queue/player flow.
5. Dependencies are pinned to tested stable versions in [requirements.txt](requirements.txt).
6. Docker image was modernized to Python 3.13 slim with non-root execution.
7. Lavalink config disables deprecated default YouTube source in [lavalink/application.yml](lavalink/application.yml).
8. Added [.env.example](.env.example) as a safe configuration template.

## Dependency targets

- `wavelink==3.5.2`
- `discord.py[voice]==2.7.1`
- `python-dotenv==1.2.4`

## Operational notes

1. Rotate existing production secrets/tokens if they were ever committed.
2. For YouTube playback with Lavalink v4, configure the official youtube-source plugin.
3. Ensure `LAVALINK_URL` is reachable from the bot process (`lavalink:2333` in Docker).

## Quick start

1. Copy `.env.example` to `.env` or `.env.prod` and set real values.
2. Start Lavalink and bot via Docker Compose.
3. Use `!play <query or url>`, then `!skip`, `!pause`, `!resume`, `!stop`, `!disconnect`.
