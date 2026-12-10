export type DemoCompany = {
  symbol: string
  name: string
  sector: string
  price: number
  change: number
  drawdown: number
  pe: number
  status: 'estable' | 'revisar' | 'datos limitados'
  score: number
}

// Entirely invented values for layout demonstration; not market observations.
export const demoCompanies: DemoCompany[] = [
  { symbol: 'SYN-01', name: 'Aster Labs', sector: 'Software · ficticio', price: 42.8, change: -1.2, drawdown: -18.4, pe: 24.6, status: 'estable', score: 74 },
  { symbol: 'SYN-02', name: 'Northstar Devices', sector: 'Semiconductores · ficticio', price: 87.2, change: 2.4, drawdown: -11.7, pe: 31.2, status: 'estable', score: 81 },
  { symbol: 'SYN-03', name: 'Cedar Health', sector: 'Salud · ficticio', price: 26.4, change: -3.1, drawdown: -32.8, pe: 18.1, status: 'revisar', score: 48 },
  { symbol: 'SYN-04', name: 'Meridian Foods', sector: 'Consumo · ficticio', price: 61.9, change: 0.6, drawdown: -6.2, pe: 20.4, status: 'estable', score: 69 },
  { symbol: 'SYN-05', name: 'Blue Current', sector: 'Energía · ficticio', price: 35.1, change: -0.8, drawdown: -24.1, pe: 16.7, status: 'datos limitados', score: 0 },
]

export const syntheticPrice = [
  28, 29, 28.4, 30, 31, 29.8, 32.2, 33, 32.4, 34.5, 35, 34, 36, 37.2, 36.1,
  38.4, 39.1, 37.8, 40, 41.6, 40.7, 43, 44.2, 42.8, 45.3, 44.1, 46, 47.8,
  45.6, 48.2, 49.5, 47.1, 45, 46.3, 43.8, 44.6, 41.7, 42.5, 40.1, 41.4,
  38.9, 40, 37.6, 39, 36.8, 38.2, 35.5, 37, 34.8, 36.4, 33.9, 35.1, 32.7,
  34.6, 32.1, 33.8, 31.9, 34.1, 33.2, 35.7, 34.8, 37.2, 36.6, 39, 38.1, 42.8,
]

export const syntheticDrawdown = [
  -2, -1, -3, -1, 0, -3, -1, 0, -2, 0, -1, -3, -1, 0, -3, -1, 0, -2, 0, -1,
  0, -2, 0, -3, -1, 0, -2, 0, -1, 0, -2, -4, -8, -6, -11, -9, -15, -13, -18,
  -16, -21, -18, -24, -20, -26, -22, -29, -25, -31, -27, -34, -30, -36, -32,
  -38, -34, -40, -36, -42, -39, -44, -41, -46, -42, -47, -44, -40,
]

export const syntheticPe = [
  19, 19.4, 19.1, 20, 20.4, 19.8, 20.7, 21.1, 20.6, 21.8, 22, 21.5, 22.4, 23,
  22.1, 23.5, 24, 23.2, 24.5, 25.3, 24.7, 26, 27.2, 26, 27.8, 27, 28.2, 29,
  27.8, 29.5, 30.2, 28.6, 27.2, 28, 26.5, 27.1, 25.2, 25.8, 24.3, 25.1,
  23.5, 24, 22.6, 23.4, 21.9, 22.6, 21.1, 22, 20.5, 21.5, 20.2, 20.9, 19.8,
  20.7, 19.4, 20.2, 19.2, 20.5, 19.8, 21.2, 20.6, 22, 21.5, 23.1, 22.6, 24.6,
]

export const demoHealth = [
  { metric: 'Crecimiento de ventas', value: '+12.4%', trend: 'Estable', tone: 'good' },
  { metric: 'Margen operativo', value: '18.2%', trend: '+0.8 pp', tone: 'good' },
  { metric: 'Flujo libre de efectivo', value: 'Positivo', trend: '4 trimestres', tone: 'good' },
  { metric: 'Deuda neta / EBITDA', value: '1.4×', trend: 'Sin cambio', tone: 'good' },
]
