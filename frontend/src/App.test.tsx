// @vitest-environment jsdom
import { fireEvent, render, screen } from '@testing-library/react'
import { describe, expect, it } from 'vitest'
import Workspace from './Workspace'

describe('company dossier navigation', () => {
  it('opens the selected synthetic company from the watchlist', () => {
    render(<Workspace />)

    fireEvent.click(screen.getAllByRole('button', { name: 'Abrir expediente de SYN-01' })[0])

    expect(
      screen.getByRole('heading', { name: 'Expediente de análisis · SYN-01' }),
    ).toBeTruthy()
    expect(screen.getByText('DEMO VISUAL · DATOS FICTICIOS')).toBeTruthy()

    fireEvent.click(screen.getByRole('button', { name: 'Cambiar a tema oscuro' }))
    expect(document.querySelector('.singular')?.classList.contains('theme-dark')).toBe(true)
  })
})
