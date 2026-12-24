// The last shot of the Jingle Bells video, remade: the couple's sleigh rides home over the Earth.
// Frame 0 here is second 72.9667 of the video. Ground, hooves and sleigh all move at one speed, so the horse goes forwards.
import { THREE, toon, flat, lights, canvasTex, sky, add, box, cyl, ball, group, rnd, clamp, lerp, ss, back, LAY } from '/engine/web/engine.js';
import { INK, P2, shape, line, dot, dark, light, torso, curls, hairCap } from '/engine/web/toon.js';

export const T0 = 72.9667, FRAMES = 117;
const R = 7;                                   // the Earth's radius in this little world
const STRIDE = 460, DUTY = .45, CYCLE = .6;     // trot: mm a hoof covers while planted, share of the cycle planted, seconds
const HS = .00086;                               // size of one horse unit in metres
export const SPEED = STRIDE * HS / (DUTY * CYCLE);   // m/s: exactly the speed of a planted hoof
const onEarth = x => Math.sqrt(R * R - x * x) - R;

// ------------------------------------------------ the horse, drawn side on, facing right. Units are mm, ground at y = 0.
const COAT = '#9a5327', FAR = '#6f3a1c', MANE = '#33190f', SOCK = '#f4ead8', HOOF = '#2a1c1a', LEATHER = '#3a1d22', GOLD = '#f2b829';
export function hoofAt(p, x0, lift) {          // where a hoof is at phase p (0..1); planted while p < DUTY
  p = ((p % 1) + 1) % 1; if (p < DUTY) return [x0 + STRIDE * (.5 - p / DUTY), 0, 0];
  const s = (p - DUTY) / (1 - DUTY); return [x0 + STRIDE * (-.5 + ss(s)), -lift * Math.sin(Math.PI * s), Math.sin(Math.PI * s)];
}
function bone(c, pts, ws, col, ink = 9) {       // a tapered limb through points, inked
  const run = g => { c.beginPath(); for (let i = 0; i < pts.length - 1; i++) { const [a, b] = [pts[i], pts[i + 1]], an = Math.atan2(b[1] - a[1], b[0] - a[0]), nx = -Math.sin(an), ny = Math.cos(an), u = ws[i] / 2 + g, v = ws[i + 1] / 2 + g; c.moveTo(a[0] + nx * u, a[1] + ny * u); c.lineTo(b[0] + nx * v, b[1] + ny * v); c.lineTo(b[0] - nx * v, b[1] - ny * v); c.lineTo(a[0] - nx * u, a[1] - ny * u); c.closePath(); } c.fill();
    pts.forEach((p, i) => { c.beginPath(); c.arc(p[0], p[1], ws[i] / 2 + g, 0, 7); c.fill(); }); };
  c.fillStyle = INK; run(ink); c.fillStyle = col; run(0);
}
function leg(c, hip, foot, a, b, side, col, far) {
  const [fx, fy, air] = foot, T = [fx - 14 - air * 30, fy - 92]; let dx = T[0] - hip[0], dy = T[1] - hip[1], d = Math.hypot(dx, dy);
  if (d > a + b - 1) { const k = d / (a + b - 1); a *= k; b *= k; }
  const an = Math.atan2(dy, dx), h = Math.acos(clamp((a * a + d * d - b * b) / (2 * a * d), -1, 1)), J = [hip[0] + a * Math.cos(an - h * side), hip[1] + a * Math.sin(an - h * side)];
  const toe = [fx + 16 - air * 70, fy - 38 + air * 26];
  bone(c, [hip, J, T], [side > 0 ? 190 : 230, 92, 64], col);
  bone(c, [[lerp(J[0], T[0], .46), lerp(J[1], T[1], .46)], T, toe], [70, 66, 62], far ? '#cfc3b2' : SOCK, 7);
  c.save(); c.translate(toe[0], toe[1]); c.rotate(air * .7);
  shape(c, P2(q => { q.moveTo(-42, -8); q.lineTo(34, -8); q.lineTo(58, 40); q.lineTo(-54, 40); q.closePath(); }), HOOF, { lw: 9, sh: 0 }); line(c, [[-10, 4], [24, 8]], '#ffffff', 7, .28); c.restore();
}
const sleighBell = (c, x, y, r, sw) => { c.save(); c.translate(x, y); c.rotate(sw); dot(c, 0, r, r, GOLD, 8); line(c, [[-r * .55, r * 1.25], [r * .55, r * 1.25]], INK, 7); dot(c, -r * .3, r * .6, r * .24, '#fff3c0'); c.restore(); };
export function drawHorse(c, t) {
  const ph = t / CYCLE, bob = -30 * (.5 - .5 * Math.cos(4 * Math.PI * ph + .6)), nod = Math.sin(4 * Math.PI * ph) * .035, sw = Math.sin(4 * Math.PI * ph + 1) * .25, flow = Math.sin(2 * Math.PI * ph * 2);
  c.lineJoin = c.lineCap = 'round';
  leg(c, [255, -965 + bob], hoofAt(ph + .5, 305, 190), 448, 442, 1, FAR, true);
  leg(c, [-430, -1040 + bob], hoofAt(ph, -440, 165), 530, 500, -1, FAR, true);
  c.save(); c.translate(0, bob);
  // tail, streaming behind
  const tail = P2(q => { q.moveTo(-600, -1270); q.bezierCurveTo(-800, -1420 + flow * 30, -980, -1250 + flow * 50, -1060, -900 + flow * 70); q.bezierCurveTo(-950, -1010 + flow * 40, -920, -900, -930, -760 + flow * 50); q.bezierCurveTo(-800, -900, -760, -1080, -610, -1120); q.closePath(); });
  shape(c, tail, MANE, { lw: 10, sh: .2, x0: -1060, x1: -600 }); for (const k of [0, 1, 2]) line(c, [[-640, -1240 + k * 40], [-860 - k * 10, -1260 + k * 110 + flow * 40], [-960 - k * 20, -970 + k * 90 + flow * 60]], '#6b3a24', 9, .7);
  // neck and head
  c.save(); c.translate(380, -1200); c.rotate(nod); c.translate(-380, 1200);
  shape(c, P2(q => { q.moveTo(120, -1300); q.bezierCurveTo(300, -1420, 440, -1700, 610, -1790); q.lineTo(720, -1700); q.bezierCurveTo(690, -1520, 660, -1300, 560, -1100); q.bezierCurveTo(420, -1000, 200, -1100, 120, -1300); }), COAT, { lw: 10, x0: 150, x1: 720, sh: .22 });
  for (let i = 0; i < 9; i++) { const u = i / 8, x = lerp(150, 640, u) - 40 * Math.sin(u * Math.PI), y = lerp(-1340, -1800, u) - 30 * Math.sin(u * Math.PI), w = Math.sin(ph * 12.6 - i) * 16; shape(c, P2(q => { q.moveTo(x + 40, y - 22); q.bezierCurveTo(x - 40, y - 45, x - 130 + w, y + 10, x - 150 + w * 1.6, y + 105); q.bezierCurveTo(x - 70, y + 50, x - 20, y + 60, x + 30, y + 40); q.closePath(); }), MANE, { lw: 8, sh: 0 }); }
  for (const [ex, col, tip] of [[590, FAR, -30], [665, COAT, 25]]) shape(c, P2(q => { q.moveTo(ex - 40, -1770); q.quadraticCurveTo(ex - 45 + tip, -1880, ex + tip, -1935); q.quadraticCurveTo(ex + 45, -1855, ex + 36, -1760); q.closePath(); }), col, { lw: 10, sh: .15, x0: ex - 40, x1: ex + 40 });
  const head = P2(q => { q.moveTo(560, -1740); q.bezierCurveTo(600, -1840, 720, -1840, 770, -1750); q.bezierCurveTo(830, -1660, 900, -1610, 975, -1540); q.bezierCurveTo(1030, -1475, 985, -1400, 915, -1405); q.bezierCurveTo(850, -1405, 830, -1450, 780, -1475); q.bezierCurveTo(690, -1500, 590, -1560, 560, -1740); });
  shape(c, head, COAT, { lw: 10, x0: 580, x1: 1000, sh: .2, inside: () => { c.fillStyle = SOCK; c.beginPath(); c.moveTo(700, -1812); c.bezierCurveTo(790, -1745, 870, -1640, 995, -1545); c.lineTo(960, -1505); c.bezierCurveTo(860, -1590, 760, -1700, 690, -1770); c.closePath(); c.fill(); c.fillStyle = '#d99a80'; c.beginPath(); c.ellipse(960, -1450, 75, 58, .6, 0, 7); c.fill(); } });
  dot(c, 690, -1680, 34, '#fffdf6', 8, 28); dot(c, 698, -1678, 21, '#1d1010'); dot(c, 691, -1688, 8, '#ffffff'); line(c, [[645, -1712], [690, -1728], [738, -1698]], INK, 11);
  dot(c, 962, -1482, 13, '#2a1210', 0, 20); line(c, [[985, -1440], [925, -1425], [885, -1440]], INK, 8);
  line(c, [[640, -1795], [745, -1540]], LEATHER, 20); line(c, [[840, -1665], [820, -1462]], LEATHER, 22); line(c, [[745, -1540], [880, -1462]], LEATHER, 18); dot(c, 872, -1462, 20, GOLD, 7);
  shape(c, P2(q => { q.moveTo(560, -1780); q.bezierCurveTo(640, -1870, 700, -1830, 720, -1760); q.bezierCurveTo(660, -1790, 640, -1740, 590, -1720); q.closePath(); }), MANE, { lw: 8, sh: 0 });
  c.restore();
  // barrel
  const body = P2(q => { q.moveTo(-600, -1290); q.bezierCurveTo(-470, -1420, -250, -1290, -60, -1285); q.bezierCurveTo(80, -1290, 160, -1400, 290, -1350); q.bezierCurveTo(480, -1280, 610, -1170, 565, -1010); q.bezierCurveTo(520, -850, 380, -820, 230, -815); q.bezierCurveTo(60, -760, -150, -770, -290, -840); q.bezierCurveTo(-420, -800, -620, -840, -670, -1000); q.bezierCurveTo(-710, -1140, -690, -1210, -600, -1290); });
  shape(c, body, COAT, { lw: 10, x0: -700, x1: 600, sh: .2, y0: -1100, y1: -760, inside: () => { c.fillStyle = 'rgba(255,235,200,.13)'; c.beginPath(); c.ellipse(-440, -1190, 150, 90, -.3, 0, 7); c.fill(); line(c, [[-330, -840], [-400, -990], [-350, -1130]], dark(COAT, .4), 12, .6); line(c, [[300, -860], [250, -1010], [300, -1150]], dark(COAT, .4), 12, .6); } });
  c.restore();
  leg(c, [360, -950 + bob], hoofAt(ph, 385, 190), 448, 442, 1, COAT);
  leg(c, [-500, -1030 + bob], hoofAt(ph + .5, -520, 165), 530, 500, -1, COAT);
  c.save(); c.translate(0, bob);
  // harness: belly strap with bells, breeching, collar
  line(c, [[-20, -1285], [20, -1050], [0, -790]], INK, 66); line(c, [[-20, -1285], [20, -1050], [0, -790]], LEATHER, 48);
  line(c, [[-600, -1110], [-240, -1010], [20, -1040], [420, -1110]], INK, 50); line(c, [[-600, -1110], [-240, -1010], [20, -1040], [420, -1110]], '#8e2430', 32);
  for (let i = 0; i < 5; i++) sleighBell(c, -500 + i * 190, [-1090, -1040, -1025, -1040, -1075][i], 38, sw * (i % 2 ? 1 : -1));
  const collar = () => { c.beginPath(); c.moveTo(285, -1375); c.bezierCurveTo(330, -1220, 420, -1050, 540, -1035); }; for (const [w, col] of [[104, INK], [84, LEATHER], [18, GOLD]]) { collar(); c.lineWidth = w; c.strokeStyle = col; c.stroke(); } dot(c, 392, -1190, 30, GOLD, 9);
  for (let i = 0; i < 3; i++) sleighBell(c, 455 + i * 42, -1080 + i * 48 - (i === 2 ? 10 : 0), 34, sw * (i % 2 ? -1 : 1));
  c.restore();
}

// ------------------------------------------------ the couple from the race, seated
const SKIN = '#f6c9a6';
const her = {
  m: 1.62, face: { skin: SKIN, iris: '#5a7fc0', brow: { col: '#5a3522', w: 7, l: 30 }, lash: 1, jaw: .9, feat: 1.1, eyeY: 6, mouthY: 76, blush: '#ee6e72' },
  body: { sh: 84, wa: 66, hi: 76, armW: 40, headS: 1.3, neck: 24 }, sleeve: { col: '#232038', w: 44, cuff: '#e9dcc4' },
  outfit(c, { B }) { shape(c, torso(B, { hem: -330, drop: 16 }), '#2b4f9a');
    shape(c, P2(q => { q.moveTo(-34, -716); q.quadraticCurveTo(-118, -700, -142, -540); q.quadraticCurveTo(0, -500, 142, -540); q.quadraticCurveTo(118, -700, 34, -716); q.closePath(); }), '#232038', { inside: () => { for (let i = -6; i <= 6; i++) line(c, [[i * 22, -545], [i * 23, -520]], '#4a4668', 6); } }); },
  hair(c, { S }) { hairCap(c, S, '#5a3522', [[76, -56], [0, -92], [-76, -56]], { side: 30 }); line(c, [[0, -138], [0, -94]], '#f0d0b8', 4); },
  hat(c) { const brim = P2(q => { q.ellipse(0, -8, 168, 176, 0, Math.PI * .82, Math.PI * 2.18); q.ellipse(0, 4, 122, 138, 0, Math.PI * .16, Math.PI * .84, true); q.closePath(); });
    shape(c, brim, '#f2e6cc', { sh: .14, x0: -170, x1: 170 }); for (const s of [-1, 1]) { for (const [a, b] of [[128, -30], [132, 6], [126, 42]]) dot(c, s * a, b, 13, '#ee9aa6', 3.5); line(c, [[s * 118, 56], [s * 70, 132], [s * 6, 158]], '#c6242f', 13); }
    for (const s of [-1, 1]) shape(c, P2(q => { q.moveTo(0, 158); q.quadraticCurveTo(s * 48, 132, s * 46, 172); q.quadraticCurveTo(s * 28, 188, 0, 164); }), '#d8303a', { lw: 4, sh: 0 }); line(c, [[0, 162], [-18, 212]], '#c6242f', 11); line(c, [[0, 162], [20, 214]], '#c6242f', 11); dot(c, 0, 161, 12, '#c6242f', 4); },
};
const him = {
  m: 1.8, face: { skin: '#f3c099', iris: '#5a3a22', brow: { col: '#6a3c1c', w: 9, l: 31 }, jaw: 1, freckles: '#c08058', feat: 1.05 },
  body: { sh: 106, wa: 84, hi: 88, armW: 46, headS: 1.22, neck: 30 }, sleeve: { col: '#8a5427', w: 48, cuff: '#5e3818', glove: '#4a2c1a' },
  outfit(c, { B }) { shape(c, torso(B, { hem: -330, drop: 18 }), '#8a5427', { inside: () => { line(c, [[0, -690], [0, -340]], '#4a2a12', 5); } });
    shape(c, P2(q => { q.moveTo(-36, -718); q.quadraticCurveTo(-130, -704, -150, -590); q.quadraticCurveTo(0, -556, 150, -590); q.quadraticCurveTo(130, -704, 36, -718); q.closePath(); }), '#754520'); for (let y = -520; y < -360; y += 56) dot(c, 14, y, 8, '#e7b93c', 3); },
  hair(c) { const L = []; for (const s of [-1, 1]) L.push([s * 112, -46], [s * 122, -10], [s * 116, 26]); curls(c, L, 25, '#a8622a'); },
  hat(c) { shape(c, P2(q => { q.moveTo(-124, -52); q.bezierCurveTo(-136, -172, -60, -190, 0, -190); q.bezierCurveTo(60, -190, 136, -172, 124, -52); q.closePath(); }), '#6b4424', { inside: () => { for (let i = -5; i <= 5; i++) line(c, [[i * 13, -190], [i * 24, -52]], '#47290f', 5, .5); } });
    shape(c, P2(q => q.roundRect(-130, -92, 260, 44, 18)), '#7d5230', { sh: .2, inside: () => { for (let i = -10; i <= 10; i++) line(c, [[i * 13, -92], [i * 13, -48]], '#47290f', 4, .55); } }); },
};
export const CAST = { her, him };

// ------------------------------------------------ set: night sky, stars, the Earth turning under them
function earthTex() {
  return canvasTex(2048, 1024, (g, w, h) => {
    g.fillStyle = '#1763c4'; g.fillRect(0, 0, w, h);
    const blob = (x, y, rx, ry, a, col) => { for (const dx of [-w, 0, w]) { g.fillStyle = col; g.beginPath(); g.ellipse(x + dx, y, rx, ry, a, 0, 7); g.fill(); } };
    for (let i = 0; i < 40; i++) blob(rnd(i) * w, rnd(i + 40) * h, 40 + rnd(i + 80) * 90, 26 + rnd(i + 90) * 50, rnd(i) * 3, i % 3 ? '#1b72d8' : '#1258ae');
    g.lineCap = 'round';
    for (let i = 0; i < 44; i++) { const x = i * w / 44 + rnd(i + 3) * 40, y0 = rnd(i + 11) * h * .8, n = 16 + (i % 9); for (let k = 0; k < n; k++) { const u = k / (n - 1), r = (3 + 10 * Math.sin(u * Math.PI)) * (.55 + rnd(i * 13 + k)); blob(x + u * 70 + Math.sin(u * 5 + i) * 18 + (rnd(i * 7 + k) - .5) * 22, y0 + u * h * .2, r * 1.3, r * .75, .5, 'rgba(240,248,255,' + (.3 + .45 * rnd(i + k)) + ')'); } }
    for (let i = 0; i < 120; i++) blob(rnd(i + 200) * w, rnd(i + 300) * h, 5 + rnd(i) * 12, 4 + rnd(i + 1) * 7, 0, 'rgba(255,255,255,.75)');
  });
}
function sleigh(scene) {
  const g = group(scene), RED = toon('#b3232b'), DARK = toon('#7c161f'), IRON = toon('#2a222e'), BRASS = toon('#eab238'), WOOD = toon('#6d4526');
  const side = new THREE.Shape(); side.moveTo(-.62, .36); side.bezierCurveTo(-.76, .6, -.8, .86, -.66, .98); side.bezierCurveTo(-.56, 1.04, -.5, .9, -.46, .74); side.lineTo(.3, .7); side.bezierCurveTo(.42, .72, .52, .86, .66, .88); side.bezierCurveTo(.66, .66, .6, .46, .46, .36); side.closePath();
  const inner = new THREE.ExtrudeGeometry(side, { depth: .44, bevelEnabled: false }); add(g, inner, DARK, 0, 0, -.3);
  const panel = new THREE.ExtrudeGeometry(side, { depth: .04, bevelEnabled: true, bevelSize: .012, bevelThickness: .012, bevelSegments: 1 }); add(g, panel, RED, 0, 0, .15);
  const tube = (pts, r, mat, z) => add(g, new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts.map(p => new THREE.Vector3(p[0], p[1], z))), 48, r, 8), mat);
  for (const z of [-.26, .24]) { tube([[-.78, .1], [-.5, .045], [0, .035], [.46, .05], [.72, .16], [.82, .34], [.74, .46], [.64, .4]], .034, IRON, z); for (const x of [-.4, .26]) tube([[x, .05], [x + .05, .22], [x + .02, .38]], .022, IRON, z); }
  tube([[-.62, .4], [-.73, .66], [-.73, .9], [-.64, .97], [-.55, .92]], .02, BRASS, .2); tube([[-.46, .735], [-.1, .715], [.3, .7], [.5, .83], [.65, .875]], .02, BRASS, .2);
  tube([[-.44, .46], [0, .44], [.36, .45], [.5, .54]], .012, BRASS, .2);
  box(g, .5, .09, .4, WOOD, -.2, .72, -.08);
  return g;
}
const sets = {
  space(scene) {
    sky(scene, '#07102a', '#1d3f74');
    const stars = group(scene, 0, 0, -16), sm = flat('#ffffff'), S = [];
    for (let i = 0; i < 110; i++) { const s = ball(stars, .012 + .03 * rnd(i + 5) ** 3, sm, (rnd(i) - .5) * 14, -1.5 + rnd(i + 70) * 12, rnd(i + 9) * 2, { n: 8, cast: false }); s.userData.x = s.position.x; s.layers.set(LAY.fx); S.push(s); }
    lights(scene, { sun: '#fff0d8', si: 2.3, az: -30, el: 42, sky: '#cfe0ff', gr: '#35507a', hi: 1.35, span: 5, at: [0, .8, 0] });
    ball(scene, .34, flat('#fdf3cf'), -1.55, 4.55, -6, { cast: false }).layers.set(LAY.fx); for (const [dx, dy, r] of [[-.1, .08, .07], [.12, -.05, .09], [-.04, -.16, .045]]) ball(scene, r, flat('#e6d6a4'), -1.55 + dx, 4.55 + dy, -5.67, { cast: false }).layers.set(LAY.fx);
    const axis = group(scene, 0, -R, 0), geo = new THREE.SphereGeometry(R, 128, 96); geo.rotateX(Math.PI / 2);
    add(axis, geo, toon(null, { map: earthTex() }), 0, 0, 0, { cast: false });
    add(scene, new THREE.SphereGeometry(R + .09, 96, 64), flat('#9fd0ff', { transparent: true, opacity: .2, side: THREE.BackSide, depthWrite: false }), 0, -R, 0, { fx: true });
    const sl = sleigh(scene); sl.position.set(SX, onEarth(SX), 0); sl.rotation.z = -Math.asin(SX / R);
    const shafts = [-.17, .2].map(z => cyl(scene, .018, .018, 1, toon('#3a2a22'), 0, 0, z, { n: 8 }));
    return { axis, stars: S, sl, shafts, grade: { bg: '#07102a', vig: .34, sat: 1.14 } };
  },
};
const SX = -.8, HX = .7;       // sleigh and horse places; size of one horse unit in metres

// ------------------------------------------------ captions, the tag, gold sparkle
const WORDS = [['FROM', 72.99], ['A', 73.27], ['SLEIGH', 73.34], ['RACE', 73.75], ['TO', 74.12], ['OUTER', 74.39], ['SPACE', 74.72], ['NOW', 75.46], ["THAT'S", 75.66], ['QUITE', 75.93], ['A', 76.2], ['RIDE!', 76.23]];
const CHUNKS = [[72.9, [[0, 1, 2]]], [73.75, [[3, 4], [5, 6]]], [75.44, [[7, 8, 9]]], [76.17, [[10, 11]]]];
export function overlay(c, f) {
  const t = T0 + f / 30;
  const tb = t - 75.45;                                            // sparkle
  if (tb > 0 && tb < .9) for (let i = 0; i < 22; i++) { const a = rnd(i) * 6.28, r = 40 + 250 * (1 - Math.exp(-tb * 5)) * (.4 + rnd(i + 3)), x = 520 + Math.cos(a) * r, y = 1010 + Math.sin(a) * r * .6 + 90 * tb * tb; c.globalAlpha = (1 - tb / .9) * .85; dot(c, x, y, 8 + 22 * rnd(i + 8), '#ffd34a'); }
  c.globalAlpha = 1;
  const k = [...CHUNKS].reverse().find(q => t >= q[0] - .001);
  if (k) { const pop = .86 + .14 * back(clamp((t - k[0]) / .13)); c.save(); c.translate(540, 1296); c.scale(pop, pop); c.font = "800 76px 'Montserrat'"; c.textBaseline = 'middle'; c.lineJoin = 'round';
    const lines = k[1], cur = WORDS.reduce((m, w, i) => t >= w[1] ? i : m, 0), sp = 20;
    lines.forEach((ln, j) => { const ws = ln.map(i => c.measureText(WORDS[i][0]).width); let x = -(ws.reduce((a, b) => a + b, 0) + sp * (ln.length - 1)) / 2; const y = (j - (lines.length - 1) / 2) * 84;
      ln.forEach((i, n) => { c.lineWidth = 17; c.strokeStyle = '#08060a'; c.strokeText(WORDS[i][0], x, y); c.fillStyle = i === cur ? '#ffd23a' : '#ffffff'; c.fillText(WORDS[i][0], x, y); x += ws[n] + sp; }); });
    c.restore(); }
  const u = t - 75.46;                                             // "QUITE A RIDE!"
  if (u > 0) { const s = back(clamp(u / .25), 2.2); c.save(); c.translate(540, 196); c.rotate(.05 * Math.sin(u * 14) * Math.exp(-u * 2.5) + .012); c.scale(s, s); c.font = "800 58px 'Montserrat'"; const w = c.measureText('QUITE A RIDE!').width + 56;
    c.fillStyle = 'rgba(0,0,0,.35)'; c.beginPath(); c.roundRect(-w / 2 + 6, -46 + 8, w, 92, 12); c.fill(); c.fillStyle = '#ffd000'; c.beginPath(); c.roundRect(-w / 2, -46, w, 92, 12); c.fill(); c.lineWidth = 7; c.strokeStyle = INK; c.stroke(); c.fillStyle = INK; c.textAlign = 'center'; c.textBaseline = 'middle'; c.fillText('QUITE A RIDE!', 0, 3); c.restore(); }
}

export function build() {
  return { sets, cast: CAST, shots: [{ name: 'ride', a: 0, b: 100000, set: 'space',
    cam: ({ f }) => { const u = ss(f / FRAMES); return { p: [lerp(.06, -.04, u), lerp(3.06, 3.18, u), lerp(9.15, 9.65, u)], l: [lerp(.02, -.02, u), lerp(1.86, 1.98, u), 0], fov: 37, blur: 0 }; },
    world: ({ f, set }) => { const t = f / 30; set.axis.rotation.z = SPEED * t / R; for (const s of set.stars) s.position.x = ((s.userData.x - t * .16 + 7) % 14 + 14) % 14 - 7; },
    actors: ({ f, set }) => { const t = f / 30, j = Math.abs(Math.sin(t * Math.PI / CYCLE * 2)) * .014, sy = onEarth(SX) + j, rz = -Math.asin(SX / R);
      set.sl.position.y = sy;
      const bob = 30 * (.5 - .5 * Math.cos(4 * Math.PI * t / CYCLE + .6)) * HS, hz = -Math.asin(HX / R);
      set.shafts.forEach((m, i) => { const a = new THREE.Vector3(SX + .5, sy + .56, m.position.z || 0), z = i ? .2 : -.17, A = new THREE.Vector3(SX + .46, sy + .55 - .46 * SX / R, z), B = new THREE.Vector3(HX + 330 * HS, onEarth(HX) + 1010 * HS + bob - .06, z); m.position.copy(A).add(B).multiplyScalar(.5); m.scale.y = A.distanceTo(B); m.quaternion.setFromUnitVectors(new THREE.Vector3(0, 1, 0), B.sub(A).normalize()); });
      const sing = .35 + .25 * Math.abs(Math.sin(t * 7)), wave = Math.sin(t * 11);
      const sit = (who, x, y, z, pose, order) => ({ who, at: [SX + x, sy + y, z], yaw: 0, rz, box: [-440, -1280, 440, -290], pose: { ...pose, lid: pose.lid * (f >= 52 && f <= 55 && pose.lid > 1 ? .08 : 1) }, noBlink: true, noBlob: true, noShadow: true, order });
      return [
        sit('him', .06, .72 - .0018 * 340, -.16, { armR: [150 + wave * 16, -150 - wave * 24], handR: 'open', rotR: -1.2 + wave * .3, overR: false, armL: [-30, 190], handL: 'relax', lid: .02, smile: .9, brow: .5, mouth: { open: .5, wide: .7, teeth: 1, round: 0, tongue: .5, press: 0 }, tilt: .05 * Math.sin(t * 6) }),
        sit('her', -.24, .72 - .00162 * 345, -.02, { armR: [-42, 190], armL: [-42, 190], handR: 'relax', handL: 'relax', lid: t < 2.4 ? 1.12 : .02, smile: .9, brow: .6, look: [.5, 0], mouth: t < 2.4 ? { open: sing * 1.3, wide: .25, round: .5, teeth: .5, tongue: .6, press: 0 } : { open: .55, wide: .8, teeth: 1, round: 0, tongue: .5, press: 0 }, tilt: -.04 * Math.sin(t * 6 + 1) }),
        { at: [HX, onEarth(HX), .04], yaw: 0, rz: hz, u: HS, box: [-1120, -1990, 1070, 70], ow: 9, draw: g => drawHorse(g, t) },
      ];
    } }] };
}
