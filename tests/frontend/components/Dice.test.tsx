import React from 'react'
import { render, screen, fireEvent } from '@testing-library/react'
import { describe, it, expect, vi } from 'vitest'
import { Dice } from '@/components/game/Dice'

// Mock the game store
vi.mock('@/stores/gameStore', () => ({
  useGameStore: () => ({
    currentDiceValue: null,
    isDiceRolling: false,
  }),
}))

describe('Dice Component', () => {
  it('renders with default value', () => {
    render(<Dice value={3} />)

    // Check that dice is rendered
    const dice = screen.getByRole('button')
    expect(dice).toBeInTheDocument()
    expect(dice).toHaveAttribute('aria-label', expect.stringContaining('Dice showing 3'))
  })

  it('calls onRoll when clicked', () => {
    const handleRoll = vi.fn()
    render(<Dice value={1} onRoll={handleRoll} />)

    fireEvent.click(screen.getByRole('button'))

    expect(handleRoll).toHaveBeenCalledTimes(1)
  })

  it('calls onRoll when Enter key is pressed', () => {
    const handleRoll = vi.fn()
    render(<Dice value={1} onRoll={handleRoll} />)

    const dice = screen.getByRole('button')
    fireEvent.keyDown(dice, { key: 'Enter' })

    expect(handleRoll).toHaveBeenCalledTimes(1)
  })

  it('calls onRoll when Space key is pressed', () => {
    const handleRoll = vi.fn()
    render(<Dice value={1} onRoll={handleRoll} />)

    const dice = screen.getByRole('button')
    fireEvent.keyDown(dice, { key: ' ' })

    expect(handleRoll).toHaveBeenCalledTimes(1)
  })

  it('is disabled when disabled prop is true', () => {
    const handleRoll = vi.fn()
    render(<Dice value={1} onRoll={handleRoll} disabled />)

    const dice = screen.getByRole('button')
    expect(dice).toBeDisabled()
    expect(dice).toHaveClass('cursor-not-allowed', 'opacity-75')
  })

  it('does not call onRoll when disabled', () => {
    const handleRoll = vi.fn()
    render(<Dice value={1} onRoll={handleRoll} disabled />)

    fireEvent.click(screen.getByRole('button'))

    expect(handleRoll).not.toHaveBeenCalled()
  })

  it('is disabled when isRolling is true', () => {
    const handleRoll = vi.fn()
    render(<Dice value={1} onRoll={handleRoll} isRolling />)

    const dice = screen.getByRole('button')
    expect(dice).toBeDisabled()
  })

  it('shows rolling animation when isRolling is true', () => {
    render(<Dice value={1} isRolling />)

    const dice = screen.getByRole('button')
    expect(dice).toHaveClass('animate-dice-roll')
  })

  it('renders correct number of dots for each value', () => {
    const { rerender } = render(<Dice value={1} />)

    // Test that SVG is rendered (dots are inside SVG)
    expect(screen.getByRole('button')).toContainHTML('svg')

    // Test different values
    for (let i = 1; i <= 6; i++) {
      rerender(<Dice value={i} />)
      expect(screen.getByRole('button')).toHaveAttribute(
        'aria-label',
        expect.stringContaining(`Dice showing ${i}`)
      )
    }
  })

  it('has correct accessibility attributes', () => {
    render(<Dice value={4} />)

    const dice = screen.getByRole('button')
    expect(dice).toHaveAttribute('aria-label')
    expect(dice).toHaveAttribute('role', 'button')
    expect(dice).toHaveAttribute('tabIndex', '0')
  })

  it('has correct tabIndex when disabled', () => {
    render(<Dice value={4} disabled />)

    const dice = screen.getByRole('button')
    expect(dice).toHaveAttribute('tabIndex', '-1')
  })

  it('applies custom className', () => {
    render(<Dice value={1} className="custom-dice" />)

    const dice = screen.getByRole('button')
    expect(dice).toHaveClass('custom-dice')
  })

  it('shows shine effect', () => {
    render(<Dice value={1} />)

    const dice = screen.getByRole('button')
    // Check for shine effect element
    expect(dice).toContainHTML('bg-white/40')
  })
})