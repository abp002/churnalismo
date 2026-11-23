// La red de portada: medios unidos por el texto que publican igual. Se coloca al construir la
// página (fuerzas sencillas, sin azar) para que salga siempre igual y sin JavaScript de más.
import { dominante, type Medio, type Origen, type Pareja } from "./datos";

export interface Nodo { id: string; nombre: string; total: number; x: number; y: number; r: number; lado: "izq" | "der" }
export interface Arista { a: string; b: string; piezas: number; origen: Origen; x1: number; y1: number; x2: number; y2: number; ancho: number }

export function red(medios: Medio[], parejas: Pareja[], umbral = 30, ancho = 1000, alto = 720) {
  const aristas = parejas.filter((p) => p.piezas >= umbral);
  const ids = [...new Set(aristas.flatMap((p) => [p.a, p.b]))].sort();
  const de = new Map(medios.map((m) => [m.id, m]));
  const maxTotal = Math.max(...ids.map((id) => de.get(id)?.total ?? 1));
  const maxPiezas = Math.max(...aristas.map((p) => p.piezas));
  const cx = ancho / 2, cy = alto / 2;
  // Empieza en un círculo, por orden alfabético: sin azar, la misma red en cada construcción.
  const pos = new Map(ids.map((id, i) => {
    const t = (2 * Math.PI * i) / ids.length;
    return [id, { x: cx + 260 * Math.cos(t), y: cy + 220 * Math.sin(t), vx: 0, vy: 0 }];
  }));
  for (let paso = 0; paso < 900; paso++) {
    const calor = 1 - paso / 900;
    for (let i = 0; i < ids.length; i++) for (let j = i + 1; j < ids.length; j++) {
      const p = pos.get(ids[i])!, q = pos.get(ids[j])!;
      const dx = p.x - q.x, dy = p.y - q.y, d2 = Math.max(dx * dx + dy * dy, 25);
      const f = 9000 / d2, d = Math.sqrt(d2);
      p.vx += (f * dx) / d; p.vy += (f * dy) / d; q.vx -= (f * dx) / d; q.vy -= (f * dy) / d;
    }
    for (const e of aristas) {
      const p = pos.get(e.a)!, q = pos.get(e.b)!;
      const dx = q.x - p.x, dy = q.y - p.y, d = Math.max(Math.hypot(dx, dy), 1);
      const largo = 260 - 140 * (e.piezas / maxPiezas), f = 0.012 * (d - largo);
      p.vx += (f * dx) / d; p.vy += (f * dy) / d; q.vx -= (f * dx) / d; q.vy -= (f * dy) / d;
    }
    for (const p of pos.values()) {
      p.vx += (cx - p.x) * 0.004; p.vy += (cy - p.y) * 0.006;
      p.x += Math.max(-12, Math.min(12, p.vx * calor)); p.y += Math.max(-12, Math.min(12, p.vy * calor));
      p.vx *= 0.6; p.vy *= 0.6;
    }
  }
  // Encaja la red en el lienzo dejando sitio a los nombres.
  const xs = [...pos.values()].map((p) => p.x), ys = [...pos.values()].map((p) => p.y);
  const [x0, x1, y0, y1] = [Math.min(...xs), Math.max(...xs), Math.min(...ys), Math.max(...ys)];
  const mx = 150, my = 40;
  const k = Math.min((ancho - 2 * mx) / (x1 - x0 || 1), (alto - 2 * my) / (y1 - y0 || 1));
  const ox = (ancho - k * (x1 - x0)) / 2, oy = (alto - k * (y1 - y0)) / 2;
  const nodos: Nodo[] = ids.map((id) => {
    const p = pos.get(id)!, m = de.get(id);
    const x = ox + k * (p.x - x0), y = oy + k * (p.y - y0);
    return { id, nombre: m?.nombre ?? id, total: m?.total ?? 0, x, y, r: 5 + 13 * Math.sqrt((m?.total ?? 0) / maxTotal), lado: x < ancho / 2 ? "izq" : "der" };
  });
  separarNombres(nodos, ancho, alto);
  const en = new Map(nodos.map((n) => [n.id, n]));
  const lineas: Arista[] = aristas
    .map((p) => ({ a: p.a, b: p.b, piezas: p.piezas, origen: dominante(p),
      x1: en.get(p.a)!.x, y1: en.get(p.a)!.y, x2: en.get(p.b)!.x, y2: en.get(p.b)!.y,
      ancho: 0.8 + 5 * (p.piezas / maxPiezas) ** 1.3 }))
    .sort((a, b) => a.piezas - b.piezas);
  return { nodos, aristas: lineas, ancho, alto, umbral };
}

/** Aparta los medios cuyo círculo o nombre pisa el de otro (el nombre, ~8 px por letra a 15 px). */
function separarNombres(nodos: Nodo[], ancho: number, alto: number) {
  const caja = (n: Nodo) => {
    const w = n.nombre.length * 8 + 10;
    const x0 = n.lado === "izq" ? n.x - n.r - w : n.x - n.r, x1 = n.lado === "izq" ? n.x + n.r : n.x + n.r + w;
    return { x0, x1, y0: n.y - Math.max(n.r, 11), y1: n.y + Math.max(n.r, 11) };
  };
  for (let vuelta = 0; vuelta < 400; vuelta++) {
    let movido = false;
    for (let i = 0; i < nodos.length; i++) for (let j = i + 1; j < nodos.length; j++) {
      const a = caja(nodos[i]), b = caja(nodos[j]);
      const sx = Math.min(a.x1, b.x1) - Math.max(a.x0, b.x0), sy = Math.min(a.y1, b.y1) - Math.max(a.y0, b.y0);
      if (sx <= 0 || sy <= 0) continue;
      movido = true;
      const arriba = nodos[i].y <= nodos[j].y ? nodos[i] : nodos[j], abajo = arriba === nodos[i] ? nodos[j] : nodos[i];
      const d = Math.min(sy / 2 + 1, 6);
      arriba.y -= d; abajo.y += d;
    }
    for (const n of nodos) n.y = Math.max(20, Math.min(alto - 20, n.y));
    if (!movido) break;
  }
}
