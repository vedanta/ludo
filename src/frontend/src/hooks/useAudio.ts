import React from 'react'
import * as Tone from 'tone'
import { useGameStore } from '@/stores/gameStore'
import { getAnimationDuration } from '@/lib/utils'

interface AudioConfig {
  enabled: boolean
  volume: number
}

interface SoundEffects {
  diceRoll: () => void
  pieceMove: () => void
  pieceCapture: () => void
  victory: () => void
  turnStart: () => void
  buttonClick: () => void
}

export const useAudio = (): SoundEffects & AudioConfig => {
  const { enabled: soundEnabled, volume } = useGameStore()
  const [isInitialized, setIsInitialized] = React.useState(false)

  // Initialize Tone.js on first user interaction
  React.useEffect(() => {
    const initializeAudio = async () => {
      if (soundEnabled && !isInitialized) {
        try {
          await Tone.start()
          setIsInitialized(true)
          console.log('Audio initialized')
        } catch (error) {
          console.warn('Failed to initialize audio:', error)
        }
      }
    }

    // Initialize on user interaction
    const handleUserInteraction = () => {
      initializeAudio()
      document.removeEventListener('click', handleUserInteraction)
      document.removeEventListener('touchstart', handleUserInteraction)
      document.removeEventListener('keydown', handleUserInteraction)
    }

    document.addEventListener('click', handleUserInteraction)
    document.addEventListener('touchstart', handleUserInteraction)
    document.addEventListener('keydown', handleUserInteraction)

    return () => {
      document.removeEventListener('click', handleUserInteraction)
      document.removeEventListener('touchstart', handleUserInteraction)
      document.removeEventListener('keydown', handleUserInteraction)
    }
  }, [soundEnabled, isInitialized])

  // Create sound effect functions
  const createSoundEffect = React.useCallback((
    generator: () => void,
    duration: number = 200
  ) => {
    return () => {
      if (!soundEnabled || !isInitialized) return

      try {
        generator()
      } catch (error) {
        console.warn('Sound effect failed:', error)
      }
    }
  }, [soundEnabled, isInitialized])

  const soundEffects: SoundEffects = {
    diceRoll: createSoundEffect(() => {
      // Dice roll sound - percussive with pitch variation
      const synth = new Tone.MembraneSynth().toDestination()
      const now = Tone.now()

      // Multiple quick hits to simulate dice rolling
      const pitches = ['C3', 'D3', 'E3', 'F3', 'G3']
      pitches.forEach((pitch, index) => {
        synth.triggerAttackRelease(pitch, '32n', now + index * 0.05, volume * 0.3)
      })

      // Final impact
      synth.triggerAttackRelease('C2', '16n', now + 0.3, volume * 0.5)

      // Cleanup
      setTimeout(() => synth.dispose(), 1000)
    }, 800),

    pieceMove: createSoundEffect(() => {
      // Piece move - gentle wooden tap
      const synth = new Tone.Synth({
        oscillator: { type: 'triangle' },
        envelope: { attack: 0.01, decay: 0.1, sustain: 0, release: 0.1 }
      }).toDestination()

      synth.triggerAttackRelease('G4', '16n', Tone.now(), volume * 0.2)

      setTimeout(() => synth.dispose(), 300)
    }, 200),

    pieceCapture: createSoundEffect(() => {
      // Piece capture - satisfying pop
      const synth = new Tone.Synth({
        oscillator: { type: 'square' },
        envelope: { attack: 0.01, decay: 0.3, sustain: 0, release: 0.1 }
      }).toDestination()

      // Quick rising pitch
      synth.triggerAttackRelease('A4', '8n', Tone.now(), volume * 0.4)
      synth.triggerAttackRelease('D5', '16n', Tone.now() + 0.1, volume * 0.3)

      setTimeout(() => synth.dispose(), 500)
    }, 400),

    victory: createSoundEffect(() => {
      // Victory fanfare - triumphant chord progression
      const synth = new Tone.PolySynth().toDestination()
      const now = Tone.now()

      // Major chord progression
      const chords = [
        ['C4', 'E4', 'G4'],
        ['F4', 'A4', 'C5'],
        ['G4', 'B4', 'D5'],
        ['C5', 'E5', 'G5']
      ]

      chords.forEach((chord, index) => {
        synth.triggerAttackRelease(chord, '4n', now + index * 0.3, volume * 0.6)
      })

      setTimeout(() => synth.dispose(), 2000)
    }, 1500),

    turnStart: createSoundEffect(() => {
      // Turn start - gentle notification
      const synth = new Tone.Synth({
        oscillator: { type: 'sine' },
        envelope: { attack: 0.1, decay: 0.2, sustain: 0.3, release: 0.5 }
      }).toDestination()

      synth.triggerAttackRelease('E5', '4n', Tone.now(), volume * 0.15)

      setTimeout(() => synth.dispose(), 800)
    }, 600),

    buttonClick: createSoundEffect(() => {
      // Button click - subtle feedback
      const synth = new Tone.Synth({
        oscillator: { type: 'sine' },
        envelope: { attack: 0.001, decay: 0.05, sustain: 0, release: 0.05 }
      }).toDestination()

      synth.triggerAttackRelease('C5', '32n', Tone.now(), volume * 0.1)

      setTimeout(() => synth.dispose(), 200)
    }, 100),
  }

  return {
    ...soundEffects,
    enabled: soundEnabled,
    volume,
  }
}

// Hook for playing contextual audio based on game events
export const useGameAudio = () => {
  const audio = useAudio()
  const {
    currentDiceValue,
    lastMove,
    winner,
    getCurrentPlayer,
  } = useGameStore()

  const prevDiceValue = React.useRef<number | null>(null)
  const prevMoveId = React.useRef<string | null>(null)
  const prevWinner = React.useRef<string | null>(null)
  const prevCurrentPlayer = React.useRef<string | null>(null)

  // Play dice roll sound when dice value changes
  React.useEffect(() => {
    if (currentDiceValue && currentDiceValue !== prevDiceValue.current) {
      audio.diceRoll()
      prevDiceValue.current = currentDiceValue
    }
  }, [currentDiceValue, audio])

  // Play move sound when a move is made
  React.useEffect(() => {
    if (lastMove && lastMove.id !== prevMoveId.current) {
      if (lastMove.capturedPieceId) {
        audio.pieceCapture()
      } else {
        audio.pieceMove()
      }
      prevMoveId.current = lastMove.id
    }
  }, [lastMove, audio])

  // Play victory sound when game is won
  React.useEffect(() => {
    if (winner && winner.id.toString() !== prevWinner.current) {
      audio.victory()
      prevWinner.current = winner.id.toString()
    }
  }, [winner, audio])

  // Play turn start sound when turn changes
  React.useEffect(() => {
    const currentPlayer = getCurrentPlayer()
    if (currentPlayer && currentPlayer.id.toString() !== prevCurrentPlayer.current) {
      // Don't play on first load
      if (prevCurrentPlayer.current !== null) {
        audio.turnStart()
      }
      prevCurrentPlayer.current = currentPlayer.id.toString()
    }
  }, [getCurrentPlayer, audio])

  return audio
}

// Custom hook for button sound effects
export const useButtonAudio = () => {
  const { buttonClick } = useAudio()

  const withSoundEffect = React.useCallback((callback?: () => void) => {
    return () => {
      buttonClick()
      callback?.()
    }
  }, [buttonClick])

  return { withSoundEffect }
}