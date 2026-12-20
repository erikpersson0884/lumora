# Copilot prompt: switch the app logo to "Lumora" logo A (Power waves)

Copy everything in the block below into GitHub Copilot Chat (Agent mode if available),
after copying the files from this package into your repo (see "File placement" at the bottom).

---

```
Replace the current app logo and icons with the new Lumora logo ("Power waves").
The new assets are already added to the repo under `assets/logo/` (svg/ and png/ folders
plus favicon.ico). Do not redraw or modify the artwork; only wire the files in.

Brand values (use these anywhere a color is needed):
- Tile / dark background: #0e1a13
- Logo stroke (off-white): #e8f0ea
- Accent green: #22c55e
- Text on dark surfaces: #e8f0ea, secondary text #a9bfb0

Tasks:
1. Find every place the old logo, favicon, or app icon is referenced: HTML <link rel="icon">,
   header/navbar/sidebar components, login/splash screens, README, manifest.json / PWA config,
   Electron/Tauri/Capacitor/iOS/Android icon configs, Open Graph / meta tags, and any hardcoded
   <img> or inline <svg> logos. List them before changing anything.
2. Header / in-app logo: use `assets/logo/svg/lumora-logo.svg` at 40px next to the text
   "Lumora" (font-weight 700, 22px, letter-spacing -0.3px, color #e8f0ea). Keep the
   existing layout, spacing and click behavior (e.g. link to home). Add alt text "Lumora".
3. Favicon: set `favicon.ico` plus `png/lumora-logo-32.png` and `png/lumora-logo-16.png`,
   and `svg/lumora-logo.svg` as an SVG icon (`<link rel="icon" type="image/svg+xml" ...>`).
4. Apple touch icon: `png/lumora-logo-square-180.png` (square, no rounded corners, the OS masks it).
5. PWA / web manifest: icons at 192 and 512 using `png/lumora-logo-square-192.png` and
   `png/lumora-logo-square-512.png` (purpose "any maskable"); set `theme_color` and
   `background_color` to #0e1a13.
6. Native/desktop/mobile app icon (only if this repo has those targets): generate the required
   sizes from `png/lumora-logo-1024.png` (or the square variant where the platform applies its own mask)
   using the project's existing tooling.
7. Social/meta: update og:image / twitter:image if a logo is used there.
8. Delete the old logo files only if nothing else references them; otherwise leave them and tell me.
9. Use the project's existing asset conventions and import style (public/, static/, src/assets/ ...).
   If the assets must live elsewhere, move/copy them and update paths accordingly.
10. Do not change app behavior, routes or unrelated styling. Run the build/lint/tests, and
    summarize each file you changed.

Acceptance: the new green power-symbol-with-signal logo shows in the header, browser tab,
home-screen/app icon and README; no references to the old logo remain.
```

---

## File placement

Copy the `assets/logo/` contents from this package into your repo:

| File | Use |
|---|---|
| `svg/lumora-logo.svg` | Primary logo (rounded dark tile). Header, README, SVG favicon |
| `svg/lumora-logo-mark.svg` | Transparent mark only, no tile. For use on your own dark backgrounds |
| `svg/lumora-logo-square.svg` | Square tile, no rounded corners. For platforms that apply their own mask |
| `png/lumora-logo-{16..1024}.png` | Rounded-tile PNGs at common sizes |
| `png/lumora-logo-square-{180,192,512}.png` | Apple touch icon and PWA icons |
| `favicon.ico` | Multi-size favicon (16–256) |
