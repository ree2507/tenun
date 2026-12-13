# AGENTS.md — Tenun 3D Mockup

Static WebAR page for "Desain Motif Tenun Digital Batu Karampuana — Desa Towale": a
`<model-viewer>` outfit whose geometry is generated procedurally by `scripts/build_glb.py`,
plus MQTT camera sync between viewers. No bundler, no package manager, no tests, no CI.
Deployed from `main` to https://ree2507.github.io/tenun/.

## Run locally

```bash
python3 -m http.server 8123   # http://127.0.0.1:8123
```

Serve over HTTP; opening `index.html` via `file://` breaks the GLB/module fetch.

## Regenerate the model

```bash
python3 scripts/build_glb.py  # needs Pillow (13.0.0 installed here)
```

Rewrites `outfit.glb` (202 KB, 17 primitives) **and** `textile.png` (128×416, 16-colour
posterize of `masterJPG2.jpg`). Both are generated — never hand-edit them.

## Deploy

```bash
git push origin main          # GitHub Pages serves repo root; no workflow file
```

Check `/`, `/outfit.glb` and `/qr.png` return 200 on the Pages URL after pushing.

## Verify (there is no test suite)

Manual, per `context/PRD.md` §8: page loads, `mv.loaded === true` at 1400×900 and
390×844, no horizontal overflow, the dimension rules hug the image edges, mouse wheel
scrolls the page until the viewer is clicked. AR needs a physical Android phone;
`canActivateAR` is false on desktop.

## Layout

- `index.html` — page plus inline CSS/JS: viewer, meaning/spec/static-design sections, MQTT sync.
- `scripts/build_glb.py` — parametric geometry and a hand-written GLB writer.
- `outfit.glb`, `textile.png`, `qr.png` — generated, but committed.
- `assets/*.png` — motif swatches; `masterJPG2.jpg`, `mockup1.png` — design sources.
- `context/PRD.md` (locked decisions, §6), `context/status.md` (session log).
- `revisi/*.png`, `slide.png`, `capaian-mata-kuliah*.png` — assignment/revision scans, unused by the page.

## Conventions

- Everything user-facing is Indonesian: UI copy, code comments, README, PRD, commit subjects.
- Commit subjects: one line, Indonesian, optional `Area: detail` prefix (`Kamera: …`, `Mobile: …`, `Sync: …`).
- `index.html` stays one file: CSS in a single `<style>` block in `<head>` using the theme vars
  (`--bg --ink --dim --body --line --accent`), JS in one inline script at the end.
- Model space: meters, Y up, figure 1.74 m tall.
- Python: English identifiers, Indonesian comments. Geometry = `Part` objects appended in `build()`;
  materials limited to `["textile", "white", "skin", "navy"]`.
- Append a dated entry to `context/status.md` per session instead of rewriting history.

## Pitfalls

- Vendor versions are pinned: model-viewer 4.0.0 and mqtt 5.10.1 from unpkg. Bumping either can break AR.
- The MQTT room `tenun-f0925-2026-7f3a` is hardcoded in `index.html` (and named in PRD). Two classes
  on the same link will sync camera state with each other.
- `min/max-camera-orbit` with `auto` for the radius clamps the fit and crops the head; radii are
  explicit `1m`..`8m` with camera at `3.9m`. Don't revert to `auto`.
- `qr.png` does not point here: it encodes `https://asblr.com/s3a0Gz4` (Assemblr). `newBarcode.png` is its source.
- No `.usdz`, so iPhone Quick Look/Safari AR are untested; AR path is Android Scene Viewer only.
- `scripts/build_glb.py` asserts face winding (`part.finish() > 0`); a model that renders inside-out
  means a lathe profile order or angle is wrong.
- Only stdlib + Pillow — keep it that way; the GLB writer is ~90 lines of `struct`, not a library gap.
- `tools/` and `__pycache__/` are gitignored.
