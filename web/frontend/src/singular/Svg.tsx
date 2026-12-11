import { useEffect, useId, useRef, useState } from 'react';
import type { Escena } from '../types';

const EASE = 'cubic-bezier(.2,.7,.2,1)';
/** Tamaño mínimo legible (px en pantalla) del texto de una gráfica. */
const MIN_PX = 12;
const col = (n: unknown) => (n ? `var(--c-${n})` : 'none');

/** Dibuja una escena SVG calculada por core/charts.js (mismas reglas de animación que el prototipo). */
export function Svg({ escena, minW = '0' }: { escena: Escena; minW?: string }) {
  const id = 'g' + useId().replace(/[^a-zA-Z0-9]/g, '');
  const ref = useRef<SVGSVGElement>(null);
  const [ancho, setAncho] = useState(0);
  useEffect(() => {
    const el = ref.current;
    if (!el || typeof ResizeObserver === 'undefined') return;
    const ro = new ResizeObserver(() => setAncho(el.getBoundingClientRect().width));
    ro.observe(el); setAncho(el.getBoundingClientRect().width);
    return () => ro.disconnect();
  }, []);
  // unidades del viewBox por px de pantalla: si el texto saldría menor que MIN_PX, se agranda
  const piso = ancho > 0 ? (MIN_PX * escena.w) / ancho : 0;
  const els = escena.els as any[];
  const colores = [...new Set(els.filter((e) => e.fade).map((e) => e.s as string))];
  return (
    <svg ref={ref} viewBox={`0 0 ${escena.w} ${escena.h}`} role="img" aria-label={escena.alt} style={{ display: 'block', width: '100%', height: 'auto', minWidth: minW, fontFamily: 'inherit', overflow: 'visible' }}>
      <defs>
        <pattern id={id + 'p'} width={5} height={5} patternUnits="userSpaceOnUse" patternTransform="rotate(45)"><rect width={2} height={5} fill="var(--c-bg)" opacity={0.75} /></pattern>
        <filter id={id + 'b'} x="-10%" y="-50%" width="120%" height="200%"><feGaussianBlur stdDeviation={3} /></filter>
        {colores.map((c) => (
          <linearGradient key={c} id={`${id}-${c}`} x1={0} x2={1} y1={0} y2={0}>
            <stop offset={0} style={{ stopColor: col(c), stopOpacity: 0.12 }} />
            <stop offset={0.16} style={{ stopColor: col(c), stopOpacity: 1 }} />
            <stop offset={0.84} style={{ stopColor: col(c), stopOpacity: 1 }} />
            <stop offset={1} style={{ stopColor: col(c), stopOpacity: 0.12 }} />
          </linearGradient>
        ))}
      </defs>
      {els.map((e, k) => {
        switch (e.t) {
          case 'rect': {
            const anim = e.grow || e.growX ? { transformBox: 'fill-box' as const, transformOrigin: e.grow ? 'bottom' : 'left', animation: `${e.grow ? 'vb-grow' : 'vb-growx'} .9s ${EASE} ${0.15 + (e.k || 0) * 0.06}s both` } : undefined;
            return (
              <g key={k} style={anim}>
                <rect x={e.x} y={e.y} width={e.w} height={e.h} rx={e.rx} fill={col(e.f)} opacity={e.o} />
                {e.hatch ? <rect x={e.x} y={e.y} width={e.w} height={e.h} rx={e.rx} fill={`url(#${id}p)`} /> : null}
              </g>
            );
          }
          case 'line': return <line key={k} x1={e.x1} y1={e.y1} x2={e.x2} y2={e.y2} stroke={col(e.s)} strokeWidth={e.sw} opacity={e.o} strokeDasharray={e.dash || undefined} strokeLinecap="round" />;
          case 'poly': return <polyline key={k} points={e.pts} fill="none" stroke={col(e.s)} strokeWidth={e.sw} strokeDasharray={e.dash || undefined} strokeLinejoin="round" />;
          case 'path': return (
            <path key={k} d={e.d} fill={col(e.f)} opacity={e.o} stroke={e.fade ? `url(#${id}-${e.s})` : col(e.s)} strokeWidth={e.sw} strokeLinecap="round" strokeLinejoin="round"
              strokeDasharray={e.draw ? 1 : e.dash || undefined} pathLength={e.draw ? 1 : undefined} filter={e.glow ? `url(#${id}b)` : undefined}
              style={e.draw ? { animation: 'vb-draw 1.6s cubic-bezier(.3,.6,.2,1) .15s both' } : e.glow ? { animation: 'vb-fade 1s .9s both' } : undefined} />
          );
          case 'circle': return <circle key={k} cx={e.cx} cy={e.cy} r={e.r} fill={col(e.f)} stroke={col(e.s)} strokeWidth={e.sw} style={{ animation: 'vb-fade .5s 1.2s both' }} />;
          case 'text': return <text key={k} x={e.x} y={e.y} fontSize={Math.max(e.sz, piso)} fontWeight={e.w} fill={col(e.f)} opacity={e.o} textAnchor={e.a}>{e.txt}</text>;
          default: return null;
        }
      })}
    </svg>
  );
}
