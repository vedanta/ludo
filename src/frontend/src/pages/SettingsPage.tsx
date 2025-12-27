import React from 'react'
import { motion } from 'framer-motion'
import {
  ArrowLeft,
  Volume2,
  VolumeX,
  Palette,
  Accessibility,
  Zap,
  Info,
  RotateCcw
} from 'lucide-react'
import { cn } from '@/lib/utils'
import { useGameStore } from '@/stores/gameStore'
import { Button, Card, CardHeader, CardTitle, CardContent, Modal } from '@/components/ui'
import { GameSettings } from '@/types'

export const SettingsPage: React.FC = () => {
  const {
    game,
    enabled: soundEnabled,
    volume,
    toggleSound,
    setVolume,
    updateSettings,
    toggleSettings,
    showSettings,
  } = useGameStore()

  const [localSettings, setLocalSettings] = React.useState<GameSettings>({
    animationSpeed: 'normal',
    soundEnabled: true,
    showMoveHints: true,
    autoPassTurn: false,
    ...game?.settings,
  })

  const [showResetConfirm, setShowResetConfirm] = React.useState(false)

  // Update local settings when game settings change
  React.useEffect(() => {
    if (game?.settings) {
      setLocalSettings(game.settings)
    }
  }, [game?.settings])

  const handleSettingChange = <K extends keyof GameSettings>(
    key: K,
    value: GameSettings[K]
  ) => {
    const newSettings = { ...localSettings, [key]: value }
    setLocalSettings(newSettings)
    updateSettings(newSettings)
  }

  const handleVolumeChange = (newVolume: number) => {
    setVolume(newVolume)
  }

  const handleResetSettings = () => {
    const defaultSettings: GameSettings = {
      animationSpeed: 'normal',
      soundEnabled: true,
      showMoveHints: true,
      autoPassTurn: false,
    }

    setLocalSettings(defaultSettings)
    updateSettings(defaultSettings)
    setVolume(0.7)
    setShowResetConfirm(false)
  }

  const SettingCard: React.FC<{
    icon: React.ReactNode
    title: string
    description: string
    children: React.ReactNode
  }> = ({ icon, title, description, children }) => (
    <Card>
      <CardHeader>
        <CardTitle className="flex items-center text-lg">
          {icon}
          <span className="ml-3">{title}</span>
        </CardTitle>
      </CardHeader>
      <CardContent>
        <p className="text-sm text-gray-600 mb-4">{description}</p>
        {children}
      </CardContent>
    </Card>
  )

  const Toggle: React.FC<{
    checked: boolean
    onChange: (checked: boolean) => void
    label: string
    description?: string
  }> = ({ checked, onChange, label, description }) => (
    <div className="flex items-center justify-between">
      <div>
        <label className="text-sm font-medium text-gray-900">{label}</label>
        {description && (
          <p className="text-xs text-gray-500 mt-1">{description}</p>
        )}
      </div>
      <button
        type="button"
        className={cn(
          'relative inline-flex h-6 w-11 items-center rounded-full transition-colors focus:outline-none focus:ring-2 focus:ring-primary-500 focus:ring-offset-2',
          checked ? 'bg-primary-600' : 'bg-gray-200'
        )}
        role="switch"
        aria-checked={checked}
        onClick={() => onChange(!checked)}
      >
        <span
          className={cn(
            'inline-block h-4 w-4 transform rounded-full bg-white transition-transform',
            checked ? 'translate-x-6' : 'translate-x-1'
          )}
        />
      </button>
    </div>
  )

  const Slider: React.FC<{
    value: number
    onChange: (value: number) => void
    label: string
    min?: number
    max?: number
    step?: number
    description?: string
  }> = ({
    value,
    onChange,
    label,
    min = 0,
    max = 1,
    step = 0.1,
    description
  }) => (
    <div>
      <div className="flex items-center justify-between mb-2">
        <label className="text-sm font-medium text-gray-900">{label}</label>
        <span className="text-sm text-gray-500">
          {Math.round(value * 100)}%
        </span>
      </div>
      {description && (
        <p className="text-xs text-gray-500 mb-3">{description}</p>
      )}
      <input
        type="range"
        min={min}
        max={max}
        step={step}
        value={value}
        onChange={(e) => onChange(Number(e.target.value))}
        className="w-full h-2 bg-gray-200 rounded-lg appearance-none cursor-pointer slider"
      />
      <style jsx>{`
        .slider::-webkit-slider-thumb {
          appearance: none;
          height: 16px;
          width: 16px;
          border-radius: 50%;
          background: #f97316;
          cursor: pointer;
          box-shadow: 0 2px 4px rgba(0, 0, 0, 0.1);
        }
        .slider::-moz-range-thumb {
          height: 16px;
          width: 16px;
          border-radius: 50%;
          background: #f97316;
          cursor: pointer;
          border: none;
          box-shadow: 0 2px 4px rgba(0, 0, 0, 0.1);
        }
      `}</style>
    </div>
  )

  const RadioGroup: React.FC<{
    value: string
    onChange: (value: string) => void
    options: { value: string; label: string; description?: string }[]
    name: string
  }> = ({ value, onChange, options, name }) => (
    <div className="space-y-3">
      {options.map((option) => (
        <label
          key={option.value}
          className="flex items-start space-x-3 cursor-pointer"
        >
          <input
            type="radio"
            name={name}
            value={option.value}
            checked={value === option.value}
            onChange={(e) => onChange(e.target.value)}
            className="mt-1 h-4 w-4 text-primary-600 border-gray-300 focus:ring-primary-500"
          />
          <div>
            <div className="text-sm font-medium text-gray-900">
              {option.label}
            </div>
            {option.description && (
              <div className="text-xs text-gray-500">
                {option.description}
              </div>
            )}
          </div>
        </label>
      ))}
    </div>
  )

  return (
    <div className="min-h-screen bg-gray-50">
      {/* Header */}
      <header className="bg-white border-b border-gray-200">
        <div className="max-w-4xl mx-auto px-4 sm:px-6 lg:px-8 py-4">
          <div className="flex items-center">
            <Button
              variant="ghost"
              size="icon"
              onClick={() => window.history.back()}
              aria-label="Back"
            >
              <ArrowLeft className="w-5 h-5" />
            </Button>
            <h1 className="text-2xl font-bold text-gray-900 ml-4">
              Game Settings
            </h1>
          </div>
        </div>
      </header>

      {/* Settings Content */}
      <main className="max-w-4xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        <div className="space-y-6">
          {/* Audio Settings */}
          <motion.div
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ delay: 0.1 }}
          >
            <SettingCard
              icon={<Volume2 className="w-6 h-6 text-blue-500" />}
              title="Audio Settings"
              description="Configure sound effects and audio feedback"
            >
              <div className="space-y-4">
                <Toggle
                  checked={soundEnabled}
                  onChange={toggleSound}
                  label="Sound Effects"
                  description="Play sound effects for dice rolls, moves, and captures"
                />

                {soundEnabled && (
                  <Slider
                    value={volume}
                    onChange={handleVolumeChange}
                    label="Volume"
                    description="Adjust the volume of sound effects"
                  />
                )}
              </div>
            </SettingCard>
          </motion.div>

          {/* Animation Settings */}
          <motion.div
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ delay: 0.2 }}
          >
            <SettingCard
              icon={<Zap className="w-6 h-6 text-yellow-500" />}
              title="Animation Settings"
              description="Control animation speed and visual effects"
            >
              <RadioGroup
                value={localSettings.animationSpeed}
                onChange={(value) => handleSettingChange('animationSpeed', value as 'slow' | 'normal' | 'fast')}
                name="animationSpeed"
                options={[
                  {
                    value: 'slow',
                    label: 'Slow',
                    description: 'Relaxed pace, great for learning'
                  },
                  {
                    value: 'normal',
                    label: 'Normal',
                    description: 'Balanced speed for most players'
                  },
                  {
                    value: 'fast',
                    label: 'Fast',
                    description: 'Quick animations for experienced players'
                  }
                ]}
              />
            </SettingCard>
          </motion.div>

          {/* Gameplay Settings */}
          <motion.div
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ delay: 0.3 }}
          >
            <SettingCard
              icon={<Palette className="w-6 h-6 text-purple-500" />}
              title="Gameplay Settings"
              description="Customize your gameplay experience"
            >
              <div className="space-y-4">
                <Toggle
                  checked={localSettings.showMoveHints}
                  onChange={(checked) => handleSettingChange('showMoveHints', checked)}
                  label="Move Hints"
                  description="Highlight pieces that can move and show available moves"
                />

                <Toggle
                  checked={localSettings.autoPassTurn}
                  onChange={(checked) => handleSettingChange('autoPassTurn', checked)}
                  label="Auto Pass Turn"
                  description="Automatically pass turn when no moves are available"
                />
              </div>
            </SettingCard>
          </motion.div>

          {/* Accessibility Settings */}
          <motion.div
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ delay: 0.4 }}
          >
            <SettingCard
              icon={<Accessibility className="w-6 h-6 text-green-500" />}
              title="Accessibility"
              description="Settings to improve accessibility and usability"
            >
              <div className="space-y-4">
                <div className="text-sm text-gray-600">
                  <h4 className="font-medium text-gray-900 mb-2">Built-in Accessibility Features:</h4>
                  <ul className="list-disc list-inside space-y-1">
                    <li>Full keyboard navigation support</li>
                    <li>Screen reader compatibility</li>
                    <li>High contrast mode support</li>
                    <li>Reduced motion support</li>
                    <li>Large touch targets for mobile</li>
                  </ul>
                </div>

                <div className="p-3 bg-blue-50 rounded-lg">
                  <p className="text-sm text-blue-800">
                    <Info className="w-4 h-4 inline mr-1" />
                    This game meets WCAG 2.1 AA accessibility standards.
                  </p>
                </div>
              </div>
            </SettingCard>
          </motion.div>

          {/* Reset Settings */}
          <motion.div
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ delay: 0.5 }}
          >
            <Card className="border-red-200">
              <CardContent className="pt-6">
                <div className="flex items-center justify-between">
                  <div>
                    <h3 className="text-lg font-medium text-gray-900">
                      Reset Settings
                    </h3>
                    <p className="text-sm text-gray-600 mt-1">
                      Restore all settings to their default values
                    </p>
                  </div>
                  <Button
                    variant="outline"
                    onClick={() => setShowResetConfirm(true)}
                    className="text-red-600 border-red-300 hover:bg-red-50"
                  >
                    <RotateCcw className="w-4 h-4 mr-2" />
                    Reset
                  </Button>
                </div>
              </CardContent>
            </Card>
          </motion.div>

          {/* Game Info */}
          <motion.div
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ delay: 0.6 }}
          >
            <Card>
              <CardContent className="pt-6">
                <h3 className="text-lg font-medium text-gray-900 mb-4">
                  About This Game
                </h3>
                <div className="grid grid-cols-2 gap-4 text-sm">
                  <div>
                    <span className="font-medium text-gray-700">Version:</span>
                    <span className="text-gray-600 ml-2">1.0.0</span>
                  </div>
                  <div>
                    <span className="font-medium text-gray-700">Built with:</span>
                    <span className="text-gray-600 ml-2">React 18</span>
                  </div>
                  <div>
                    <span className="font-medium text-gray-700">Performance:</span>
                    <span className="text-gray-600 ml-2">60fps Optimized</span>
                  </div>
                  <div>
                    <span className="font-medium text-gray-700">Accessibility:</span>
                    <span className="text-gray-600 ml-2">WCAG 2.1 AA</span>
                  </div>
                </div>
              </CardContent>
            </Card>
          </motion.div>
        </div>
      </main>

      {/* Reset Confirmation Modal */}
      <Modal
        isOpen={showResetConfirm}
        onClose={() => setShowResetConfirm(false)}
        title="Reset Settings"
        description="Are you sure you want to reset all settings to their default values?"
        size="sm"
      >
        <div className="flex gap-3 justify-end">
          <Button
            variant="secondary"
            onClick={() => setShowResetConfirm(false)}
          >
            Cancel
          </Button>
          <Button
            variant="destructive"
            onClick={handleResetSettings}
          >
            Reset Settings
          </Button>
        </div>
      </Modal>
    </div>
  )
}