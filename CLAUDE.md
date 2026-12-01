# Dial Deck website: context for Claude sessions

This repo is public and GitHub Pages serves it at https://onesectolive.com/dialdeck/, so keep this file free of
anything private.

- **The full project context** (the app, all folders and repos, how Hima works, the log of what happened) is in
  `CLAUDE.md` in the Dial Deck app folder, `CallsWidget` on the Mac's Desktop. Read that first.
- One page: `index.html` (inline CSS, no build step), pictures in `img/`. Its look matches the onesectolive.com
  homepage (white and blue, Fraunces and Inter); the homepage repo is CHVrolledout/CHVrolledout.github.io and
  belongs to the portfolio-website session.
- Google Play numbers update themselves: `.github/workflows/play-stats.yml` runs `scripts/play_stats.py` every day,
  which reads the public Play page and fills the `<b data-play="…">` tags in `index.html` and `play.json`
  (`{"downloads","released","updated"}`, read by the homepage; keep the keys). Run it by hand from the Actions tab.
- Links use `https://onesectolive.com/...`; support email support@onesectolive.com.
- Push only with Hima's OK in chat.
