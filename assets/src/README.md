# Regenerating the banner and footer

These are generated, not hand-drawn, so they stay a pixel-perfect match to the real
pipeline in `src/app/agents/registry.py` and the tier colors in `web/src/styles/index.css`.

```bash
npm install          # fetches the two webfonts into node_modules/@fontsource
python3 make_banner.py ../      # writes ../banner-dark.svg and ../banner-light.svg
python3 make_footer.py ../      # writes ../footer-dark.svg and ../footer-light.svg
```

To add or move an agent, edit the `TIERS` list at the top of `make_banner.py` (also used
by `make_footer.py`) — label, tier color key, and the list of agent names in that tier —
then rerun both scripts. The animation timeline (`T_START` … `T_FADE`) and the palette
dicts (`DARK` / `LIGHT`) are in the same file if the look needs to change.

Badges in `../badges/` are static SVGs made with `badge-maker`
(`npx badge-maker label message '#hex' > badge.svg`), not shields.io, so they render with
no network access and never go stale or rate-limit.
