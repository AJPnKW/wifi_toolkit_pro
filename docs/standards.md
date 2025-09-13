# Standards

## Naming
- lowercase, underscores, no spaces

## Logging
- Level: DEBUG
- Format: NDJSON + readable mirror
- Rotation: Daily
- Paths:
  - logs/app/*.ndjson
  - logs/etl/*.ndjson
  - logs/web/*.ndjson

## Modes
- simulate
- dry-run
- live

## Exports
- CSV, JSON, TXT
- M3U/M3U8 for IPTV
