import { useEffect, useState } from 'react';
import type { Catalogo } from './types';
import { cargarCatalogo } from './api';
import { Header } from './singular/Shell';
import { Inicio, Listado, Metodo } from './singular/Paginas';
import { Reporte } from './singular/Reporte';
import { TEXTOS_OBLIGATORIOS } from './core/blocks.js';

function useHash() {
  const [hash, setHash] = useState(() => window.location.hash);
  useEffect(() => {
    const on = () => setHash(window.location.hash);
    window.addEventListener('hashchange', on);
    return () => window.removeEventListener('hashchange', on);
  }, []);
  return hash;
}

type Tema = 'claro' | 'oscuro';
function useTema(): [Tema, () => void] {
  const [tema, setTema] = useState<Tema>(() => {
    const q = new URLSearchParams(window.location.search).get('tema');
    const g = q === 'claro' || q === 'oscuro' ? q : localStorage.getItem('sg-tema');
    if (g === 'claro' || g === 'oscuro') return g;
    return window.matchMedia?.('(prefers-color-scheme: dark)').matches ? 'oscuro' : 'claro';
  });
  useEffect(() => {
    document.documentElement.dataset.tema = tema;
    localStorage.setItem('sg-tema', tema);
  }, [tema]);
  return [tema, () => setTema((t) => (t === 'claro' ? 'oscuro' : 'claro'))];
}

export function App() {
  const hash = useHash();
  const [tema, alternar] = useTema();
  const [cat, setCat] = useState<Catalogo | null>(null);
  const [error, setError] = useState<string | null>(null);
  useEffect(() => {
    cargarCatalogo().then(setCat).catch((e) => setError(String(e?.message ?? e)));
  }, []);

  const m = /^#\/r\/([^/]+)/.exec(hash);
  const vista = m ? 'reporte' : hash.startsWith('#/reportes') ? 'reportes' : hash.startsWith('#/metodo') ? 'metodo' : 'inicio';
  const entrada = m && cat ? cat.reportes.find((r) => r.id === decodeURIComponent(m[1])) : undefined;
  const ultimo = cat?.reportes[0]?.id;

  useEffect(() => {
    document.title = entrada ? `${entrada.ticker} · ${entrada.fecha} — Singular` : 'Singular';
    if (vista !== 'reporte') window.scrollTo(0, 0);
  }, [entrada, vista]);

  const pie = (
    <footer data-noprint="" style={{ padding: '22px clamp(20px,6vw,90px) 28px', borderTop: '1px solid var(--line)', fontSize: 12, color: 'var(--muted)' }}>
      {TEXTOS_OBLIGATORIOS.map((t) => <p key={t} style={{ margin: '0 0 4px' }}>{t}</p>)}
    </footer>
  );

  if (vista === 'reporte' && entrada && cat) {
    return <><a className="saltar" href="#contenido">Saltar al contenido</a><Reporte entrada={entrada} tema={tema} alternarTema={alternar} /></>;
  }
  return (
    <div className="sg" data-tema={tema} style={{ display: 'flex', flexDirection: 'column' }}>
      <a className="saltar" href="#contenido">Saltar al contenido</a>
      <Header vista={vista} tema={tema} alternarTema={alternar} ultimoId={ultimo} />
      {error ? <p role="alert" style={{ padding: '40px clamp(20px,6vw,90px)', color: 'var(--neg)' }}>No se pudieron cargar los reportes: {error}</p>
        : !cat ? <p className="mono" style={{ padding: '40px clamp(20px,6vw,90px)', color: 'var(--muted)', fontSize: 13 }}>/ cargando reportes…</p>
        : vista === 'reporte' ? <main id="contenido" style={{ padding: '60px clamp(20px,6vw,90px)' }}><p>No existe el reporte «{decodeURIComponent(m![1])}».</p><a href="#/reportes">Volver a los reportes</a></main>
        : vista === 'reportes' ? <Listado catalogo={cat} />
        : vista === 'metodo' ? <Metodo />
        : <Inicio catalogo={cat} />}
      {pie}
    </div>
  );
}
