# farm-cast.com

Landing page for farm-cast. Astro, static output, plus a small script that plays rendered
frames on a canvas as the page scrolls (`src/scripts/scrub.ts`).

## Work on it

```bash
npm install
npm run dev        # http://localhost:4321
npm run build      # writes dist/
```

All copy, contact details and image credits are in `src/copy/`: `en.ts` for farm-cast.com and `pl.ts` for farm-cast.com/pl/.
Both have the same fields and the pages share every component. The Polish is written on its own instead of translated line by line.
Sections are in `src/components/`, colours and type in `src/styles/global.css`.
Images go through `astro:assets` and are converted to WebP at build time.

## 3D frames

The growing bed, crates, potato field and close-up are rendered in Blender (Cycles, CPU is enough)
by the scripts in `render/`, then saved as WebP in `src/assets/frames/<bed|crates|potato>/`.
`render/seq.sh` has the commands, `render/to_webp.py` converts the PNGs. The crate frames are flattened
onto the page blue (`crates 1.06 '#2450b4'`) to save space, so a new blue means converting them again. `src/data/caps.json` holds the position and size of every cap in
the last bed frame, so re-rendering that frame means copying its `.json` there too.

## Smooth scrolling

`src/scripts/scrub.ts` has three parts: Lenis for the glide of the page, a spring that every pinned
scene follows, and a WebGL player that draws the moments between two frames. For the last one,
`render/flow.py` measures how things move from frame to frame and writes `src/assets/flow/`; run it
again whenever the bed or potato frames change. The crates don't follow the scroll:
they play on their own clock once the scene fills the screen (`play()`), because mushrooms frozen in
mid-air look broken. They have every step of the simulation as a frame and no motion maps.
`STIFF` in `pin()` and `lerp` in `glide()` set how loose it all feels.

## Deploy

Live at https://farm-cast.com (www redirects to it), Cloudflare Worker `farm-cast-site`.

- Normal: connect this repo in the Cloudflare dashboard (Workers & Pages, farm-cast-site,
  Settings, Builds) so every push to `main` builds and deploys with `wrangler.jsonc`
  (Workers static assets). From a laptop, `npm run deploy` does the same.
- From a Claude cloud container: `npm run deploy:container`. Wrangler's asset upload fails
  there, so `scripts/deploy-from-container.mjs` bundles `dist/` into the Worker script instead.
  Same Worker name, so the two replace each other.
  The Worker script can be 64 MB uncompressed (Cloudflare docs, 2026-12-24); the site is 12.8 MB.

Cloudflare Web Analytics runs through the beacon in `src/layouts/Base.astro` (cookieless).
Mail for the domain is on Google Workspace. The contact address on the site is in `src/copy/`.

## Contact form

`src/components/Contact.astro` posts to `/api/contact`, handled by `worker/contact.js` in both kinds of deploy.
It mails the message through Cloudflare Email Service from form@farm-cast.com to the addresses in the Worker
secret `CONTACT_TO` (comma separated, each one a verified destination address in the Cloudflare account), with
reply-to set to the sender. Nothing is stored. Spam protection: a hidden field, a same-site check and at most
5 messages a minute per IP address. Without the secret every message fails and the visitor sees the email address.

The domain is deliberately not onboarded to Email Sending: verified addresses don't need it, and onboarding
adds a `p=reject` DMARC record that would also apply to the Google mailboxes.

## Images

- `src/assets/work/aerial-fields.jpg`: orthophoto © GUGiK with ARiMR potato fields coloured by
  Sentinel-2 canopy greenness, from the ziemniaki demo.
- `src/assets/work/region-fields.jpg`: the same fields on an OpenStreetMap-based map.
- `src/assets/work/mushroom-detector.jpg`: an image from the M18K dataset (Apache-2.0,
  github.com/abdollahzakeri/m18k) with the caps found by the pieczarki demo's detector drawn on it.
