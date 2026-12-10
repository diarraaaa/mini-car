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

## It is live

**https://diarraaaa.github.io/mini-car/**

### How the deploy works, and how to update it

GitHub Pages serves the **`gh-pages` branch**, whose root is a copy of this
`site/` folder. To publish changes:

```
python site/build.py
git add -A && git commit -m "..." && git push
git subtree push --prefix=site origin gh-pages
```

That last line is the one that actually updates the live site. Pushing to
`main` alone changes the repo but not the site.

### Why it is done this way

There is a workflow at `.github/workflows/deploy-site.yml` that would do
all of this automatically on every push. It is currently **not running**,
because GitHub Actions is disabled on this account:

> The job was not started because your account is locked due to a billing
> issue.

Once that is resolved, the workflow takes over and the `git subtree push`
step becomes unnecessary — switch Pages back to "GitHub Actions" as the
source under Settings → Pages. Until then, the manual subtree push is the
way, and it needs no Actions minutes at all.

