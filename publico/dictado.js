// Convierte una frase en español en los datos de un evento.
// "entrega de Salud Pública el jueves a las 6 de la tarde"
//   -> { titulo, tipo, fecha: "2027-02-11", inicio: "18:00", fin: "", origen }

const DIAS = ["domingo", "lunes", "martes", "miercoles", "jueves", "viernes", "sabado"];
const MESES = ["enero", "febrero", "marzo", "abril", "mayo", "junio", "julio", "agosto", "septiembre", "octubre", "noviembre", "diciembre"];
const NUMEROS = ["cero", "una", "dos", "tres", "cuatro", "cinco", "seis", "siete", "ocho", "nueve", "diez", "once", "doce"];
const ORIGENES = [[/\b(?:en |de |para )?(?:la )?(?:udea|u de a|universidad de antioquia)\b/, "UdeA"], [/\b(?:en |de |para )?(?:la )?incc?a\b/, "INCCA"], [/\b(?:en |de )?manila\b/, "Manila"]];

// Quita tildes sin cambiar el largo del texto (la ñ se queda)
function sinTildes(t) {
  return t.replace(/[áéíóúü]/g, c => "aeiouu"["áéíóúü".indexOf(c)]);
}
function dos(n) { return String(n).padStart(2, "0"); }
function fechaTexto(f) { return `${f.getFullYear()}-${dos(f.getMonth() + 1)}-${dos(f.getDate())}`; }

function entenderFrase(frase, hoy = new Date()) {
  let original = " " + frase.trim().replace(/[.,;!?¡¿]+(?=\s|$)/g, "").replace(/\s+/g, " ") + " ";
  let texto = sinTildes(original.toLowerCase());

  // Busca un patrón, lo saca de la frase y devuelve lo que encontró
  function sacar(patron) {
    const m = texto.match(patron);
    if (!m) return null;
    texto = texto.slice(0, m.index) + " " + texto.slice(m.index + m[0].length);
    original = original.slice(0, m.index) + " " + original.slice(m.index + m[0].length);
    return m;
  }

  // ---- Tipo ----
  let tipo = "personal";
  if (/\b(entrega|entregar|tarea|taller|ensayo|informe)\b/.test(texto)) tipo = "entrega";
  else if (/\b(turno|trabajar)\b/.test(texto)) tipo = "turno";
  else if (/\bclases?\b/.test(texto)) tipo = "clase";

  // ---- Horas ----
  const H = `(\\d{1,2}|${NUMEROS.slice(1).join("|")})(?:(?::| y )(\\d{2}|media|cuarto))?`;
  const P = "(?: ?(de la mañana|de la tarde|de la noche|del mediodia|del dia|a ?\\.? ?m\\.?|p ?\\.? ?m\\.?)(?= |$))?";
  const hora = (h, min) => ({
    h: /^\d/.test(h) ? Number(h) : NUMEROS.indexOf(h),
    m: min === "media" ? 30 : min === "cuarto" ? 15 : Number(min || 0),
  });
  function ubicar(x, periodo) {   // pasa a 24 horas cuando dicen mañana, tarde o noche
    if (!periodo || x.h > 12) return x;
    const manana = /mañana|^a/.test(periodo);
    if (manana) return { ...x, h: x.h % 12 };
    if (/noche/.test(periodo) && x.h === 12) return { ...x, h: 0 };
    return { ...x, h: (x.h % 12) + 12 };
  }
  const minutos = x => x.h * 60 + x.m;
  const mostrar = x => (x.h < 24 && x.m < 60 ? `${dos(x.h)}:${dos(x.m)}` : "");
  const adivinar = x => {         // si no lo dicen: 6 a 11 es mañana, lo demás tarde
    const limite = tipo === "entrega" ? 8 : 6;
    return x.h >= 1 && x.h < limite ? { ...x, h: x.h + 12 } : x;
  };

  // "mañana por la noche": sirve de pista si la hora no lo dice
  const momento = sacar(/ (?:por|en) la (mañana|tarde|noche)(?= )/);
  const pista = momento ? "de la " + momento[1] : "";

  let inicio = "", fin = "";
  const rango = sacar(new RegExp(` (?:de|desde) (?:las? )?${H}${P} (?:a|hasta) (?:las? )?${H}${P}(?= )`));
  if (rango) {
    let a = hora(rango[1], rango[2]), b = hora(rango[4], rango[5]);
    if (rango[6]) {
      b = ubicar(b, rango[6]);
      if (rango[3]) a = ubicar(a, rango[3]);
      else if (a.h < 12 && a.h + 12 <= 23 && minutos(a) + 720 < minutos(b)) a = { ...a, h: a.h + 12 };
    } else {
      a = rango[3] ? ubicar(a, rango[3]) : adivinar(a);
      if (minutos(b) <= minutos(a) && b.h <= 12) b = { ...b, h: b.h + 12 };
    }
    inicio = mostrar(a);
    fin = mostrar(b);
  } else {
    const una = sacar(new RegExp(` (?:a|para) las? ${H}${P}(?= )`));
    if (una) {
      const x = hora(una[1], una[2]);
      const periodo = una[3] || pista;
      inicio = mostrar(periodo ? ubicar(x, periodo) : adivinar(x));
    } else if (sacar(/ (?:al? )?medio ?dia(?= )/)) inicio = "12:00";
  }

  // ---- Fecha ----
  const base = new Date(hoy.getFullYear(), hoy.getMonth(), hoy.getDate());
  const mas = n => new Date(base.getFullYear(), base.getMonth(), base.getDate() + n);
  let fecha = null, m;
  if ((m = sacar(new RegExp(` (?:para )?(?:el )?(?:(?:${DIAS.join("|")}) )?(\\d{1,2}|primero) de (${MESES.join("|")})(?: (?:de|del) (\\d{4}))?(?= )`)))) {
    const dia = m[1] === "primero" ? 1 : Number(m[1]), mes = MESES.indexOf(m[2]);
    fecha = new Date(m[3] ? Number(m[3]) : base.getFullYear(), mes, dia);
    if (!m[3] && fecha < base) fecha = new Date(base.getFullYear() + 1, mes, dia);
    if (fecha.getDate() !== dia) fecha = null;   // por ejemplo, 31 de febrero
  } else if (sacar(/ (?:para )?pasado mañana(?= )/)) fecha = mas(2);
  else if (sacar(/ (?:para )?mañana(?= )/)) fecha = mas(1);
  else if (sacar(/ (?:para )?hoy(?= )/)) fecha = base;
  else if ((m = sacar(new RegExp(` (?:para )?(?:el |este |proximo )*(${DIAS.join("|")})(?: que viene)?(?= )`)))) {
    fecha = mas((DIAS.indexOf(m[1]) - base.getDay() + 7) % 7 || 7);
  }

  // ---- Origen y título: lo que sobra ----
  let origen = "";
  for (const [patron, nombre] of ORIGENES) if (!origen && sacar(patron)) origen = nombre;
  sacar(/^ (?:(?:por favor|anota|anotame|agrega|agregame|agenda|agendame|pon|ponme|recuerdame|tengo que|tengo|hay)(?: |$))+/);
  sacar(/^ *(?:una?|el|la)(?= )/);
  let titulo = original.replace(/\s+/g, " ").trim().replace(/(?: (?:de|en|para|el|la|a|por la))+$/i, "");
  titulo = titulo.charAt(0).toUpperCase() + titulo.slice(1);

  return { titulo, tipo, fecha: fecha ? fechaTexto(fecha) : "", inicio, fin: tipo === "entrega" ? "" : fin, origen };
}

if (typeof module !== "undefined") module.exports = { entenderFrase };
