import { useMemo, useState } from 'react';
import type { Catalogo } from '../types';
import { MODOS, fecha, usd, pct, esNum, filtrarIndice } from '../core/index.js';

const TONOS = [['#2f66e0', 'rgba(47,102,224,.12)'], ['#8b45e0', 'rgba(139,69,224,.12)'], ['#1f9d55', 'rgba(31,157,85,.12)'], ['#e0508f', 'rgba(224,80,143,.12)'], ['#ef8536', 'rgba(239,133,54,.14)'], ['#14917f', 'rgba(20,145,127,.12)']];
const rise = (d = 0): React.CSSProperties => ({ animation: `vb-rise .8s ${d}s cubic-bezier(.2,.7,.2,1) both` });

export function Inicio({ catalogo }: { catalogo: Catalogo }) {
  const ult = catalogo.reportes[0];
  return (
    <div style={{ flex: 1, display: 'grid', gridTemplateColumns: 'repeat(auto-fit,minmax(min(100%,340px),1fr))', alignItems: 'center', gap: 40, padding: '20px clamp(20px,6vw,90px) 60px' }}>
      <div style={{ maxWidth: 560 }}>
        <h1 style={{ margin: 0, fontSize: 'clamp(38px,5.2vw,64px)', fontWeight: 600, lineHeight: 1.14, letterSpacing: '-.035em', ...rise() }}>Análisis de acciones para decidir con criterio</h1>
        <p style={{ margin: '22px 0 34px', fontSize: 'clamp(17px,1.6vw,20px)', lineHeight: 1.5, color: 'var(--muted)', maxWidth: '30em', ...rise(0.1) }}>Reportes de nueve páginas con valuación, escenarios y un plan de acción claro, en un solo lugar.</p>
        <div style={{ display: 'flex', gap: 12, flexWrap: 'wrap', ...rise(0.2) }}>
          <a href="#/reportes" className="btn-lg btn-soft" style={{ textDecoration: 'none' }}>Ver reportes</a>
          <a href="#/metodo" className="btn-lg btn-ink" style={{ textDecoration: 'none' }}>Conoce el método</a>
        </div>
        {ult && <p className="mono" style={{ margin: '28px 0 0', fontSize: 12, color: 'var(--muted)', ...rise(0.3) }}>/ {catalogo.reportes.length} reportes · {new Set(catalogo.reportes.map((r) => r.ticker)).size} empresas · último: {ult.ticker} · {fecha(ult.fecha)}</p>}
      </div>
      <div style={{ display: 'flex', justifyContent: 'center', alignItems: 'center' }}>
        <svg viewBox="0 0 500 500" role="img" aria-label="Símbolo de Singular" style={{ width: 'min(100%,520px)', height: 'auto', display: 'block', animation: 'vb-star 1.4s cubic-bezier(.2,.7,.2,1) both' }}>
          <polygon points="250.0,45.0 285.0,189.4 427.5,147.5 320.0,250.0 427.5,352.5 285.0,310.6 250.0,455.0 215.0,310.6 72.5,352.5 180.0,250.0 72.5,147.5 215.0,189.4" fill="var(--ink)" stroke="var(--ink)" strokeWidth={22} strokeLinejoin="round" />
        </svg>
      </div>
    </div>
  );
}

export function Listado({ catalogo }: { catalogo: Catalogo }) {
  const [q, setQ] = useState(''); const [modo, setModo] = useState('todos'); const [orden, setOrden] = useState<'desc' | 'asc'>('desc');
  const filas = useMemo(() => filtrarIndice(catalogo.reportes, { q, orden }).filter((e: any) => modo === 'todos' || e.report.meta.modo === modo), [catalogo, q, orden, modo]);
  return (
    <main id="contenido" style={{ flex: 1, padding: '30px clamp(20px,6vw,90px) 80px' }}>
      <div style={{ maxWidth: 1180, margin: '0 auto' }}>
        <div style={{ display: 'flex', flexWrap: 'wrap', alignItems: 'center', justifyContent: 'space-between', gap: 14 }}>
          <h1 style={{ margin: 0, fontSize: 'clamp(30px,3.6vw,42px)', fontWeight: 600, letterSpacing: '-.035em', ...rise() }}>Reportes</h1>
          <div role="search" style={{ display: 'flex', flexWrap: 'wrap', gap: 10, alignItems: 'center' }}>
            <input type="search" className="entrada" value={q} onChange={(e) => setQ(e.target.value)} aria-label="Buscar ticker o empresa" placeholder="Buscar" style={{ minWidth: 200 }} />
            <select className="entrada" value={modo} onChange={(e) => setModo(e.target.value)} aria-label="Filtrar por modo">
              <option value="todos">Todos los modos</option>{Object.entries(MODOS).map(([k, t]) => <option key={k} value={k}>{t as string}</option>)}
            </select>
          </div>
        </div>
        <div style={{ display: 'flex', flexWrap: 'wrap', alignItems: 'center', justifyContent: 'space-between', gap: 12, margin: '22px 0 18px' }}>
          <select className="entrada" value={orden} onChange={(e) => setOrden(e.target.value as 'asc' | 'desc')} aria-label="Orden"><option value="desc">Última actualización</option><option value="asc">Más antiguos primero</option></select>
          <p aria-live="polite" style={{ margin: 0, fontSize: 13, color: 'var(--muted)' }}>{filas.length} {filas.length === 1 ? 'empresa' : 'empresas'}</p>
        </div>
        <ul style={{ listStyle: 'none', margin: 0, padding: 0, display: 'grid', gridTemplateColumns: 'repeat(auto-fill,minmax(min(100%,330px),1fr))', gap: 16 }}>
          {filas.map((e: any, k: number) => {
            const m = e.report.meta, sc = e.report.data.scenarios, px = (sc.casos || []).map((c: any) => c.precio).filter(esNum);
            const [c, bg] = TONOS[k % 6];
            return (
              <li key={e.id} style={{ animation: `vb-up .6s ${0.05 + k * 0.05}s cubic-bezier(.2,.7,.2,1) both` }}>
                <a href={`#/r/${e.id}`} className="tarjeta">
                  <span style={{ display: 'flex', gap: 12, alignItems: 'flex-start' }}>
                    <span aria-hidden="true" style={{ flex: 'none', width: 44, height: 44, borderRadius: 12, background: bg, color: c, display: 'flex', alignItems: 'center', justifyContent: 'center', fontWeight: 600, fontSize: 17 }}>{m.ticker.slice(0, 1)}</span>
                    <span style={{ display: 'flex', flexDirection: 'column', gap: 6, minWidth: 0 }}>
                      <span style={{ fontSize: 16, fontWeight: 600, letterSpacing: '-.01em', lineHeight: 1.2 }}>{m.empresa}</span>
                      <span style={{ display: 'flex', alignItems: 'center', gap: 8, flexWrap: 'wrap', fontSize: 13, color: 'var(--muted)' }}>
                        <span>{m.sector ?? m.ticker}</span>
                        <span style={{ fontSize: 11.5, fontWeight: 500, color: '#1d7a4f', background: 'rgba(31,157,85,.14)', borderRadius: 6, padding: '2px 8px' }}>● {m.ticker}</span>
                      </span>
                    </span>
                  </span>
                  <span style={{ fontSize: 22, fontWeight: 500, letterSpacing: '-.025em', margin: '4px 0 0' }}>{px.length ? `${usd(Math.min(...px), 0)} – ${usd(Math.max(...px), 0)}` : '—'}</span>
                  <span style={{ display: 'flex', flexDirection: 'column', gap: 8, fontSize: 14 }}>
                    <span style={{ display: 'flex', gap: 10 }}><span style={{ color: 'var(--muted)' }}>Potencial</span><span style={{ fontWeight: 500 }}>{pct(sc?.potencial, true)}</span></span>
                    <span style={{ display: 'flex', gap: 10 }}><span style={{ color: 'var(--muted)' }}>Veredicto</span><span style={{ fontWeight: 500 }}>{m.veredicto}</span></span>
                  </span>
                  <span style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', gap: 10, marginTop: 6 }}>
                    <span style={{ display: 'flex', gap: 6, flexWrap: 'wrap' }}>{[(MODOS as any)[m.modo] ?? m.modo, fecha(e.fecha)].map((t: string) => <span key={t} style={{ fontSize: 11, color: 'var(--muted)', background: 'var(--soft)', borderRadius: 6, padding: '3px 8px' }}>{t}</span>)}</span>
                    <span style={{ fontSize: 12.5, color: 'var(--muted)' }}>{e.versiones.length} {e.versiones.length === 1 ? 'versión' : 'versiones'}</span>
                  </span>
                </a>
              </li>
            );
          })}
        </ul>
        {filas.length === 0 && <p style={{ margin: '24px 0 0', color: 'var(--muted)' }}>Sin resultados.</p>}
        {catalogo.errores.length > 0 && <div role="alert" style={{ marginTop: 28, color: 'var(--neg)' }}>{catalogo.errores.map((x) => <p key={x.ruta}>No se pudo cargar {x.ruta}: {x.error}</p>)}</div>}
      </div>
    </main>
  );
}

const ICONOS: Record<string, string> = {
  edificio: 'M4 20V6l8-3 8 3v14M9 20v-5h6v5M9 9h.01M12 9h.01M15 9h.01M9 12h.01M12 12h.01M15 12h.01', barras: 'M4 20V10M10 20V4M16 20v-8M22 20H2',
  reloj: 'M12 3a9 9 0 100 18 9 9 0 000-18zM12 7v5l3 2', calculadora: 'M5 3h14v18H5zM8 7h8M8 12h.01M12 12h.01M16 12h.01M8 16h.01M12 16h.01M16 16h.01',
  ramas: 'M6 3v12M6 15a3 3 0 100 6 3 3 0 000-6zM18 3a3 3 0 100 6 3 3 0 000-6zM18 9c0 6-12 3-12 6', entrada: 'M4 12h12M12 6l6 6-6 6M20 4v16',
};
const METODO: [string, string, string, (string | string[])[]][] = [
  ['Fuentes', '#2f66e0', 'edificio', ['Partimos de los reportes que las empresas entregan al regulador de valores de EE. UU. (SEC). El precio, el consenso de analistas y los indicadores técnicos vienen de fuentes de mercado y siempre llevan fecha.', 'Si un dato no existe, el reporte dice «sin dato». Nunca se rellena en silencio.']],
  ['Calidad del negocio', '#8b45e0', 'barras', [['Qué vende la empresa y qué tan defendible es su posición.', 'Últimos cuatro trimestres frente a lo que prometió y lo que esperaba el mercado.', 'Salud financiera: mejorando, estable o deteriorando.', 'Filtro inicial: liderazgo, márgenes, compras de directivos y cumplimiento de su guía.']]],
  ['Conviction Score', '#1f9d55', 'reloj', ['Un puntaje de 0 a 100 que ordena la evidencia. Un dato faltante suma cero. No es una probabilidad de éxito.', ['Calidad (80): retorno sobre capital, flujo libre, deuda e ingresos, 20 puntos cada uno.', 'Descuento (20): PEG y potencial al objetivo de consenso, 10 puntos cada uno.']]],
  ['Valuación', '#e0508f', 'calculadora', ['Precio objetivo = UPA × múltiplo. Estimamos la utilidad por acción sostenible y la multiplicamos por un múltiplo razonable, contrastado con la historia de la empresa y la de sus pares.', 'Una matriz de sensibilidad muestra cómo cambia el precio; un segundo método usa el flujo libre de efectivo.']],
  ['Escenarios', '#ef8536', 'ramas', ['Tres escenarios a 12 meses: bajista, base y alcista, cada uno con sus supuestos de ventas, márgenes y múltiplo.', 'Las probabilidades son juicio del analista, no un modelo estadístico, y el reporte lo dice así.']],
  ['Entrada y salida', '#14917f', 'entrada', [['Tres tramos de compra a precios decrecientes, cada uno con su condición.', 'El análisis técnico indica cuándo, no si conviene comprar.', 'Antes de comprar se define qué rompería la tesis.', 'Cada reporte nombra sesgos posibles e incluye un pre-mortem.']]],
];

export function Metodo() {
  return (
    <main id="contenido" style={{ flex: 1, padding: '30px clamp(20px,6vw,90px) 80px' }}>
      <div style={{ maxWidth: 1000, margin: '0 auto' }}>
        <h1 style={{ margin: 0, textAlign: 'center', fontSize: 'clamp(34px,4.4vw,52px)', fontWeight: 600, lineHeight: 1.14, letterSpacing: '-.035em', ...rise() }}>Cómo analizamos cada acción</h1>
        <p style={{ margin: '16px auto 0', maxWidth: '36em', textAlign: 'center', fontSize: 'clamp(16px,1.5vw,19px)', lineHeight: 1.5, color: 'var(--muted)', ...rise(0.1) }}>Todos los reportes siguen el mismo proceso, de las fuentes oficiales a una decisión con precio, tamaño y condiciones de salida.</p>
        <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit,minmax(min(100%,340px),1fr))', gap: '56px clamp(32px,8vw,110px)', marginTop: 64 }}>
          {METODO.map(([t, c, ic, partes], i) => (
            <section key={t} style={{ display: 'flex', gap: 18, alignItems: 'flex-start', animation: `vb-up .6s ${0.05 + i * 0.07}s cubic-bezier(.2,.7,.2,1) both` }}>
              <span aria-hidden="true" style={{ flex: 'none', width: 44, height: 44, borderRadius: 10, border: `2.5px solid ${c}`, display: 'flex', alignItems: 'center', justifyContent: 'center', color: c }}>
                <svg width={22} height={22} viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth={2.2} strokeLinecap="round" strokeLinejoin="round"><path d={ICONOS[ic]} /></svg>
              </span>
              <div style={{ minWidth: 0 }}>
                <h2 style={{ margin: '0 0 10px', fontSize: 18, fontWeight: 600, letterSpacing: '-.015em' }}>{t}</h2>
                {partes.map((p, k) => Array.isArray(p)
                  ? <ul key={k} style={{ margin: 0, paddingLeft: 20, fontSize: 15, lineHeight: 1.65 }}>{p.map((li) => <li key={li} style={{ marginBottom: 6 }}>{li}</li>)}</ul>
                  : <p key={k} style={{ margin: '0 0 10px', fontSize: 15, lineHeight: 1.65 }}>{p}</p>)}
              </div>
            </section>
          ))}
        </div>
      </div>
    </main>
  );
}
