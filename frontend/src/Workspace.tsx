import { useMemo, useState } from 'react'
import { demoCompanies, demoHealth, syntheticDrawdown, syntheticPe, syntheticPrice, type DemoCompany } from './data/demoData'
import './workspace.css'

type IconName = 'home' | 'company' | 'portfolio' | 'journal' | 'alerts' | 'search' | 'moon' | 'sun' | 'arrow' | 'plus'
const paths: Record<IconName, string> = {
  home: 'M3 10.5 12 3l9 7.5M5.5 9.5V21h13V9.5M9 21v-7h6v7', company: 'M4 21V5l8-2v18M12 8h8v13M2 21h20',
  portfolio: 'M3 7h18v13H3zM8 7V4h8v3M3 12h18M10 12v2h4v-2', journal: 'M4 4.5A2.5 2.5 0 0 1 6.5 2H20v18H6.5A2.5 2.5 0 0 0 4 22zM4 4.5v15A2.5 2.5 0 0 1 6.5 17H20',
  alerts: 'M18 8a6 6 0 0 0-12 0c0 7-3 7-3 9h18c0-2-3-2-3-9M10 21h4', search: 'm20 20-4.2-4.2M17 10.5a6.5 6.5 0 1 1-13 0 6.5 6.5 0 0 1 13 0Z',
  moon: 'M20.5 15.5A8.5 8.5 0 0 1 8.5 3.5 8.5 8.5 0 1 0 20.5 15.5Z', sun: 'M12 3v2m0 14v2M3 12h2m14 0h2M5.6 5.6 7 7m10 10 1.4 1.4m0-12.8L17 7M7 17l-1.4 1.4M16 12a4 4 0 1 1-8 0 4 4 0 0 1 8 0Z',
  arrow: 'M5 12h14m-6-6 6 6-6 6', plus: 'M12 5v14M5 12h14',
}
function Icon({ name, size = 16 }: { name: IconName; size?: number }) { return <svg aria-hidden="true" width={size} height={size} viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.7" strokeLinecap="round" strokeLinejoin="round"><path d={paths[name]} /></svg> }

function Trend({ data, color, fill, min, max, label }: { data: number[]; color: string; fill?: string; min: number; max: number; label: string }) {
  const points = data.map((value, i) => `${12 + i * 976 / (data.length - 1)},${12 + (max - value) * 76 / (max - min)}`).join(' ')
  return <svg className="trend" viewBox="0 0 1000 104" preserveAspectRatio="none" role="img" aria-label={label}>{[24, 48, 72].map((y) => <line key={y} x1="12" x2="988" y1={y} y2={y} className="chart-grid" />)}{fill && <polygon points={`12,92 ${points} 988,92`} fill={fill} />}<polyline points={points} fill="none" stroke={color} strokeWidth="2.5" vectorEffect="non-scaling-stroke" /></svg>
}
function State({ value }: { value: DemoCompany['status'] }) { return <span className={`state ${value}`}><i />{value === 'estable' ? 'Estable' : value === 'revisar' ? 'Revisar' : 'Datos limitados'}</span> }

export default function Workspace() {
  const [screen, setScreen] = useState<'home' | 'detail'>('home')
  const [selected, setSelected] = useState<DemoCompany>(demoCompanies[0])
  const [query, setQuery] = useState('')
  const [search, setSearch] = useState(false)
  const [dark, setDark] = useState(() => typeof window.matchMedia === 'function' && window.matchMedia('(prefers-color-scheme: dark)').matches)
  const [range, setRange] = useState('1A')
  const [tab, setTab] = useState('Resumen')
  const companies = useMemo(() => demoCompanies.filter((item) => `${item.name} ${item.symbol}`.toLowerCase().includes(query.toLowerCase())), [query])
  const open = (company: DemoCompany) => { setSelected(company); setScreen('detail'); setTab('Resumen') }

  return <div className={`singular${dark ? ' theme-dark' : ''}`}>
    <aside className="side">
      <button className="wordmark" onClick={() => setScreen('home')}><span>S</span>SINGULAR</button>
      <div className="workspace-caption">ESPACIO PERSONAL <b>DEMO</b></div>
      <nav className="sidenav" aria-label="Navegación principal">
        <button className={screen === 'home' ? 'current' : ''} onClick={() => setScreen('home')}><Icon name="home" />Inicio</button>
        <button className={screen === 'detail' ? 'current' : ''} onClick={() => open(selected)}><Icon name="company" />Empresas</button>
        <button disabled title="Previsto; no disponible en la demo"><Icon name="portfolio" />Cartera <small>Próximamente</small></button>
        <button disabled title="Previsto; no disponible en la demo"><Icon name="journal" />Bitácora <small>Próximamente</small></button>
        <button disabled title="Previsto; no disponible en la demo"><Icon name="alerts" />Alertas <small>Próximamente</small></button>
      </nav>
      <div className="side-bottom"><div className="local-state"><i /> <span><b>Modo local</b><small>Sin fuentes conectadas</small></span></div><button className="side-settings" disabled>Ajustes</button><div className="user-profile"><i>U</i><span><b>Usuario de prueba</b><small>Cuenta de demostración</small></span></div></div>
    </aside>

    <main className="content">
      <header className="toolbar"><div className="crumb">Singular <span>/</span> <b>{screen === 'home' ? 'Inicio' : selected.symbol}</b></div><div className="toolbar-actions">
        {search && <input className="searchbox" value={query} onChange={(e) => setQuery(e.target.value)} placeholder="Buscar empresa" aria-label="Buscar empresa" autoFocus />}
        <button aria-label="Buscar empresa" onClick={() => setSearch(!search)}><Icon name="search" /></button><button aria-label={dark ? 'Cambiar a tema claro' : 'Cambiar a tema oscuro'} onClick={() => setDark(!dark)}><Icon name={dark ? 'sun' : 'moon'} /></button><span className="toolbar-avatar">U</span>
      </div></header>
      <div className="demo-strip"><strong>DEMO VISUAL · DATOS FICTICIOS</strong><span>Sin datos reales, cálculos financieros, proveedores ni guardado.</span><button onClick={() => setScreen('home')}>Qué incluye →</button></div>

      {screen === 'home' ? <section className="page" aria-labelledby="home-heading">
        <div className="page-head"><div><div className="overline">MI ESPACIO</div><h1 id="home-heading">Tablero de seguimiento</h1><p>Revisa precio, valuación y estado del negocio sin confundirlos.</p></div><button className="action" onClick={() => open(demoCompanies[0])}><Icon name="plus" /> Explorar empresa</button></div>
        <div className="summary-strip"><div><small>Valor de cartera <i>DEMO</i></small><strong>$184,220 <em>MXN</em></strong><span>Corte ficticio · no es saldo real</span></div><div><small>En seguimiento</small><strong>05 <em>emisoras</em></strong><span>Todas ficticias</span></div><div><small>En revisión</small><strong className="amber">01 <em>empresa</em></strong><span>Ejemplo de alerta visual</span></div><div><small>Última actualización</small><strong className="date">30 sep 2026</strong><span>Fecha ficticia</span></div></div>
        <div className="list-head"><div><h2>Lista de seguimiento</h2><p>Selecciona una empresa para abrir su expediente.</p></div><button className="quiet" onClick={() => setSearch(true)}><Icon name="search" /> Buscar</button></div>
        <div className="table-shell"><div className="table-scroll"><table><thead><tr><th>EMPRESA</th><th>PRECIO</th><th>DESDE MÁXIMO</th><th>P/E TTM</th><th>SALUD DEL NEGOCIO</th><th>LECTURA</th><th /></tr></thead><tbody>{companies.map((company) => <tr key={company.symbol}>
          <td><button className="company-link" aria-label={`Abrir expediente de ${company.symbol}`} onClick={() => open(company)}><i>{company.symbol.slice(-1)}</i><span><b>{company.name}</b><small>{company.symbol} · ficticia</small></span></button></td>
          <td><b>${company.price.toFixed(2)}</b><small className={company.change < 0 ? 'loss' : 'gain'}>{company.change > 0 ? '+' : ''}{company.change.toFixed(1)}% día</small></td><td className="loss">{company.drawdown.toFixed(1)}%</td><td>{company.pe.toFixed(1)}×</td><td><State value={company.status} /></td><td><span className={`reading ${company.status}`}>{company.status === 'revisar' ? 'Con alertas' : company.status === 'datos limitados' ? 'Insuficiente' : 'Justa'}</span></td><td><button className="open-arrow" aria-label={`Abrir expediente de ${company.symbol}`} onClick={() => open(company)}><Icon name="arrow" /></button></td>
        </tr>)}</tbody></table></div>{companies.length === 0 && <div className="empty">No hay coincidencias. Prueba otro nombre o símbolo.</div>}<div className="table-foot"><span>5 empresas ficticias</span><span>Valores de ejemplo; no son observaciones ni recomendaciones.</span></div></div>
        <div className="home-lower"><section><div className="list-head"><div><h2>Actividad de ejemplo</h2><p>Cómo podría verse el registro de cambios.</p></div><button className="quiet" disabled>Ver todo</button></div><div className="event"><i className="event-dot warn" /><span><b>Condición de negocio para Cedar Health</b><small>Señal de revisión · regla ficticia</small></span><time>Hace 2 h</time></div><div className="event"><i className="event-dot info" /><span><b>Actualización de muestra</b><small>Sin proveedor conectado · solo visual</small></span><time>Ayer</time></div></section><aside className="principle"><small>PRINCIPIO DE ANÁLISIS</small><h2>Una caída no explica por sí sola el negocio.</h2><p>Singular separará la historia del precio, la salud financiera y las condiciones de tu tesis. Esta demo muestra la estructura; no calcula señales.</p></aside></div>
      </section> : <section className="page detail" aria-labelledby="detail-heading">
        <div className="back-row"><button onClick={() => setScreen('home')}>← Volver al tablero</button><span>Corte ficticio · 30 sep 2026</span></div>
        <div className="issuer"><div className="issuer-main"><i className="issuer-mark">{selected.symbol.slice(-1)}</i><div><div className="issuer-meta">{selected.symbol} <span>·</span> {selected.sector}</div><h1 id="detail-heading">Expediente de análisis · {selected.symbol}</h1><p>{selected.name} <b className="fiction-tag">EMPRESA FICTICIA</b></p></div></div><div className="issuer-read"><span className="reading estable">Justa · salud estable</span><small>Calificación ilustrativa <b>{selected.score || '—'}<em>/100</em></b></small></div></div>
        <nav className="tabs" aria-label="Secciones del expediente">{['Resumen', 'Valuación', 'Salud', 'Bitácora'].map((item) => <button key={item} className={tab === item ? 'selected' : ''} onClick={() => { setTab(item); document.getElementById(item === 'Resumen' ? 'resumen' : item.toLowerCase())?.scrollIntoView({ behavior: 'smooth', block: 'start' }) }}>{item}</button>)}</nav>
        <section className="chart-section" id="resumen"><div className="chart-head"><div><h2>Precio, caída y múltiplo histórico</h2><p>Series sintéticas para ilustrar la composición; no son análisis de mercado.</p></div><div className="chart-tools"><div className="ranges">{['1A', '3A', '5A', '10A', 'Máx'].map((r) => <button key={r} className={r === range ? 'on' : ''} disabled={r !== range} aria-pressed={r === range} title="Muestra visual; no filtra datos" onClick={() => setRange(r)}>{r}</button>)}</div><button disabled>USD⌄</button></div></div>
          <div className="plots"><div className="plot price-plot"><div className="plot-label"><span>Precio y banda ilustrativa</span><b>USD · sintético</b></div><div className="plot-area"><div className="band-label">Banda ilustrativa</div><Trend data={syntheticPrice} color="#2e6d61" fill="rgba(46,109,97,.08)" min={25} max={52} label="Serie ficticia de precio"/><span className="axis top">$50</span><span className="axis bottom">$25</span></div></div>
          <div className="plot"><div className="plot-label"><span>Distancia a máximo</span><b className="loss">−18.4%</b></div><Trend data={syntheticDrawdown} color="#b45b48" fill="rgba(180,91,72,.12)" min={-55} max={4} label="Drawdown ficticio"/></div>
          <div className="plot"><div className="plot-label"><span>P/E TTM · GAAP</span><b>24.6× <small>mediana 5A: 22.1×</small></b></div><Trend data={syntheticPe} color="#4776a8" min={17} max={33} label="P E ficticio"/></div>
          <div className="xaxis"><span>OCT ’25</span><span>ENE ’26</span><span>ABR ’26</span><span>JUL ’26</span><span>SEP ’26</span></div></div>
          <div className="legend"><span><i className="key-price" />Precio sintético</span><span><i className="key-loss" />Drawdown</span><span><i className="key-pe" />P/E TTM</span><span><i className="key-band" />Banda ilustrativa</span><small>Los controles de rango son solo visuales.</small></div>
        </section>
        <div className="detail-grid">
          <section className="dossier" id="valuación"><div className="dossier-head"><div><small>01 / VALUACIÓN</small><h2>Rango de valor ilustrativo</h2></div><button disabled>¿Cómo se calcularía? →</button></div><div className="value-labels"><span>Bajista <b>$25</b></span><span>Base <b>$34</b></span><span>Alcista <b>$43</b></span></div><div className="value-line"><i /><b /></div><p className="current-price">Precio ficticio actual: <strong>$42.80 USD</strong></p><div className="assumptions"><span>EPS normalizado <b>$1.38</b></span><span>Múltiplo de salida <b>20–31×</b></span><span>Horizonte <b>3 años</b></span></div><small className="fineprint">Escenarios de muestra; no es valuación calculada ni precio objetivo.</small></section>
          <section className="dossier" id="salud"><div className="dossier-head"><div><small>02 / NEGOCIO</small><h2>Salud del negocio</h2></div><State value="estable" /></div><div className="health-head"><b>Semáforo <span>Verde ilustrativo</span></b><small>4 métricas · sin fuente</small></div><div className="health-list">{demoHealth.map((row) => <div key={row.metric}><span><i />{row.metric}</span><b>{row.value}</b><small>{row.trend}</small></div>)}</div><small className="fineprint">Umbrales y estados ficticios; no diagnostican una empresa real.</small></section>
          <section className="dossier analogs"><div className="dossier-head"><div><small>03 / HISTORIA</small><h2>Situaciones análogas</h2></div><span className="low-n">Muestra baja</span></div><p>Episodios parecidos por profundidad de caída y percentil de múltiplo.</p><div className="analog-values"><div><small>Casos</small><b>7 <i>n</i></b></div><div><small>Positivos a 12 m</small><b>4 de 7</b></div><div><small>Mediana retorno</small><b className="gain">+8.2%</b></div></div><div className="uncertainty">Con pocos episodios, la distribución sería incierta. Números ficticios.</div></section>
          <section className="dossier thesis" id="bitácora"><div className="dossier-head"><div><small>04 / TESIS PERSONAL</small><h2>Condiciones de revisión</h2></div><button disabled>Editar tesis</button></div><blockquote>“El negocio conserva su margen y el flujo de efectivo sigue positivo mientras invierto a largo plazo.”</blockquote><div className="condition"><i>1</i><span><b>Margen operativo &lt; 15%</b><small>Revisar durante 2 trimestres.</small></span><em>Sin evaluar</em></div><div className="condition"><i>2</i><span><b>Deuda neta / EBITDA &gt; 3×</b><small>Revisar en cada actualización trimestral.</small></span><em>Sin evaluar</em></div><small className="fineprint">Tesis y condiciones ficticias; no son consejo de inversión.</small></section>
        </div><footer className="legal">Singular es una herramienta educativa. Esta demo usa datos ficticios y no constituye asesoría ni recomendación de inversión.</footer>
      </section>}
      {screen === 'home' && <footer className="legal home-legal">Esta demo usa datos completamente ficticios. Singular no ofrece asesoría ni recomendaciones de inversión.</footer>}
    </main>
  </div>
}
