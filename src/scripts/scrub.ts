// Plays a list of image frames on a canvas. Frames load coarse to fine, so scrolling works
// after the first few and gets smoother as the rest arrive.
export class Scrub {
  private frames: (HTMLImageElement | undefined)[] = [];
  private order: number[] = [];
  private shown = -1;
  private want = 0;
  private started = false;
  private ctx: CanvasRenderingContext2D;
  private urls: string[];

  constructor(private box: HTMLElement) {
    this.urls = JSON.parse(box.dataset.frames!);
    // Phones get every other frame.
    if (innerWidth < 700) this.urls = this.urls.filter((_, i, a) => i % 2 === 0 || i === a.length - 1);
    this.ctx = box.querySelector('canvas')!.getContext('2d')!;
    const n = this.urls.length, seen = new Set<number>();
    for (let step = n - 1; step >= 1; step = Math.floor(step / 2))
      for (let i = 0; i < n; i += step) if (!seen.has(i)) { seen.add(i); this.order.push(i); }
  }

  load() {
    if (this.started) return;
    this.started = true;
    const next = async (): Promise<void> => {
      const i = this.order.shift();
      if (i === undefined) return;
      const img = new Image();
      img.src = this.urls[i];
      try { await img.decode(); this.frames[i] = img; this.paint(); } catch { /* skip a frame that failed */ }
      return next();
    };
    for (let k = 0; k < 6; k++) next();
  }

  /** t from 0 to 1 */
  seek(t: number) {
    this.want = Math.round(Math.min(1, Math.max(0, t)) * (this.urls.length - 1));
    this.paint();
  }

  private paint() {
    let best = -1;
    for (let i = 0; i < this.urls.length; i++)
      if (this.frames[i] && (best < 0 || Math.abs(i - this.want) < Math.abs(best - this.want))) best = i;
    if (best < 0 || best === this.shown) return;
    const img = this.frames[best]!, c = this.ctx.canvas;
    if (c.width !== img.naturalWidth) { c.width = img.naturalWidth; c.height = img.naturalHeight; }
    this.ctx.clearRect(0, 0, c.width, c.height);
    this.ctx.drawImage(img, 0, 0);
    if (this.shown < 0) this.box.classList.add('live');
    this.shown = best;
  }
}

/** Piecewise linear map through [x, y] points. */
export const along = (x: number, pts: [number, number][]) => {
  if (x <= pts[0][0]) return pts[0][1];
  for (let i = 1; i < pts.length; i++)
    if (x <= pts[i][0]) {
      const [a, b] = pts[i - 1], [c, d] = pts[i];
      return b + ((d - b) * (x - a)) / (c - a);
    }
  return pts[pts.length - 1][1];
};

/** Calls draw(p) with the smoothed scroll progress of a pinned track, and loads its frames when near. */
export function pin(track: HTMLElement, draw: (p: number) => void, near: () => void) {
  const calm = matchMedia('(prefers-reduced-motion: reduce)').matches;
  let p = -1, visible = false, raf = 0;
  const target = () => {
    const r = track.getBoundingClientRect();
    return Math.min(1, Math.max(0, -r.top / Math.max(1, r.height - innerHeight)));
  };
  const tick = () => {
    const t = target();
    p = p < 0 || calm ? t : p + (t - p) * 0.16;
    if (Math.abs(t - p) < 0.0004) p = t;
    draw(p);
    raf = visible && p !== t ? requestAnimationFrame(tick) : 0;
  };
  const kick = () => { if (visible && !raf) raf = requestAnimationFrame(tick); };
  addEventListener('scroll', kick, { passive: true });
  addEventListener('resize', kick);
  new IntersectionObserver(([e]) => { visible = e.isIntersecting; if (visible) near(); kick(); }, { rootMargin: '120% 0px' }).observe(track);
}
