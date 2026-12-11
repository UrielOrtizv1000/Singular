import type { ReactNode } from 'react';

export type Vista = 'inicio' | 'reportes' | 'metodo' | 'reporte';
export const irA = (h: string) => (ev?: { preventDefault: () => void }) => { ev?.preventDefault(); window.location.hash = h; window.scrollTo(0, 0); };

export function Header({ vista, tema, alternarTema, ultimoId, extra, sticky }: { vista: Vista; tema: string; alternarTema: () => void; ultimoId?: string; extra?: ReactNode; sticky?: boolean }) {
  const actual = vista === 'reporte' ? 'reportes' : vista;
  const menu: [Vista, string, string][] = [['inicio', 'Inicio', '#/'], ['reportes', 'Reportes', '#/reportes'], ['metodo', 'Método', '#/metodo']];
  return (
    <header data-noprint="" className="hdr" style={sticky ? { position: 'sticky', top: 0, zIndex: 30, background: 'color-mix(in srgb,var(--ground) 92%,transparent)', backdropFilter: 'blur(8px)', height: 76, padding: '0 clamp(20px,6vw,90px)' } : undefined}>
      <a href="#/" className="logo" aria-label="Singular, inicio"><span aria-hidden="true" className="estrella" />Singular</a>
      <nav aria-label="Principal" className="pills">
        {menu.map(([k, t, h]) => <a key={k} href={h} aria-current={actual === k ? 'page' : undefined}>{t}</a>)}
      </nav>
      <div className="acciones">
        {extra}
        <button type="button" className="btn-txt" onClick={alternarTema} aria-label={`Cambiar a tema ${tema === 'claro' ? 'oscuro' : 'claro'}`}>{tema === 'claro' ? 'Tema oscuro' : 'Tema claro'}</button>
        {vista !== 'reporte' && ultimoId ? <a className="btn" href={`#/r/${ultimoId}`} style={{ textDecoration: 'none' }}>Abrir reporte</a> : null}
      </div>
    </header>
  );
}
