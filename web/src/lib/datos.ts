// Las ventanas exportadas por `churnalismo exportar` (una por fichero); la web enseña la última.
export interface Cuenta { id: string; nombre: string; piezas: number }
export interface Medio {
  id: string; nombre: string; grupo: string; total: number; implicadas: number;
  nota: number; agencia: number; sin_identificar: number;
  comparte_con: Cuenta[]; emisores: Cuenta[];
}
export interface Semana {
  desde: string; hasta: string; generado: string;
  total: number; implicadas: number; porcentaje: number;
  origen: Record<Origen, number>;
  notas_recogidas: number; emisores_con_notas: number;
  medios: Medio[]; agencias: Medio[];
  ejemplos: Record<Origen, Ejemplo[]>;
  parejas: Pareja[]; comunicados: Comunicado[];
}
export interface PiezaEjemplo { medio: string; nombre: string; titulo: string; url: string; literal?: number }
/** Dos medios que publican el mismo texto, sin dirección: cuántas noticias y de qué origen. */
export interface Pareja {
  a: string; nombre_a: string; b: string; nombre_b: string; piezas: number;
  nota: number; agencia: number; sin_identificar: number;
  ejemplo: { a: PiezaEjemplo; b: PiezaEjemplo } | null;
}
export interface Comunicado { id: string; nombre: string; comunicados: number; piezas: number; medios: Cuenta[] }
export interface Ejemplo { emisor?: string; titulo?: string; url?: string; grupos: number; piezas: PiezaEjemplo[] }
export type Origen = "nota" | "agencia" | "sin_identificar";

export const ORIGENES: { clave: Origen; nombre: string; corto: string; que: string }[] = [
  { clave: "agencia", nombre: "Agencia de noticias", corto: "Agencia", que: "lo escribió EFE, Europa Press o Colpisa y lo publican muchos medios a la vez" },
  { clave: "nota", nombre: "Comunicado de prensa", corto: "Comunicado", que: "lo escribió un ministerio, un partido o una empresa y sale como noticia" },
  { clave: "sin_identificar", nombre: "Origen sin identificar", corto: "Sin identificar", que: "está en varios medios y no hemos encontrado quién lo escribió" },
];

const ficheros = import.meta.glob<Semana>("../data/semanas/*.json", { eager: true, import: "default" });
export const semanas: Semana[] = Object.keys(ficheros).sort().map((k) => ficheros[k]);
export const semana: Semana = semanas[semanas.length - 1];

// Por debajo de esto el porcentaje de un medio baila demasiado para compararlo.
export const MIN_PIEZAS = 300;

const entero = new Intl.NumberFormat("es-ES", { useGrouping: "always" } as Intl.NumberFormatOptions);
const decimal = new Intl.NumberFormat("es-ES", { minimumFractionDigits: 1, maximumFractionDigits: 1 });
export const n = (x: number) => entero.format(x);
export const pct = (parte: number, total: number) => (total ? decimal.format((100 * parte) / total) : "0,0");
export const razon = (parte: number, total: number) => (total ? (100 * parte) / total : 0);

const dia = new Intl.DateTimeFormat("es-ES", { day: "numeric", month: "long", timeZone: "UTC" });
const diaAno = new Intl.DateTimeFormat("es-ES", { day: "numeric", month: "long", year: "numeric", timeZone: "UTC" });
export const rango = (s: Semana) => `del ${dia.format(new Date(s.desde))} al ${diaAno.format(new Date(s.hasta))}`;
export const fecha = (iso: string) => diaAno.format(new Date(iso));

const NUMEROS = ["", "", "dos", "tres", "cuatro", "cinco", "seis", "siete", "ocho", "nueve", "diez"];
/** «una de cada ocho»: el porcentaje dicho como se dice en la calle. */
export const unaDeCada = (parte: number, total: number) => {
  const k = Math.round(total / Math.max(parte, 1));
  return `una de cada ${NUMEROS[k] ?? k}`;
};

/** Un campo de `celdas` puntos: cuántos tocan a cada origen (resto mayor) y en qué sitio cae
 * cada uno, barajados con una semilla fija para que la página salga igual en cada construcción. */
export function campo(origen: Record<Origen, number>, implicadas: number, total: number, celdas = 1000): (Origen | null)[] {
  if (!total) return Array(celdas).fill(null);
  const cuenta = ORIGENES.map((o) => ({ clave: o.clave, v: (celdas * origen[o.clave]) / total, n: 0 }));
  cuenta.forEach((c) => (c.n = Math.floor(c.v)));
  let faltan = Math.round((celdas * implicadas) / total) - cuenta.reduce((a, c) => a + c.n, 0);
  for (const c of [...cuenta].sort((x, y) => (y.v - y.n) - (x.v - x.n))) if (faltan-- > 0) c.n++;
  const puntos: (Origen | null)[] = cuenta.flatMap((c) => Array(c.n).fill(c.clave));
  while (puntos.length < celdas) puntos.push(null);
  let semilla = 20261030;
  const azar = () => ((semilla = (semilla * 1664525 + 1013904223) >>> 0) / 2 ** 32);
  for (let i = puntos.length - 1; i > 0; i--) {
    const j = Math.floor(azar() * (i + 1));
    [puntos[i], puntos[j]] = [puntos[j], puntos[i]];
  }
  return puntos;
}

/** El origen que más pesa en una pareja. */
export const dominante = (p: Pick<Pareja, Origen>): Origen =>
  (["agencia", "sin_identificar", "nota"] as Origen[]).reduce((a, b) => (p[b] > p[a] ? b : a));

/** Ruta dentro de la web, con la base donde se publique (`/churnalismo/` en alejandroborrego.dev). */
export const ruta = (p: string) => import.meta.env.BASE_URL.replace(/\/$/, "") + p;
