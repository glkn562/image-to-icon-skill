---
name: image-to-icon
description: Create static transparent icon image assets from reference designs. Use when the user wants icons to visually match a reference screenshot, moodboard, landing page, app UI, or brand system, especially when they say not to draw icons in code, not to use inline SVG, not to invent a new icon style, to extract or recreate icons as image assets, to upscale icons, or to make/import/paste transparent icon images into an app.
---

# Image To Icon

Use this skill when icons must come from a visual reference system instead of being hand-coded or redrawn as simplified SVGs.

The output is a set of static image assets, usually transparent PNGs, placed in the app like any other asset. Do not satisfy this request by creating inline SVG components, CSS drawings, icon-font glyphs, or approximate vector doodles.

## Workflow

1. Inspect the reference image first.
   - Identify every icon the user wants.
   - Note subject, pose, composition, stroke weight, fill/shading, texture, and spacing.
   - Note whether the reference icons are flat vector, inked, shaded, scanned, hand-drawn, pixel art, 3D, clay, glass, etc.
   - If there is an existing screenshot of a bad result, identify overlap/layout problems separately from icon asset problems.

2. Decide the asset source.
   - If the user explicitly wants exact existing artwork extracted, crop/mask from the supplied reference only after confirming that extraction is acceptable.
   - If the user wants new reusable icons that match the reference, generate image assets from the reference style. Do not crop the reference as a shortcut.
   - If image generation is available, generate transparent-background icons or a transparent icon sheet based on the reference.
   - If a sheet is easier to keep consistent, generate one sheet first, then split it into standalone files.

3. Generate or create assets as images.
   - Prefer PNG for detailed graphite, ink, texture, shading, or scanned/hand-rendered visual systems.
   - Use SVG only when the requested style is genuinely clean vector geometry and the user accepts vector assets.
   - Keep each icon standalone with transparent background and enough padding.
   - Keep the family consistent: same scale logic, stroke density, contrast, angle, and level of detail.
   - Make the artwork large enough for the target UI, then downsize in CSS. Tiny source icons look bad when scaled up.

4. Split sheets into individual files.
   - If generation returns a multi-icon sheet, split it into one file per icon.
   - Use `scripts/split_icon_sheet.py` for simple grid sheets.
   - Trim transparent bounds, but leave modest padding so placement does not clip shadows or strokes.
   - Use `--remove-light-background` when a generated sheet has a white/paper/checkerboard-looking background baked into the image.
   - Use `--upscale-to` when extracted icons are too small for crisp placement.

5. Wire assets into the app.
   - Put files under the project asset path, e.g. `public/icons/`.
   - Import/place the image files (`img`, `next/image`, CSS background, etc.).
   - Remove old inline SVG/icon code for those icons.
   - Size and position assets with CSS; do not recreate the artwork in code.

6. Verify visually.
   - Build/run the app.
   - Screenshot the relevant viewport.
   - Check that icons render as image assets, backgrounds are transparent, and text does not overlap.
   - Fix layout collisions separately from asset generation.

## Hard Rules

- Do not invent a new icon style when the user provided a reference.
- Do not replace image-asset requests with code-drawn SVG components.
- Do not trace or simplify detailed reference icons into worse vectors unless the user asks for vectorization.
- Do not leave generated sheets as one asset when the app needs individual icons.
- Do not leave a white, paper, or checkerboard background inside icon PNGs when the user asked for transparent assets.
- Do not call work complete without checking the rendered page/surface.

## Useful Script

Use `scripts/split_icon_sheet.py` when a transparent or light-background icon sheet needs to become individual PNG files. It can split a regular grid, remove light backgrounds into alpha, trim transparent bounds, add padding, and upscale small icons.

Example:

```bash
python path/to/image-to-icon/scripts/split_icon_sheet.py \
  --sheet ./icon-sheet.png \
  --out ./public/icons \
  --names camel,lion,child,tree,mountain,figure,diagram,trail \
  --cols 4 \
  --rows 2 \
  --remove-light-background \
  --upscale-to 512
```

Then use the generated files in the application as static assets.

## Placement Checklist

- Confirm the app points at the PNG files, not old inline SVG or icon component code.
- Confirm transparent areas are actually transparent by viewing the icon on a contrasting background.
- Confirm icons do not blur at their rendered size.
- Confirm icon spacing and surrounding text match the reference layout.
- Keep layout/typography fixes separate from icon asset fixes so one does not mask the other.
