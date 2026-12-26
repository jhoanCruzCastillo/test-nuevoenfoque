// Un formato con dos registros según el monto de cada activo (Formato N° 07-C: el completo para los que pasan de 75 UIT y
// el simplificado para los demás). Los documentos traen todos los activos en un mismo cuadro y sus cronogramas, en otros
// archivos que no dan el costo: la IA no puede saber en qué registro va cada uno. Aquí se juntan todos en el registro mayor
// antes de ordenar las filas por su nombre (juntarRegistros) y, al final, cada uno pasa al suyo (repartirPorMonto).
//
// Configuración en la plantilla, `llenado.porMonto`:
//   { "tope": 412500, "monto": "I", "nombres": "E", "o": "D",   columnas del monto y del nombre (y su reemplazo)
//     "mayor": "C500:K511", "menor": "C621:I628",               los cuadros de activos
//     "pares": [["E532:P543", "J621:U628"], …],                 otros cuadros de una fila por activo, en los dos registros
//     "soloMayor": ["F554:W565"],                               los que el registro menor no tiene
//     "todos": { "celdas": "D471:D500", "min": 2 },             con estos datos, todos van en el registro mayor
//     "sueltos": [["I545", "I629"], …],                         celdas únicas: pasan al registro que sí tiene activos
//     "comunes": [["G585"], ["G641"]],                          lo que vale para los dos si el documento no los distingue
//     "nombran": [[["C336", "C336:E336"], ["C337", "C337:E337"]]],  listas del registro mayor donde sobra un activo del menor: la
//                                                               celda del nombre y las de cada elemento; los demás suben un lugar
//     "porTipo": [{ "campos": ["C326:L326"], "tipos": ["Reposición"], "columna": "C", "si": { "F": ["Equipo"] } }] }
//                                                               partes que solo valen si hay un activo mayor de ese tipo
//     "controles": ["costo-total", "costo-simplificado"],       el total de cada registro (llenado.controles)
//     "gemelos": [["H207", "H241"]] }                           la misma pregunta en las partes de dos tipos («capacidad actual»):
//                                                               el dato pasa a la del tipo que sí tiene la inversión
import { filasNombradas } from './porNombre.mjs';
import { aNumero, clave } from './valores.mjs';

const columna = (l) => [...l].reduce((n, ch) => n * 26 + ch.charCodeAt(0) - 64, 0);
const letras = (n) => (n > 0 ? letras(Math.floor((n - 1) / 26)) + String.fromCharCode(65 + ((n - 1) % 26)) : '');
const vacio = (v) => v === undefined || v === null || String(v).trim() === '';
function rango(t) {
  const m = /^([A-Z]+)(\d+)(?::([A-Z]+)(\d+))?$/.exec(t);
  return { c1: columna(m[1]), f1: +m[2], c2: columna(m[3] ?? m[1]), f2: +(m[4] ?? m[2]) };
}
const dentro = (c, r) => c.col >= r.c1 && c.col <= r.c2 && c.fila >= r.f1 && c.fila <= r.f2;
const palabras = (t) => clave(String(t)).split(/[^a-z0-9ñ]+/).filter((w) => w.length >= 4);
const largo = (r) => r.f2 - r.f1 + 1;

/** Los rangos de la configuración: [cuadro del registro mayor, su par del menor], el de activos primero. */
const paresDe = (cfg) => [[cfg.mayor, cfg.menor], ...(cfg.pares ?? [])].map((p) => p.map(rango));

/** Posición de un dato en los cuadros de un registro (0: mayor, 1: menor): { q: cuadro, k: fila del activo, j: columna }. */
function lugar(c, pares, lado) {
  const q = pares.findIndex((p) => dentro(c, p[lado]));
  return q < 0 ? null : { q, k: c.fila - pares[q][lado].f1, j: c.col - pares[q][lado].c1 };
}
const celda = (r, k, j) => (k < largo(r) && r.c1 + j <= r.c2 ? `${letras(r.c1 + j)}${r.f1 + k}` : null);

/**
 * Lo escrito en la ficha con los activos de los dos registros juntos en el mayor, como los datos de los archivos: los pasos
 * que ordenan las filas comparan con lo ya escrito. Sin la opción, o con el registro menor vacío, devuelve lo mismo.
 */
export function fichaJunta(esquema, actuales) {
  const cfg = esquema.porMonto;
  const hoja = actuales.get(esquema.hoja);
  if (!cfg || !hoja) return actuales;
  const pares = paresDe(cfg);
  const conDato = (r, k) => Array.from({ length: r.c2 - r.c1 + 1 }, (_, j) => hoja.get(celda(r, k, j))).some((v) => !vacio(v));
  const filasCon = (r) => Array.from({ length: largo(r) }, (_, k) => k).filter((k) => conDato(r, k));
  const menores = filasCon(pares[0][1]);
  if (!menores.length) return actuales;
  const nueva = new Map(hoja);
  let libre = Math.max(-1, ...filasCon(pares[0][0])) + 1;
  for (const k of menores) {
    if (libre >= largo(pares[0][0])) break;
    for (const [mayor, menor] of pares)
      for (let j = 0; j <= mayor.c2 - mayor.c1; j++) {
        const [de, a] = [celda(menor, k, j), celda(mayor, libre, j)];
        if (!de || !a) continue;
        nueva.delete(de);
        if (vacio(hoja.get(de))) nueva.delete(a);
        else nueva.set(a, hoja.get(de));
      }
    libre++;
  }
  return new Map(actuales).set(esquema.hoja, nueva);
}

/** Todos los activos de cada archivo en el registro mayor, los del menor a continuación. */
export function juntarRegistros(esquema, porArchivo) {
  const cambian = new Map();
  const cfg = esquema.porMonto;
  if (!cfg) return cambian;
  const pares = paresDe(cfg);
  const nombre = columna(cfg.nombres) - pares[0][0].c1;
  for (const [id, datos] of porArchivo) {
    const en = (d, lado) => { const c = esquema.porId.get(d.campo); return c ? lugar(c, pares, lado) : null; };
    const menores = datos.flatMap((d) => { const p = en(d, 1); return p ? [{ d, p }] : []; });
    if (!menores.length) continue;
    const mayores = datos.flatMap((d) => { const p = en(d, 0); return p ? [{ d, p }] : []; });
    const nombres = new Map(mayores.filter((x) => x.p.q === 0 && x.p.j === nombre).map((x) => [clave(String(x.d.valor ?? '')), x.p.k]));
    const usadas = new Set(mayores.map((x) => x.p.k));
    const va = new Map(); // fila del menor → la del mayor
    for (const k of [...new Set(menores.map((x) => x.p.k))].sort((a, b) => a - b)) {
      const suyo = menores.find((x) => x.p.q === 0 && x.p.k === k && x.p.j === nombre)?.d.valor;
      let libre = vacio(suyo) ? undefined : nombres.get(clave(String(suyo))); // el mismo activo en los dos cuadros
      if (libre === undefined) {
        libre = usadas.size ? Math.max(...usadas) + 1 : 0;
        if (libre >= largo(pares[0][0])) continue; // no cabe: se queda en el menor
        usadas.add(libre);
      }
      va.set(k, libre);
    }
    const dichos = new Set(mayores.map((x) => x.d.campo));
    const nuevos = datos.flatMap((d) => {
      const p = en(d, 1);
      if (!p || !va.has(p.k)) return [d];
      const campo = celda(pares[p.q][0], va.get(p.k), p.j);
      return !campo || dichos.has(campo) ? [] : [{ ...d, campo, deMenor: true }];
    });
    cambian.set(id, nuevos);
  }
  return cambian;
}

/** Cada activo en su registro según su monto, con sus cronogramas; y fuera lo que ese registro no pide. */
export function repartirPorMonto(esquema, porArchivo, actuales = new Map()) {
  const cambian = new Map();
  const cfg = esquema.porMonto;
  if (!cfg) return cambian;
  const pares = paresDe(cfg);
  const solo = (cfg.soloMayor ?? []).map(rango);
  const [mayor, menor] = pares[0];
  const escrito = (ref) => actuales.get(esquema.hoja)?.get(ref);
  const junta = fichaJunta(esquema, actuales).get(esquema.hoja);
  const votos = new Map();
  for (const datos of porArchivo.values())
    for (const d of datos)
      if (!vacio(d.valor)) {
        if (!votos.has(d.campo)) votos.set(d.campo, new Map());
        votos.get(d.campo).set(d.valor, (votos.get(d.campo).get(d.valor) ?? 0) + 1);
      }
  // Lo que dicen los archivos y, si no dicen nada, lo escrito: con la ficha ya llena, la fila 2 del registro mayor es otro
  // activo que la fila 2 de los activos juntos.
  const valor = (ref) => [...(votos.get(ref) ?? [])].sort((a, b) => b[1] - a[1])[0]?.[0] ?? (vacio(junta?.get(ref)) ? null : junta.get(ref));
  const datosDe = [...porArchivo.values()].flat();
  const campoDe = (d) => esquema.porId.get(d.campo);

  // Con una inversión masiva todos van en el registro mayor.
  const t = cfg.todos && rango(cfg.todos.celdas);
  const masiva = !!t && Array.from({ length: largo(t) }, (_, k) => valor(`${letras(t.c1)}${t.f1 + k}`)).filter((v) => !vacio(v)).length >= (cfg.todos.min ?? 1);

  const filaDe = (d) => {
    const c = campoDe(d);
    if (!c) return null;
    const s = solo.find((r) => dentro(c, r));
    return s ? c.fila - s.f1 : (lugar(c, pares, 0)?.k ?? null);
  };
  const filas = new Map(); // fila del registro mayor → sus datos
  for (const d of datosDe) {
    const k = filaDe(d);
    if (k !== null) filas.set(k, [...(filas.get(k) ?? []), d]);
  }
  const nombreEn = (f) => valor(`${cfg.nombres}${f}`) ?? (cfg.o ? valor(`${cfg.o}${f}`) : null);
  const yaEn = (r) => Array.from({ length: largo(r) }, (_, k) => (vacio(escrito(`${cfg.nombres}${r.f1 + k}`)) ? (cfg.o ? (escrito(`${cfg.o}${r.f1 + k}`) ?? null) : null) : escrito(`${cfg.nombres}${r.f1 + k}`)));
  const escritos = [yaEn(mayor), yaEn(menor)];
  const activos = [...filas].sort((a, b) => a[0] - b[0]).map(([k, ds]) => {
    const nombre = nombreEn(mayor.f1 + k);
    // El monto que la persona ya dejó en la ficha para ese activo, en cualquiera de los dos registros, manda.
    const enFicha = nombre === null ? null : [0, 1].flatMap((lado) => {
      const i = escritos[lado].findIndex((n) => !vacio(n) && clave(String(n)) === clave(String(nombre)));
      const v = i < 0 ? null : aNumero(escrito(`${letras(pares[0][lado].c1 + columna(cfg.monto) - mayor.c1)}${pares[0][lado].f1 + i}`));
      return typeof v === 'number' ? [v] : [];
    })[0];
    const monto = enFicha ?? aNumero(valor(`${cfg.monto}${mayor.f1 + k}`));
    const pocos = ds.filter((d) => d.deMenor).length * 2 > ds.length; // sin su monto: donde lo puso la IA
    return { k, nombre, chico: !masiva && (monto === null ? pocos : monto <= cfg.tope) };
  });
  // Los que ya están en el registro mayor de la ficha y ningún archivo nombra.
  const soloEscritos = escritos[0].flatMap((n, k) => (vacio(n) || activos.some((a) => a.nombre !== null && clave(String(a.nombre)) === clave(String(n))) ? [] : [mayor.f1 + k]));
  const destino = new Map(); // fila junta → { lado, k }
  for (const lado of [0, 1]) {
    const ocupadas = new Set(escritos[lado].flatMap((n, k) => (vacio(n) ? [] : [k])));
    for (const a of activos.filter((x) => +x.chico === lado)) {
      const igual = a.nombre === null ? null : escritos[lado].findIndex((n) => !vacio(n) && clave(String(n)) === clave(String(a.nombre)));
      let k = igual !== null && igual >= 0 ? igual : null;
      for (let i = 0; k === null && i < largo(pares[0][lado]); i++) if (!ocupadas.has(i)) k = i;
      if (k === null) continue; // no cabe
      ocupadas.add(k);
      destino.set(a.k, { lado, k });
    }
  }
  // Los activos menores que ya estaban en su cuadro (escritos en la ficha) también cuentan.
  const hay = [
    [...destino.values()].some((x) => x.lado === 0) || escritos[0].some((n) => !vacio(n)),
    [...destino.values()].some((x) => x.lado === 1) || escritos[1].some((n) => !vacio(n)) || datosDe.some((d) => { const c = campoDe(d); return c && dentro(c, menor); }),
  ];
  const sueltos = hay[0] === hay[1] ? new Map() : new Map((cfg.sueltos ?? []).map(([a, b]) => (hay[0] ? [b, a] : [a, b])));
  const nombresChicos = activos.filter((a) => a.nombre !== null);
  const listas = (cfg.nombran ?? []).map((lista) => {
    const lugares = lista.map(([nombre, celdas]) => ({ nombre, r: rango(celdas) }));
    const fuera = lugares.map(({ nombre }) => {
      const x = valor(nombre);
      if (vacio(x)) return false;
      let ks = filasNombradas(x, nombresChicos.map((a) => String(a.nombre)));
      // Nombrado a medias: «Balanzas» por «Balanzas electrónicas».
      if (!ks?.length) ks = nombresChicos.flatMap((a, k) => (palabras(x).length && palabras(x).every((w) => palabras(a.nombre).includes(w)) ? [k] : []));
      return !!ks?.length && ks.every((k) => nombresChicos[k].chico);
    });
    const escrita = lugares.some(({ nombre }) => !vacio(escrito(nombre))); // con la lista ya en la ficha, nada se corre
    return { lugares, fuera, sube: lugares.map((_, k) => (escrita ? 0 : fuera.slice(0, k).filter(Boolean).length)) };
  });
  const enLista = (c) => {
    for (const l of listas) {
      const k = l.lugares.findIndex((x) => dentro(c, x.r));
      if (k >= 0) return { l, k };
    }
    return null;
  };
  const sobra = (d, c) => {
    const e = enLista(c);
    if (e?.l.fuera[e.k]) return true;
    if (!hay[0] && !hay[1]) return false;
    for (const { campos, tipos, columna: col, si, noMasiva } of cfg.porTipo ?? []) {
      if (!campos.some((x) => dentro(c, rango(x)))) continue;
      if (noMasiva && masiva) return true;
      const dato = (f, propio) => (q) => (propio ? escrito(`${q}${f}`) : valor(`${q}${f}`));
      const mayores = [...activos.filter((a) => !a.chico).map((a) => dato(mayor.f1 + a.k)), ...soloEscritos.map((f) => dato(f, true))];
      const cumple = mayores.some((leer) => {
        if (!tipos) return true;
        const tipo = leer(col);
        if (vacio(tipo)) return true; // no se sabe su tipo
        return tipos.some((y) => clave(y) === clave(String(tipo))) && Object.entries(si ?? {}).every(([q, xs]) => { const v = leer(q); return vacio(v) || (xs.no ? !xs.no.includes(v) : xs.includes(v)); });
      });
      if (!cumple) return true;
    }
    return false;
  };
  const gemelo = new Map((cfg.gemelos ?? []).flatMap(([a, b]) => [[a, b], [b, a]]));
  for (const [id, datos] of porArchivo) {
    let cambio = false;
    const dichos = new Set(datos.map((d) => d.campo));
    let nuevos = datos.flatMap((d) => {
      const c = campoDe(d);
      if (!c || c.virtual) return [d];
      const k = filaDe(d);
      if (k !== null) {
        const va = destino.get(k);
        if (!va) return [d];
        const s = solo.find((r) => dentro(c, r));
        const p = s ? null : lugar(c, pares, 0);
        const campo = s ? (va.lado ? null : celda(s, va.k, c.col - s.c1)) : celda(pares[p.q][va.lado], va.k, p.j);
        if (campo !== d.campo || d.deMenor) cambio = true;
        const { deMenor, ...resto } = d;
        return campo ? [{ ...resto, campo }] : [];
      }
      if (sueltos.has(d.campo)) {
        cambio = true;
        const campo = sueltos.get(d.campo);
        return campo && !dichos.has(campo) ? [{ ...d, campo }] : [];
      }
      if (sobra(d, c)) {
        cambio = true;
        const otro = gemelo.get(d.campo);
        return otro && !dichos.has(otro) && !sobra({ ...d, campo: otro }, esquema.porId.get(otro)) ? [{ ...d, campo: otro }] : [];
      }
      const e = enLista(c);
      if (e?.l.sube[e.k]) {
        cambio = true;
        const [de, a] = [e.l.lugares[e.k].r, e.l.lugares[e.k - e.l.sube[e.k]].r];
        return [{ ...d, campo: `${letras(c.col)}${a.f1 + c.fila - de.f1}` }];
      }
      return [d];
    });
    // Un dato que el documento da una sola vez («cinco años», «por contrata») vale para los dos registros.
    if (hay[0] && hay[1])
      for (const [a, b] of cfg.comunes ?? [])
        for (const [de, hacia] of [[a, b], [b, a]]) {
          if (datosDe.some((d) => hacia.includes(d.campo) && !vacio(d.valor)) || hacia.some((x) => !vacio(escrito(x)))) continue;
          const mas = nuevos.filter((d) => de.includes(d.campo) && !vacio(d.valor)).map((d) => ({ ...d, campo: hacia[de.indexOf(d.campo)] }));
          if (mas.length) [nuevos, cambio] = [[...nuevos, ...mas], true];
        }
    if (cambio) cambian.set(id, nuevos);
  }
  return cambian;
}

/**
 * El «costo total de la inversión» de un documento es el del único registro que tiene activos: la IA lo da como el total de
 * cualquiera de los dos. Con activos en los dos registros no se toca. Cambia `porControl` (control → opciones).
 */
export function totalDeSuRegistro(esquema, porControl, campos, actuales = new Map()) {
  const cfg = esquema.porMonto;
  if (!cfg?.controles) return;
  const [mayor, menor] = [cfg.mayor, cfg.menor].map(rango);
  const enFicha = [...(actuales.get(esquema.hoja) ?? [])].filter(([, v]) => !vacio(v)).flatMap(([celda]) => esquema.porId.get(celda) ?? []);
  const con = (r) => [...campos, ...enFicha].some((x) => { const c = esquema.porId.get(x.id); return c && dentro(c, r); });
  const hay = [con(mayor), con(menor)];
  if (hay[0] === hay[1]) return;
  const [suyo, otro] = hay[0] ? cfg.controles : [...cfg.controles].reverse();
  const xs = porControl.get(otro);
  if (xs?.length && !porControl.get(suyo)?.length) porControl.set(suyo, xs);
  porControl.delete(otro);
}
