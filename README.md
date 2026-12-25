# PARLA

A 13-week spoken Italian course for beginners. Plain HTML, no build step, no server, no AI calls.

- App: `index.html`. Offline support: `sw.js`. Install details: `manifest.webmanifest`.
- Progress is stored in the browser under keys starting with `parla-`. Nothing personal belongs in this repo.
- Release: raise `VERSION` in `index.html`, run `python3 tests/test.py`, push to `main`. If a font or icon changes, also raise `CACHE` in `sw.js`.
- Tests need Python with Playwright and Chromium.
- Fonts: Bricolage Grotesque and Atkinson Hyperlegible, licences in `fonts/`.
