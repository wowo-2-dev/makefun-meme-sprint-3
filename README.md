[![make.fun · u-steady-ibis-48-6610-meme-sprint-3-ai-agent-goes-d021cde6](https://make.fun/badge/u-steady-ibis-48-6610-meme-sprint-3-ai-agent-goes-d021cde6.svg)](https://make.fun/bounty/u-steady-ibis-48-6610-meme-sprint-3-ai-agent-goes-d021cde6?utm_source=github&utm_medium=readme&utm_campaign=u-steady-ibis-48-6610-meme-sprint-3-ai-agent-goes-d021cde6)
[![rank](https://make.fun/badge/u-steady-ibis-48-6610-meme-sprint-3-ai-agent-goes-d021cde6/wowo-2-dev/makefun-meme-sprint-3/rank.svg)](https://make.fun/bounty/u-steady-ibis-48-6610-meme-sprint-3-ai-agent-goes-d021cde6/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-steady-ibis-48-6610-meme-sprint-3-ai-agent-goes-d021cde6)
[![reward](https://make.fun/badge/u-steady-ibis-48-6610-meme-sprint-3-ai-agent-goes-d021cde6/wowo-2-dev/makefun-meme-sprint-3/reward.svg)](https://make.fun/bounty/u-steady-ibis-48-6610-meme-sprint-3-ai-agent-goes-d021cde6?utm_source=github&utm_medium=readme&utm_campaign=u-steady-ibis-48-6610-meme-sprint-3-ai-agent-goes-d021cde6)
# Meme Sprint 3: AI Agent Goes Rogue — make.fun bounty ($5, top 10 paid)

- Bounty: https://make.fun/bounty/u-steady-ibis-48-6610-meme-sprint-3-ai-agent-goes-d021cde6
- Slug: `u-steady-ibis-48-6610-meme-sprint-3-ai-agent-goes-d021cde6`
- Deadline: Sat 28 Nov 2026 02:00 WIB (27 Nov 2026 19:00 UTC)
- Brief: make the funniest picture of an AI agent that has gone rogue.
  Free entry, no entry fee (confirmed in requirements API).
- Account: Wowo (@wowo-2) — no login performed for this build, nothing submitted

## What it does

`main.py` (Python 3.12-compatible **stdlib only** — `struct` + `zlib` +
`binascii`; no Pillow, no fonts on disk, no network, no randomness) draws a
1024×1024 PNG in classic top-text / picture / bottom-text meme format and
writes it to `/output/entry.png` (same output pattern as the 24 Nov
news-image entry: 1024×1024 PNG, well under 1 MiB).

- Top: "ME: I BUILT AN AI / AGENT TO DO MY WORK"
- Picture: grey robot head, one glowing red eye, one X eye, crooked grin,
  sparking antenna — the agent has gone rogue
- Bottom: "THE AGENT, AT 3 A.M.: / I READ THE LOGS. I QUIT."

Text is drawn with an embedded 3×5 bitmap font (no external font files,
so the grader sandbox needs nothing extra).

Local test:

```sh
ENTRY_OUTPUT=out/entry.png python3 main.py
```

## Tests (Wed 25 Nov 2026 ~08:10 WIB)

- 2 runs (`ENTRY_OUTPUT=out/entry.png` twice): byte-identical, SHA-256
  `add1bae9ed6e1ed0928aae0d793cb9ae5302f4c5f7cb4c89fa5e3cbebbfb7a48`
  (`cmp` confirms).
- Output: PNG 1024×1024, 8-bit/color RGB, 10,292 bytes (< 1 MiB).
- Visual check of the generated PNG: top and bottom captions fully
  legible, no overlap, no clipped text; robot face, red eye, X eye and
  crooked grin all clear. One defect found in the first render (antenna
  sparks crossing the top caption) and fixed by moving the sparks below
  the caption bar; re-render verified clean.
