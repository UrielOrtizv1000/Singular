import { useEffect, useMemo, useState } from 'react';
import type { EntradaReporte } from '../types';
import { construirPaginas, charts, origen as infoOrigen, fecha, usd, usdMM, pct, formatear, esNum, MODOS } from '../core/index.js';
import { Svg } from './Svg';
import { Header } from './Shell';

const EASE = 'cubic-bezier(.2,.7,.2,1)';
const NAV_TIT = ['', 'Portada y tesis', 'Ventajas y FCF', 'Valuación', 'Financiera', 'Consenso', 'Negocio', 'Riesgos', 'Decisión', 'Metodología'];
const TC = ['#2f66e0', '#8b45e0', '#1f9d55', '#e0508f', '#ef8536', '#14917f'];

const Og = ({ o }: { o?: string }) => { const i = infoOrigen(o); return <span>{i.glifo} {i.etiqueta}</span>; };
const Segs = ({ segs }: { segs: { t: string; b?: boolean; i?: boolean }[] }) => (
  <>{segs.map((s, k) => (s.b ? <strong key={k} style={{ fontWeight: 600 }}>{s.t}</strong> : s.i ? <em key={k}>{s.t}</em> : <span key={k}>{s.t}</span>))}</>
);

function Markdown({ nodos }: { nodos: any[] }) {
  return (
    <>
      {nodos.map((n, k) => n.tipo === 'p'
        ? <p key={k} style={{ margin: '0 0 10px' }}><Segs segs={n.items[0]} /></p>
        : n.tipo === 'ul'
          ? <ul key={k} style={{ margin: '0 0 10px', paddingLeft: 18 }}>{n.items.map((it: any, j: number) => <li key={j} style={{ marginBottom: 6 }}><Segs segs={it} /></li>)}</ul>
          : <ol key={k} style={{ margin: '0 0 10px', paddingLeft: 20 }}>{n.items.map((it: any, j: number) => <li key={j} style={{ marginBottom: 6 }}><Segs segs={it} /></li>)}</ol>)}
    </>
  );
}

const Proc = ({ p, centro }: { p: any; centro?: boolean }) => (
  <span style={{ display: 'flex', flexWrap: 'wrap', gap: '4px 14px', fontSize: 11.5, color: 'var(--muted)', marginTop: 8, justifyContent: centro ? 'center' : undefined }}>
    <Og o={p.origen} />
    <span>Fuente: {typeof p.fuente === 'string' ? p.fuente.replace(/\s*\(EJEMPLO\)/g, '') : p.fuente}</span>
    {p.fecha ? <span>{fecha(p.fecha)}</span> : null}
    {p.nota ? <span style={{ flexBasis: '100%' }}>{p.nota}</span> : null}
  </span>
);

function Celda({ c, j }: { c: any; j: number }) {
  const st: React.CSSProperties = { padding: '9px 10px 9px 0', borderBottom: '1px solid var(--line)', verticalAlign: 'top', textAlign: c.num ? 'right' : 'left', whiteSpace: c.num ? 'nowrap' : 'normal' };
  if (j === 0 || c.cab) st.fontWeight = 500;
  if (c.tono === 'pos') st.color = 'var(--pos)';
  if (c.tono === 'neg') st.color = 'var(--neg)';
  if (c.sinDato) { st.color = 'var(--muted)'; st.fontStyle = 'italic'; }
  return <td style={st}><span style={c.hl ? { background: 'var(--c-lavanda)', color: 'var(--ink)', fontWeight: 600, padding: '3px 8px' } : undefined}>{(c.hl ? '◆ ' : '') + c.t}</span></td>;
}

function Pieza({ p, b }: { p: any; b: any }) {
  switch (p.tipo) {
    case 'kpis':
      return (
        <dl style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit,minmax(min(100%,150px),1fr))', gap: 18, margin: '0 0 14px' }}>
          {p.items.map((k: any) => (
            <div key={k.etiqueta} style={{ display: 'flex', flexDirection: 'column', gap: 4 }}>
              <dt style={{ fontSize: 10.5, color: 'var(--muted)' }}>{k.etiqueta}</dt>
              <dd style={{ margin: 0, fontSize: 'clamp(22px,2.2vw,30px)', fontWeight: 500, letterSpacing: '-.03em', lineHeight: 1.1, color: k.disc ? 'var(--neg)' : k.sinDato ? 'var(--muted)' : 'var(--ink)', fontStyle: k.sinDato ? 'italic' : 'normal' }}>{k.valor}{k.disc ? ' ≠' : ''}</dd>
              <dd style={{ margin: 0, fontSize: 11, color: 'var(--muted)' }}><Og o={k.origen} /></dd>
            </div>
          ))}
        </dl>
      );
    case 'formula': {
      const disc = p.estado === 'discrepancia';
      return (
        <div style={{ margin: '0 0 14px' }}>
          <p style={{ fontSize: 11, color: 'var(--muted)', margin: '0 0 6px' }}>PO = UPA × múltiplo</p>
          <p style={{ fontSize: 'clamp(28px,3.6vw,46px)', fontWeight: 500, letterSpacing: '-.035em', lineHeight: 1.05, margin: 0 }}>
            {p.partes[0].valor} × {p.partes[1].valor} = <span style={{ background: 'linear-gradient(95deg,var(--g1) 10%,var(--g2) 95%)', WebkitBackgroundClip: 'text', backgroundClip: 'text', color: 'transparent' }}>{p.resultado}</span>
          </p>
          <p style={{ fontSize: 14, color: 'var(--muted)', margin: '8px 0 0' }}>Potencial {p.potencial} desde {p.precio}</p>
          <p style={{ fontSize: 13, margin: '10px 0 0', color: disc ? 'var(--neg)' : p.estado === 'ok' ? 'var(--pos)' : 'var(--muted)', fontWeight: disc ? 600 : 400 }}>
            {p.estado === 'ok' ? `✓ Coincide con el cálculo en el navegador (${p.calculado})` : disc ? `✗ Discrepancia: el cálculo da ${p.calculado}; se muestra el valor declarado` : 'Sin dato para comprobar'}
          </p>
        </div>
      );
    }
    case 'bandera':
      return (
        <p style={{ display: 'inline-flex', gap: 8, alignItems: 'center', fontFamily: "'Geist Mono',monospace", fontSize: 12, letterSpacing: '.04em', textTransform: 'uppercase', border: '1px solid currentColor', padding: '6px 12px', margin: '0 0 12px', color: p.valor === 'mejorando' ? 'var(--pos)' : p.valor === 'deteriorando' ? 'var(--neg)' : 'var(--ink)' }}>
          <span aria-hidden="true">{p.glifo}</span> Bandera: {p.etiqueta ?? p.valor}
        </p>
      );
    case 'tabla':
      return (
        <figure style={{ margin: '6px 0 14px' }}>
          <div className="tabla-wrap" tabIndex={0} role="region" aria-label="Tabla">
            <table>
              <thead><tr>{p.columnas.map((c: string) => <th key={c} scope="col">{c}</th>)}</tr></thead>
              <tbody>{p.filas.map((f: any[], i: number) => <tr key={i}>{f.map((c, j) => <Celda key={j} c={c} j={j} />)}</tr>)}</tbody>
            </table>
          </div>
          <figcaption><Proc p={p} /></figcaption>
        </figure>
      );
    case 'grafica': {
      const ver = !(b.titulo || '').toLowerCase().includes((p.titulo || '').toLowerCase().slice(0, 14));
      return (
        <figure style={{ margin: '6px 0 14px' }}>
          <figcaption style={{ textAlign: 'center', marginBottom: 10 }}>
            {ver && <span style={{ display: 'block', fontSize: 16, fontWeight: 600, letterSpacing: '-.01em' }}>{p.titulo}</span>}
            <span style={{ display: 'block', fontSize: 13, color: 'var(--muted)' }}>{p.unidad}</span>
          </figcaption>
          <div style={{ overflowX: 'auto' }}><Svg escena={p.escena} minW={b.ancho === 'c' ? '520px' : '340px'} /></div>
          <figcaption><Proc p={p} centro /></figcaption>
        </figure>
      );
    }
    default:
      return null;
  }
}

/** Reparte los bloques de una página en la rejilla de 12 columnas (misma regla que el prototipo). */
function distribuir(bloques: any[]) {
  const pesados = bloques.map((b) => b.ancho === 'c' || b.piezas.some((p: any) => p.tipo === 'grafica' || p.tipo === 'tabla'));
  const completo = bloques.map((b) => b.ancho === 'c');
  const span: number[] = new Array(bloques.length).fill(12);
  let i = 0, alt = 0;
  while (i < bloques.length) {
    const n = bloques.length - i;
    if (completo[i] || n === 1) { span[i] = 12; i += 1; continue; }
    let k = 2;
    if (n >= 3 && !pesados[i] && !pesados[i + 1] && !pesados[i + 2] && !completo[i + 1] && !completo[i + 2]) k = 3;
    else if (completo[i + 1] || (n === 3 && completo[i + 2] === false && !(pesados[i] && pesados[i + 1]))) k = completo[i + 1] ? 1 : 2;
    if (k === 1) { span[i] = 12; i += 1; continue; }
    if (k === 3) { span[i] = span[i + 1] = span[i + 2] = 4; i += 3; continue; }
    const p0 = pesados[i], p1 = pesados[i + 1];
    let s0 = 6, s1 = 6;
    if (p0 !== p1) { s0 = p0 ? 8 : 4; s1 = 12 - s0; } else { alt++; if (alt % 2) { s0 = 5; s1 = 7; } else { s0 = 7; s1 = 5; } }
    span[i] = s0; span[i + 1] = s1; i += 2;
  }
  return span;
}

function Bloque({ b, span, i }: { b: any; span: number; i: number }) {
  const fuerte = b.estilo === 'accion' || b.estilo === 'decision';
  const st: React.CSSProperties = { minWidth: 0, padding: 24, background: 'var(--card)', borderRadius: 22, gridColumn: `span ${span}`, animation: `vb-up .65s ${EASE} ${Math.min(i, 8) * 0.05}s both`, scrollMarginTop: 140 };
  if (fuerte) Object.assign(st, { background: 'var(--navy)', color: 'var(--navy-ink)' });
  if (b.estilo === 'titular') Object.assign(st, { fontSize: 'clamp(19px,2vw,24px)', fontWeight: 500, lineHeight: 1.35, letterSpacing: '-.02em' });
  const antes = b.piezas.filter((p: any) => ['kpis', 'formula', 'bandera'].includes(p.tipo));
  const despues = b.piezas.filter((p: any) => !antes.includes(p));
  return (
    <section id={`b-${b.clave}`} data-bloque="" style={st}>
      {b.estilo !== 'titular' && <h3 style={{ fontSize: 16, fontWeight: 600, letterSpacing: '-.01em', margin: '0 0 12px', color: b.estado === 'n/a' ? 'var(--muted)' : 'inherit' }}>{b.titulo}</h3>}
      {b.estado === 'n/a' && <p style={{ fontSize: 13.5, color: 'var(--muted)', background: 'var(--soft)', borderRadius: 8, padding: '10px 12px', margin: 0 }}>⊘ n/a: {b.motivo}</p>}
      {b.estado === 'falta' && <p role="alert" style={{ color: 'var(--neg)', fontWeight: 600, border: '1.5px solid var(--neg)', borderRadius: 8, padding: '10px 12px', margin: 0 }}>✗ Falta el bloque obligatorio «{b.clave}»</p>}
      {antes.map((p: any, k: number) => <Pieza key={'a' + k} p={p} b={b} />)}
      {b.md.length > 0 && <Markdown nodos={b.md} />}
      {despues.map((p: any, k: number) => <Pieza key={'d' + k} p={p} b={b} />)}
    </section>
  );
}

function Verificacion({ e }: { e: EntradaReporte }) {
  const v = e.verificacion;
  return (
    <section id="verificacion" style={{ paddingTop: 72, scrollMarginTop: 84 }}>
      <header style={{ margin: '0 0 18px', padding: '20px 28px', background: '#d3e6dc', color: '#14213d', borderRadius: 22 }}>
        <h2 style={{ margin: 0, fontSize: 'clamp(26px,3.2vw,40px)', fontWeight: 600, letterSpacing: '-.035em', lineHeight: 1.1 }}>Verificación</h2>
      </header>
      <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit,minmax(min(100%,340px),1fr))', gap: 14 }}>
        <div style={{ background: 'var(--card)', borderRadius: 22, padding: 24 }}>
          <h3 style={{ fontSize: 16, fontWeight: 600, margin: '0 0 12px' }}>Bloques obligatorios</h3>
          <p className="mono" style={{ margin: '0 0 10px', fontSize: 12, letterSpacing: '.04em', textTransform: 'uppercase', color: v.completo ? 'var(--pos)' : 'var(--neg)' }}>
            {v.completo ? `✓ Completo · ${v.ok} ok · ${v.na} n/a con motivo` : `✗ Faltan ${v.faltan} bloques`}
          </p>
          {v.paginas.map((p) => (
            <p key={p.n} style={{ margin: '0 0 4px', fontSize: 13.5, display: 'flex', justifyContent: 'space-between' }}>
              <span>{String(p.n).padStart(2, '0')} · {p.titulo}</span><span className="mono" style={{ color: 'var(--muted)' }}>{p.ok + p.na}/{p.total}</span>
            </p>
          ))}
          {v.avisos.map((a) => <p key={a} style={{ fontSize: 12.5, color: 'var(--muted)' }}>! {a}</p>)}
        </div>
        <div style={{ background: 'var(--card)', borderRadius: 22, padding: 24 }}>
          <h3 style={{ fontSize: 16, fontWeight: 600, margin: '0 0 12px' }}>Aritmética que el navegador vuelve a calcular</h3>
          {e.aritmetica.map((a) => {
            const f = (x: number | null) => formatear(x, a.formato);
            const col = a.estado === 'ok' ? 'var(--pos)' : a.estado === 'discrepancia' ? 'var(--neg)' : 'var(--muted)';
            return (
              <div key={a.id} style={{ borderTop: '1px solid var(--line)', padding: '10px 0', fontSize: 13.5 }}>
                <div style={{ display: 'flex', justifyContent: 'space-between', gap: 10 }}>
                  <span>{a.formula}</span>
                  <span className="mono" style={{ fontSize: 11, letterSpacing: '.04em', textTransform: 'uppercase', color: col }}>{a.estado === 'ok' ? '✓ Coincide' : a.estado === 'discrepancia' ? '✗ Discrepancia' : '– Sin dato'}</span>
                </div>
                <div style={{ color: 'var(--muted)', fontSize: 12.5 }}>{a.estado === 'sin_dato' ? 'Sin dato para comprobar' : `Declarado ${f(a.declarado)} · calculado ${f(a.calculado)}`}</div>
              </div>
            );
          })}
        </div>
      </div>
    </section>
  );
}

export function Reporte({ entrada: e, tema, alternarTema }: { entrada: EntradaReporte; tema: string; alternarTema: () => void }) {
  const [sec, setSec] = useState(1);
  const m: any = e.report.meta, d: any = e.report.data;
  const { paginas, legal } = useMemo(() => {
    const legal: string[] = [];
    const paginas = construirPaginas(e.report).map((pg: any) => {
      const crudos = pg.bloques.filter((b: any) => {
        if (b.estilo !== 'legal') return true;
        if (b.estado === 'ok') legal.push(...b.md.map((n: any) => (n.tipo === 'p' ? [n.items[0]] : n.items).map((sg: any) => sg.map((s: any) => s.t).join('')).join(' ')));
        return false;
      });
      return { ...pg, crudos, span: distribuir(crudos) };
    });
    return { paginas, legal: legal.join(' ') };
  }, [e]);
  const ir = (n: number) => { const el = document.getElementById('p-' + n); if (el) window.scrollTo({ top: el.getBoundingClientRect().top + window.scrollY - 150, behavior: 'smooth' }); };
  useEffect(() => {
    window.scrollTo(0, 0); setSec(1);
    const on = () => {
      const act = [...document.querySelectorAll<HTMLElement>('[data-pagina]')].filter((x) => x.getBoundingClientRect().top < 200).pop();
      setSec(act ? Number(act.dataset.pagina) : 1);
    };
    window.addEventListener('scroll', on, { passive: true });
    return () => window.removeEventListener('scroll', on);
  }, [e.id]);
  const c = Object.fromEntries(e.aritmetica.map((a) => [a.id, a]));
  const hero = useMemo(() => charts.precioAncho(d.market.serie, { consenso: null, po: d.scenarios.po, tramos: [] }), [d]);
  const kpis = [
    { et: 'Precio objetivo', val: usd(d.scenarios.po, 0), o: 'estimacion', disc: c.po?.estado === 'discrepancia', fondo: '#e04e1f', tinta: '#fff', nota: ' · 12 meses' },
    { et: 'Potencial', val: pct(d.scenarios.potencial, true), o: 'calculo', disc: c.potencial?.estado === 'discrepancia', fondo: '#2f7d63', tinta: '#fff', nota: ' · vs. precio actual' },
    { et: 'Capitalización', val: usdMM(esNum(d.market.capitalizacion_m) ? d.market.capitalizacion_m / 1000 : null), o: 'mercado', disc: c.cap?.estado === 'discrepancia', fondo: '#ffffff', tinta: '#14213d', nota: '' },
    { et: 'Precio', val: usd(d.market.precio), o: 'mercado', disc: false, fondo: '#ffffff', tinta: '#14213d', nota: ' · ' + fecha(d.market.fecha_precio) },
  ];
  const claro = tema === 'claro';
  const vars: any = claro ? { '--ground': '#e9eaed', '--c-teal': '#2f7d63', '--c-coral': '#e04e1f', '--c-turquesa': '#c3c7ce', '--c-lavanda': '#cfe5db' } : {};
  return (
    <div className="sg" data-tema={tema} style={vars}>
      <Header vista="reporte" tema={tema} alternarTema={alternarTema} sticky extra={<><button type="button" className="btn-txt" onClick={() => window.print()}>Imprimir</button><a className="btn" href="#/reportes" style={{ textDecoration: 'none' }}>Ver reportes</a></>} />
      <div style={{ padding: '0 clamp(20px,6vw,90px)' }}>
        <div style={{ maxWidth: 1240, margin: '0 auto', padding: '10px 0 26px' }}>
          <div style={{ display: 'flex', flexWrap: 'wrap', alignItems: 'flex-end', justifyContent: 'space-between', gap: '16px 40px', padding: '14px 0 22px' }}>
            <div style={{ flex: '1 1 420px', minWidth: 0 }}>
              <p style={{ display: 'flex', flexWrap: 'wrap', gap: 8, margin: '0 0 14px' }}>
                <span style={{ fontSize: 12.5, fontWeight: 600, color: '#fff', background: 'var(--ink)', borderRadius: 6, padding: '4px 10px' }}>{m.ticker}</span>
                <span style={{ fontSize: 12.5, fontWeight: 500, color: 'var(--muted)', background: 'var(--card)', borderRadius: 6, padding: '4px 10px' }}>{fecha(m.fecha_corte)}</span>
                <span style={{ fontSize: 12.5, fontWeight: 500, color: '#1d7a4f', background: 'rgba(47,125,99,.14)', borderRadius: 6, padding: '4px 10px' }}>{(MODOS as any)[m.modo] ?? m.modo}</span>
                <span style={{ fontSize: 12.5, fontWeight: 500, color: 'var(--muted)', background: 'var(--card)', borderRadius: 6, padding: '4px 10px' }}>Versión {m.version}</span>
                <span style={{ fontSize: 12.5, fontWeight: 600, color: 'var(--ink)', background: 'var(--card)', borderRadius: 6, padding: '4px 10px' }}>{m.veredicto}</span>
              </p>
              <h1 style={{ margin: 0, fontSize: 'clamp(32px,4vw,48px)', fontWeight: 600, lineHeight: 1.1, letterSpacing: '-.035em' }}>{m.empresa}</h1>
              <p style={{ margin: '12px 0 0', maxWidth: '42em', fontSize: 16, lineHeight: 1.5, color: 'var(--muted)' }}>{m.perspectiva}</p>
              {m.cambio && <p style={{ margin: '10px 0 0', maxWidth: '42em', fontSize: 14, color: 'var(--muted)' }}><strong style={{ fontWeight: 600 }}>Cambio frente a la versión anterior:</strong> {m.cambio}</p>}
            </div>
            <div data-noprint="" style={{ display: 'flex', gap: 10, flexWrap: 'wrap' }}>
              <button type="button" className="cta cta-ink" onClick={() => ir(8)}>Ver la decisión</button>
              <button type="button" className="cta cta-card" onClick={() => ir(1)}>Leer la tesis</button>
            </div>
          </div>
          <div style={{ display: 'flex', flexWrap: 'wrap', gap: 14, alignItems: 'stretch' }}>
            <div style={{ flex: '1 1 420px', minWidth: 0, display: 'grid', gridTemplateColumns: 'repeat(2,minmax(0,1fr))', gap: 14 }}>
              {kpis.map((k, i) => (
                <div key={k.et} style={{ minWidth: 0, borderRadius: 22, padding: '20px 22px', display: 'flex', flexDirection: 'column', justifyContent: 'space-between', gap: 24, minHeight: 176, background: k.fondo, color: k.tinta, outline: k.disc ? '2px solid var(--neg)' : 'none', animation: `vb-up .6s ${EASE} ${i * 0.07}s both` }}>
                  <span style={{ fontSize: 'clamp(24px,2.4vw,32px)', fontWeight: 400, letterSpacing: '-.03em', lineHeight: 1.05 }}>{k.et}</span>
                  <span style={{ display: 'flex', flexDirection: 'column', gap: 4 }}>
                    <span style={{ fontSize: 'clamp(28px,2.8vw,38px)', fontWeight: 500, letterSpacing: '-.035em', lineHeight: 1 }}>{k.val}{k.disc ? ' ≠' : ''}</span>
                    <span style={{ fontSize: 12.5, opacity: 0.85 }}><Og o={k.o} />{k.nota}</span>
                  </span>
                </div>
              ))}
            </div>
            <figure style={{ flex: '1.25 1 460px', minWidth: 0, margin: 0, background: 'var(--card)', borderRadius: 22, padding: '20px 22px 16px', display: 'flex', flexDirection: 'column', animation: `vb-up .7s .2s ${EASE} both` }}>
              <figcaption style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', gap: 10, marginBottom: 6 }}>
                <span style={{ fontSize: 18, fontWeight: 600, letterSpacing: '-.01em' }}>Precio · 12 meses</span>
                <span style={{ fontSize: 12.5, color: 'var(--muted)', background: 'var(--soft)', borderRadius: 999, padding: '6px 12px' }}>US$ por acción</span>
              </figcaption>
              <div style={{ flex: 1, display: 'flex', alignItems: 'center', overflowX: 'auto' }}><div style={{ width: '100%' }}><Svg escena={hero as any} minW="420px" /></div></div>
            </figure>
          </div>
        </div>
      </div>
      <nav data-noprint="" aria-label="Secciones del reporte" style={{ position: 'sticky', top: 76, zIndex: 25, background: 'color-mix(in srgb,var(--ground) 92%,transparent)', backdropFilter: 'blur(8px)', padding: '12px clamp(20px,6vw,90px)' }}>
        <div style={{ maxWidth: 1240, margin: '0 auto', display: 'flex', flexWrap: 'wrap', alignItems: 'center', gap: 4, background: 'var(--card)', borderRadius: 26, padding: '7px 8px', width: 'fit-content' }}>
          {paginas.map((pg: any) => <a key={pg.n} href={`#p-${pg.n}`} className="pill-sec" aria-current={sec === pg.n ? 'location' : undefined} onClick={(ev) => { ev.preventDefault(); ir(pg.n); }}>{NAV_TIT[pg.n]}</a>)}
          <a href="#verificacion" className="pill-sec" onClick={(ev) => { ev.preventDefault(); document.getElementById('verificacion')?.scrollIntoView({ behavior: 'smooth' }); }}>Verificación</a>
        </div>
      </nav>
      <main id="contenido" style={{ padding: '0 clamp(20px,6vw,90px) 90px' }}>
        <div style={{ maxWidth: 1240, margin: '0 auto' }}>
          {paginas.map((pg: any) => (
            <section key={pg.n} id={`p-${pg.n}`} data-pagina={pg.n} aria-labelledby={`h-${pg.n}`} style={{ paddingTop: 72, scrollMarginTop: 84 }}>
              <header style={{ margin: '0 0 18px', padding: '20px 28px', background: '#d3e6dc', color: '#14213d', borderRadius: 22, display: 'flex', alignItems: 'center', gap: 16 }}>
                <span aria-hidden="true" style={{ flex: 'none', width: 44, height: 44, borderRadius: 12, background: TC[(pg.n - 1) % 6], color: '#fff', display: 'flex', alignItems: 'center', justifyContent: 'center', fontWeight: 600, fontSize: 20 }}>{pg.n}</span>
                <h2 id={`h-${pg.n}`} style={{ margin: 0, fontSize: 'clamp(26px,3.2vw,40px)', fontWeight: 600, letterSpacing: '-.035em', lineHeight: 1.1 }}>{pg.titulo}</h2>
              </header>
              <div style={{ display: 'grid', gridTemplateColumns: 'repeat(12,minmax(0,1fr))', gap: 14, alignItems: 'stretch' }}>
                {pg.crudos.map((b: any, i: number) => <Bloque key={b.clave} b={b} span={pg.span[i]} i={i} />)}
              </div>
            </section>
          ))}
          {e.versiones.length > 1 && (
            <section style={{ paddingTop: 72 }}>
              <h2 style={{ fontSize: 22, fontWeight: 600, letterSpacing: '-.02em', margin: '0 0 14px' }}>Versiones de {m.ticker}</h2>
              <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fill,minmax(min(100%,300px),1fr))', gap: 12 }}>
                {e.versiones.map((x) => (
                  <a key={x.id} href={`#/r/${x.id}`} aria-current={x.id === e.id ? 'page' : undefined} style={{ display: 'flex', flexDirection: 'column', gap: 2, padding: '16px 18px', background: 'var(--card)', border: '1px solid var(--line)', borderRadius: 14, textDecoration: 'none', color: x.id === e.id ? 'var(--ink)' : 'var(--muted)' }}>
                    <span style={{ fontWeight: 500 }}>v{x.version ?? '?'} · {fecha(x.fecha)}</span>
                    <span style={{ fontSize: 13 }}>{(MODOS as any)[x.modo] ?? x.modo}{x.cambio ? ` — ${x.cambio}` : ''}</span>
                  </a>
                ))}
              </div>
            </section>
          )}
          <Verificacion e={e} />
          <p style={{ margin: '56px 0 0', fontSize: 11.5, lineHeight: 1.5, color: 'var(--muted)', maxWidth: '60em' }}>{legal}</p>
        </div>
      </main>
    </div>
  );
}
