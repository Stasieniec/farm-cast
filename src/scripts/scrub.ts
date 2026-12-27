import Lenis from 'lenis';

// Three things make the scroll feel smooth:
// 1. Lenis gives the page itself some glide on wheel and trackpad (phones keep their own).
// 2. Every pinned scene follows the scroll on a spring, so it eases in and settles.
// 3. Film draws any moment between two rendered frames, so there is no frame to snap to.

export const calm = matchMedia('(prefers-reduced-motion: reduce)').matches;

let lenis: Lenis | undefined;
export function glide() {
  if (!calm && !lenis) lenis = new Lenis({ autoRaf: true, lerp: 0.09, anchors: true });
}

const VERT = `attribute vec2 p; varying vec2 uv;
void main(){ uv = vec2(p.x, 1. - p.y); gl_Position = vec4(p * 2. - 1., 0., 1.); }`;

// a, b: neighbouring frames. flow: motion maps from render/flow.py, 8 pairs per row, forward half then
// backward half. Each frame is pulled along the motion to time t, then the two are mixed.
// key > 0 makes the flat background transparent, so it always matches the page colour exactly.
const FRAG = `precision highp float; varying vec2 uv;
uniform sampler2D a, b, flow; uniform float t, tile, range, moving; uniform vec2 grid, cell, size; uniform vec3 bg; uniform float key;
vec2 motion(vec2 q, float half_) {
  vec2 inside = clamp(q, .5 / cell, 1. - .5 / cell);
  vec2 at = vec2(mod(tile, 8.) * 2. + half_, floor(tile / 8.)) + inside;
  return (texture2D(flow, at / grid).rg - 128. / 255.) * 2. * range / size;
}
void main(){
  vec2 f = vec2(0.), g = vec2(0.);
  if (moving > .5) { f = motion(uv, 0.); g = motion(uv, 1.); }
  vec3 c = mix(texture2D(a, uv - t * f).rgb, texture2D(b, uv - (1. - t) * g).rgb, t);
  float o = key > .5 ? smoothstep(.02, .06, distance(c, bg)) : 1.;
  gl_FragColor = vec4(c * o, o);
}`;

type Tex = { tex: WebGLTexture; frame: number; used: number };

/** Plays rendered frames on a canvas at any point in time. */
export class Film {
  private urls: string[];
  private blobs: (Blob | undefined)[] = [];
  private bitmaps = new Map<number, ImageBitmap>();
  private decoding = new Set<number>();
  private order: number[] = [];
  private at = 0;
  private started = false;
  private fetching = 0;
  private shown = '';
  private clock = 0;
  private flowReady = false;
  private gl: WebGLRenderingContext | null;
  private flat: CanvasRenderingContext2D | null = null;
  private u: Record<string, WebGLUniformLocation | null> = {};
  private pool: Tex[] = [];
  private canvas: HTMLCanvasElement;
  private flowUrl?: string;

  constructor(private box: HTMLElement) {
    // Phones get every other frame where motion maps can fill the gaps.
    const small = innerWidth < 700;
    this.urls = JSON.parse(box.dataset.frames!);
    if (small && box.dataset.flow2) this.urls = this.urls.filter((_, i, l) => i % 2 === 0 || i === l.length - 1);
    this.flowUrl = small ? box.dataset.flow2 : box.dataset.flow1;
    this.canvas = box.querySelector('canvas')!;
    this.gl = this.canvas.getContext('webgl', { alpha: true, antialias: false, premultipliedAlpha: true });
    if (this.gl) this.setup(this.gl, small ? 32 : 16);
    else this.flat = this.canvas.getContext('2d');
    this.canvas.addEventListener('webglcontextlost', (e) => { e.preventDefault(); this.gl = null; box.classList.remove('live'); });

    const n = this.urls.length, seen = new Set<number>();
    for (let step = n - 1; step >= 1; step = Math.floor(step / 2))
      for (let i = 0; i < n; i += step) if (!seen.has(i)) { seen.add(i); this.order.push(i); }
  }

  /** Starts downloading, coarse to fine, so the whole range works early and fills in. */
  load() {
    if (this.started) return;
    this.started = true;
    const next = async (): Promise<void> => {
      const i = this.order.shift();
      if (i === undefined) return;
      this.fetching++;
      try { this.blobs[i] = await (await fetch(this.urls[i])).blob(); this.decode(); } catch { /* skip it */ }
      this.fetching--;
      return next();
    };
    for (let k = 0; k < 6; k++) next();
    if (this.gl && this.flowUrl) this.loadFlow(this.flowUrl);
  }

  /** Everything is downloaded, so it can play without holes. */
  get ready() { return this.started && !this.order.length && this.fetching === 0; }

  /** t from 0 to 1 */
  seek(t: number) {
    this.at = Math.min(1, Math.max(0, t)) * (this.urls.length - 1);
    // Without motion maps (the crates, where things fall too fast to track) only whole frames look right.
    if (!this.flowUrl) this.at = Math.round(this.at);
    this.decode();
    this.paint();
  }

  private bitmap(b: Blob) {
    return createImageBitmap(b, { premultiplyAlpha: 'none', colorSpaceConversion: 'none' }).catch(() => createImageBitmap(b));
  }

  private async loadFlow(url: string) {
    try {
      const map = await this.bitmap(await (await fetch(url)).blob()), gl = this.gl;
      if (!gl) return;
      gl.activeTexture(gl.TEXTURE2);
      this.texture(gl);
      gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGB, gl.RGB, gl.UNSIGNED_BYTE, map);
      gl.uniform2f(this.u.grid, 16, map.height / 56);
      gl.uniform2f(this.u.cell, map.width / 16, 56);
      map.close();
      this.flowReady = true;
      this.shown = '';
      this.paint();
    } catch { this.flowUrl = undefined; }
  }

  /** Keeps the frames around the current moment decoded, and lets go of the rest. */
  private decode() {
    // The crates play forward, so look ahead there.
    const mid = this.at + (this.flowUrl ? 0 : 3);
    const near = [...this.blobs.keys()].filter((i) => this.blobs[i]).sort((x, y) => Math.abs(x - mid) - Math.abs(y - mid)).slice(0, 8);
    for (const [i, b] of this.bitmaps) if (!near.includes(i) && this.bitmaps.size > 8) { b.close(); this.bitmaps.delete(i); }
    for (const i of near) {
      if (this.decoding.size >= 4) break;
      if (this.bitmaps.has(i) || this.decoding.has(i)) continue;
      this.decoding.add(i);
      this.bitmap(this.blobs[i]!).then((b) => { this.bitmaps.set(i, b); }, () => { this.blobs[i] = undefined; })
        .finally(() => { this.decoding.delete(i); this.paint(); this.decode(); });
    }
  }

  private paint() {
    const lo = Math.min(Math.floor(this.at), this.urls.length - 2), has = (i: number) => this.bitmaps.has(i) || this.pool.some((x) => x.frame === i);
    let a = lo, b = lo + 1, t = this.at - lo;
    if (!has(a) || !has(b)) {
      // Not here yet: hold the closest frame that is.
      let best = -1;
      for (const i of [...this.bitmaps.keys(), ...this.pool.map((x) => x.frame)])
        if (i >= 0 && (best < 0 || Math.abs(i - this.at) < Math.abs(best - this.at))) best = i;
      if (best < 0) return;
      a = b = best; t = 0;
    }
    const id = `${a} ${b} ${t.toFixed(3)}`;
    if (id === this.shown) return;
    if (this.gl) this.draw(this.gl, a, b, t);
    else if (this.flat) {
      const m = this.bitmaps.get(t > 0.5 ? b : a);
      if (!m) return;
      if (this.canvas.width !== m.width) { this.canvas.width = m.width; this.canvas.height = m.height; }
      this.flat.drawImage(m, 0, 0);
    } else return;
    if (!this.shown) this.box.classList.add('live');
    this.shown = id;
  }

  private draw(gl: WebGLRenderingContext, a: number, b: number, t: number) {
    const A = this.upload(gl, a, b), B = this.upload(gl, b, a);
    gl.activeTexture(gl.TEXTURE0); gl.bindTexture(gl.TEXTURE_2D, A.tex);
    gl.activeTexture(gl.TEXTURE1); gl.bindTexture(gl.TEXTURE_2D, B.tex);
    gl.uniform1f(this.u.t, t);
    gl.uniform1f(this.u.tile, a);
    gl.uniform1f(this.u.moving, this.flowReady && a !== b ? 1 : 0);
    gl.drawArrays(gl.TRIANGLES, 0, 3);
  }

  private upload(gl: WebGLRenderingContext, frame: number, keep: number): Tex {
    let x = this.pool.find((q) => q.frame === frame);
    if (!x) {
      const m = this.bitmaps.get(frame)!;
      if (this.canvas.width !== m.width || this.canvas.height !== m.height) {
        this.canvas.width = m.width; this.canvas.height = m.height;
        gl.viewport(0, 0, m.width, m.height);
        gl.uniform2f(this.u.size, m.width, m.height);
      }
      x = this.pool.filter((q) => q.frame !== keep).sort((p, q) => p.used - q.used)[0];
      gl.activeTexture(gl.TEXTURE0);
      gl.bindTexture(gl.TEXTURE_2D, x.tex);
      gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGB, gl.RGB, gl.UNSIGNED_BYTE, m);
      x.frame = frame;
    }
    x.used = ++this.clock;
    return x;
  }

  private texture(gl: WebGLRenderingContext) {
    const tex = gl.createTexture()!;
    gl.bindTexture(gl.TEXTURE_2D, tex);
    for (const [k, v] of [[gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE], [gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE], [gl.TEXTURE_MIN_FILTER, gl.LINEAR], [gl.TEXTURE_MAG_FILTER, gl.LINEAR]])
      gl.texParameteri(gl.TEXTURE_2D, k, v);
    return tex;
  }

  private setup(gl: WebGLRenderingContext, range: number) {
    const prog = gl.createProgram()!;
    for (const [type, src] of [[gl.VERTEX_SHADER, VERT], [gl.FRAGMENT_SHADER, FRAG]] as const) {
      const s = gl.createShader(type)!;
      gl.shaderSource(s, src); gl.compileShader(s); gl.attachShader(prog, s);
    }
    gl.linkProgram(prog);
    gl.useProgram(prog);
    gl.bindBuffer(gl.ARRAY_BUFFER, gl.createBuffer());
    gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([0, 0, 2, 0, 0, 2]), gl.STATIC_DRAW);
    const p = gl.getAttribLocation(prog, 'p');
    gl.enableVertexAttribArray(p);
    gl.vertexAttribPointer(p, 2, gl.FLOAT, false, 0, 0);
    gl.pixelStorei(gl.UNPACK_ALIGNMENT, 1);
    gl.pixelStorei(gl.UNPACK_COLORSPACE_CONVERSION_WEBGL, gl.NONE);
    for (const k of ['a', 'b', 'flow', 't', 'tile', 'range', 'moving', 'grid', 'cell', 'size', 'bg', 'key']) this.u[k] = gl.getUniformLocation(prog, k);
    gl.uniform1i(this.u.a, 0); gl.uniform1i(this.u.b, 1); gl.uniform1i(this.u.flow, 2);
    gl.uniform1f(this.u.range, range);
    const bg = this.box.dataset.key;
    gl.uniform1f(this.u.key, bg ? 1 : 0);
    if (bg) gl.uniform3f(this.u.bg, ...([1, 3, 5].map((i) => parseInt(bg.slice(i, i + 2), 16) / 255) as [number, number, number]));
    this.pool = [0, 1, 2, 3].map(() => ({ tex: this.texture(gl), frame: -1, used: 0 }));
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

/** Calls draw(p) with the scroll progress of a pinned track, and near() when it is about to be needed. */
export function pin(track: HTMLElement, draw: (p: number) => void, near: () => void) {
  // A critically damped spring: no jump in speed when the scroll starts or stops, and no overshoot.
  const STIFF = 11; // higher follows the scroll more tightly
  let p = -1, v = 0, last = 0, visible = false, raf = 0;
  const target = () => {
    const r = track.getBoundingClientRect();
    return Math.min(1, Math.max(0, -r.top / Math.max(1, r.height - innerHeight)));
  };
  const tick = (now: number) => {
    const goal = target(), dt = Math.min(0.05, last ? (now - last) / 1000 : 1 / 60);
    last = now;
    if (p < 0 || calm) { p = goal; v = 0; }
    else {
      const x = p - goal, k = (v + STIFF * x) * dt, e = Math.exp(-STIFF * dt);
      p = goal + (x + k) * e;
      v = (v - STIFF * k) * e;
      if (Math.abs(p - goal) < 0.00002 && Math.abs(v) < 0.0002) { p = goal; v = 0; }
    }
    draw(p);
    if (visible && p !== goal) raf = requestAnimationFrame(tick);
    else raf = last = 0;
  };
  const kick = () => { if (visible && !raf) raf = requestAnimationFrame(tick); };
  addEventListener('scroll', kick, { passive: true });
  addEventListener('resize', kick);
  new IntersectionObserver(([e]) => { visible = e.isIntersecting; if (visible) near(); kick(); }, { rootMargin: '120% 0px' }).observe(track);
}

/**
 * Plays draw(p) from 0 to 1 on its own clock once the scene fills the screen, and keeps going when the
 * scroll stops. Scrolling back above the scene rewinds it, so it plays again on the next visit.
 */
export function play(track: HTMLElement, seconds: number, film: Film, draw: (p: number) => void) {
  const PATIENCE = 2500; // ms to wait for the last frames before starting anyway
  let p = -1, last = 0, waited = 0, raf = 0;
  const set = (x: number) => { if (x !== p) draw((p = x)); };
  const tick = (now: number) => {
    const r = track.getBoundingClientRect(), dt = last ? Math.min(100, now - last) : 0;
    last = now;
    raf = 0;
    if (p < 0) set(0);
    if (r.top >= innerHeight) { set(0); last = waited = 0; return; }
    if (calm || r.bottom <= 0) { set(1); last = 0; return; }
    if (p > 0 || r.top < innerHeight * 0.35) {
      waited += dt;
      if (p > 0 || film.ready || waited > PATIENCE) set(Math.min(1, p + dt / 1000 / seconds));
    }
    if (p < 1) raf = requestAnimationFrame(tick);
    else last = 0;
  };
  const kick = () => { if (!raf) raf = requestAnimationFrame(tick); };
  // Far away, only the crossing itself matters: rewind when it ends up below, finish when above.
  new IntersectionObserver(([e]) => { if (e.isIntersecting) film.load(); }, { rootMargin: '120% 0px' }).observe(track);
  new IntersectionObserver(kick).observe(track);
}
