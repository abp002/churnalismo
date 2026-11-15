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
}
export interface PiezaEjemplo { medio: string; nombre: string; titulo: string; url: string }
export interface Ejemplo { emisor?: string; titulo?: string; url?: string; grupos: number; piezas: PiezaEjemplo[] }
export type Origen = "nota" | "agencia" | "sin_identificar";

export const ORIGENES: { clave: Origen; nombre: string }[] = [
  { clave: "agencia", nombre: "Agencia de noticias" },
  { clave: "nota", nombre: "Comunicado de prensa" },
  { clave: "sin_identificar", nombre: "Origen sin identificar" },
];

export const TEMAS = [
  { id: "a", nombre: "Claro", pista: "blanco, tipografía de producto, muy limpio" },
  { id: "b", nombre: "Oscuro", pista: "fondo negro, cifras en monoespaciada" },
  { id: "c", nombre: "Reportaje", pista: "columna de lectura, titulares con serifa, texto subrayado en color" },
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

/** Reparte `celdas` casillas entre los orígenes (resto mayor); las demás quedan sin color. */
export function casillas(s: Semana, celdas = 200): (Origen | null)[] {
  const exacto = ORIGENES.map((o) => ({ clave: o.clave, v: (celdas * s.origen[o.clave]) / s.total }));
  const cuenta = exacto.map((e) => ({ ...e, n: Math.floor(e.v) }));
  let faltan = Math.round((celdas * s.implicadas) / s.total) - cuenta.reduce((a, c) => a + c.n, 0);
  for (const c of [...cuenta].sort((x, y) => (y.v - y.n) - (x.v - x.n))) if (faltan-- > 0) c.n++;
  const salida: (Origen | null)[] = cuenta.flatMap((c) => Array(c.n).fill(c.clave));
  return [...salida, ...Array(celdas - salida.length).fill(null)];
}
