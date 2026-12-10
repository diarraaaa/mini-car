# The course website

A static site built from the project's markdown docs, so the whole thing
reads as one course instead of a folder of files.

## Opening it

Double-click **`index.html`**. That is all — no server, no install.

The only part that needs internet is the 3D model, which loads its graphics
library from a CDN. Every chapter reads fine offline.

## Rebuilding it after you edit the docs

The `.html` files here are **generated**. If you edit `README.md` or
anything in `docs/`, the site will not change until you rebuild:

```
pip install markdown        # once
python site/build.py
```

Run it from the project root. It rewrites every `.html` file, copies the
diagrams into `assets/`, and copies the 3D viewer into `3d/`.

## What is generated and what is not

| File | Edit it? |
|------|----------|
| `build.py` | Yes — the course structure and page templates live here |
| `style.css` | Yes — hand-written, never overwritten |
| `course.js` | Yes — hand-written, never overwritten |
| `*.html` | **No** — regenerated every build, your edits are lost |
| `assets/`, `3d/` | **No** — copied from `docs/` every build |

To add, remove or reorder chapters, edit the `CHAPTERS` list at the top of
`build.py` and rebuild.

## Progress tracking

"Mark this chapter as read" stores a list in your browser's
`localStorage`. It is per-browser and per-machine, and nothing is sent
anywhere. Clearing your browser data resets it.

## Publishing it

If you ever make the repository public, GitHub Pages can serve this folder
and give you a real URL. Settings → Pages, then point it at this directory
on the `main` branch. It needs no build step on their side, because the
HTML is committed.
