import React from 'react'

interface PerformanceMetrics {
  fps: number
  loadTime: number
  renderTime: number
  memoryUsage: number | null
}

interface PerformanceConfig {
  enableFpsMonitoring?: boolean
  enableMemoryMonitoring?: boolean
  sampleInterval?: number
  onPerformanceIssue?: (metric: keyof PerformanceMetrics, value: number) => void
}

const DEFAULT_CONFIG: Required<PerformanceConfig> = {
  enableFpsMonitoring: true,
  enableMemoryMonitoring: true,
  sampleInterval: 1000,
  onPerformanceIssue: () => {},
}

export const usePerformance = (config: PerformanceConfig = {}): PerformanceMetrics => {
  const finalConfig = { ...DEFAULT_CONFIG, ...config }
  const [metrics, setMetrics] = React.useState<PerformanceMetrics>({
    fps: 60,
    loadTime: 0,
    renderTime: 0,
    memoryUsage: null,
  })

  const frameCount = React.useRef(0)
  const lastTime = React.useRef(performance.now())
  const animationFrameId = React.useRef<number>()

  // FPS Monitoring
  React.useEffect(() => {
    if (!finalConfig.enableFpsMonitoring) return

    const measureFPS = () => {
      frameCount.current++
      const now = performance.now()
      const delta = now - lastTime.current

      if (delta >= finalConfig.sampleInterval) {
        const fps = Math.round((frameCount.current * 1000) / delta)

        setMetrics(prev => ({ ...prev, fps }))

        // Alert on low FPS
        if (fps < 30) {
          finalConfig.onPerformanceIssue('fps', fps)
        }

        frameCount.current = 0
        lastTime.current = now
      }

      animationFrameId.current = requestAnimationFrame(measureFPS)
    }

    measureFPS()

    return () => {
      if (animationFrameId.current) {
        cancelAnimationFrame(animationFrameId.current)
      }
    }
  }, [finalConfig.enableFpsMonitoring, finalConfig.sampleInterval, finalConfig.onPerformanceIssue])

  // Memory Monitoring
  React.useEffect(() => {
    if (!finalConfig.enableMemoryMonitoring) return

    const measureMemory = () => {
      if ('memory' in performance) {
        const memory = (performance as any).memory
        const usedMemoryMB = Math.round(memory.usedJSHeapSize / 1024 / 1024)

        setMetrics(prev => ({ ...prev, memoryUsage: usedMemoryMB }))

        // Alert on high memory usage (>100MB)
        if (usedMemoryMB > 100) {
          finalConfig.onPerformanceIssue('memoryUsage', usedMemoryMB)
        }
      }
    }

    measureMemory()
    const interval = setInterval(measureMemory, finalConfig.sampleInterval * 5) // Check every 5 seconds

    return () => clearInterval(interval)
  }, [finalConfig.enableMemoryMonitoring, finalConfig.sampleInterval, finalConfig.onPerformanceIssue])

  // Load Time Measurement
  React.useEffect(() => {
    const measureLoadTime = () => {
      if (document.readyState === 'complete') {
        const loadTime = performance.timing.loadEventEnd - performance.timing.navigationStart
        setMetrics(prev => ({ ...prev, loadTime }))

        // Alert on slow load time (>3s)
        if (loadTime > 3000) {
          finalConfig.onPerformanceIssue('loadTime', loadTime)
        }
      } else {
        setTimeout(measureLoadTime, 100)
      }
    }

    measureLoadTime()
  }, [finalConfig.onPerformanceIssue])

  return metrics
}

// Hook for measuring render performance
export const useRenderPerformance = () => {
  const [renderTime, setRenderTime] = React.useState(0)
  const renderStartTime = React.useRef<number>()

  const startMeasurement = React.useCallback(() => {
    renderStartTime.current = performance.now()
  }, [])

  const endMeasurement = React.useCallback(() => {
    if (renderStartTime.current) {
      const duration = performance.now() - renderStartTime.current
      setRenderTime(duration)
      renderStartTime.current = undefined
    }
  }, [])

  React.useEffect(() => {
    startMeasurement()
    return endMeasurement
  })

  return { renderTime, startMeasurement, endMeasurement }
}

// Hook for performance budgets
interface PerformanceBudget {
  fps: number
  loadTime: number
  renderTime: number
  memoryUsage: number
}

const DEFAULT_BUDGET: PerformanceBudget = {
  fps: 30, // Minimum acceptable FPS
  loadTime: 3000, // Maximum load time in ms
  renderTime: 16, // Maximum render time in ms (60fps = 16.67ms per frame)
  memoryUsage: 100, // Maximum memory usage in MB
}

export const usePerformanceBudget = (budget: Partial<PerformanceBudget> = {}) => {
  const finalBudget = { ...DEFAULT_BUDGET, ...budget }
  const metrics = usePerformance({
    onPerformanceIssue: (metric, value) => {
      console.warn(`Performance budget exceeded for ${metric}: ${value}`)
    }
  })

  const budgetStatus = React.useMemo(() => {
    return {
      fps: metrics.fps >= finalBudget.fps,
      loadTime: metrics.loadTime <= finalBudget.loadTime,
      renderTime: metrics.renderTime <= finalBudget.renderTime,
      memoryUsage: metrics.memoryUsage === null || metrics.memoryUsage <= finalBudget.memoryUsage,
      overall:
        metrics.fps >= finalBudget.fps &&
        metrics.loadTime <= finalBudget.loadTime &&
        metrics.renderTime <= finalBudget.renderTime &&
        (metrics.memoryUsage === null || metrics.memoryUsage <= finalBudget.memoryUsage)
    }
  }, [metrics, finalBudget])

  return { metrics, budgetStatus, budget: finalBudget }
}

// Hook for adaptive quality based on performance
export const useAdaptiveQuality = () => {
  const { budgetStatus, metrics } = usePerformanceBudget()
  const [qualityLevel, setQualityLevel] = React.useState<'low' | 'medium' | 'high'>('high')

  React.useEffect(() => {
    if (!budgetStatus.overall) {
      // Performance issues - reduce quality
      if (metrics.fps < 20 || (metrics.memoryUsage && metrics.memoryUsage > 150)) {
        setQualityLevel('low')
      } else if (metrics.fps < 40 || (metrics.memoryUsage && metrics.memoryUsage > 100)) {
        setQualityLevel('medium')
      }
    } else {
      // Performance is good - can increase quality
      if (metrics.fps >= 55 && (!metrics.memoryUsage || metrics.memoryUsage < 50)) {
        setQualityLevel('high')
      } else if (metrics.fps >= 45) {
        setQualityLevel('medium')
      }
    }
  }, [budgetStatus.overall, metrics.fps, metrics.memoryUsage])

  const getQualitySettings = React.useCallback(() => {
    switch (qualityLevel) {
      case 'low':
        return {
          animationDuration: 0.3,
          particleCount: 10,
          shadowQuality: 'none',
          textureQuality: 'low',
        }
      case 'medium':
        return {
          animationDuration: 0.6,
          particleCount: 25,
          shadowQuality: 'medium',
          textureQuality: 'medium',
        }
      case 'high':
        return {
          animationDuration: 1.0,
          particleCount: 50,
          shadowQuality: 'high',
          textureQuality: 'high',
        }
    }
  }, [qualityLevel])

  return { qualityLevel, qualitySettings: getQualitySettings(), metrics }
}

// Hook for detecting performance capabilities
export const useDeviceCapabilities = () => {
  const [capabilities, setCapabilities] = React.useState({
    hardwareConcurrency: navigator.hardwareConcurrency || 1,
    memory: (navigator as any).deviceMemory || null,
    touchSupport: 'ontouchstart' in window,
    webGL: false,
    webGL2: false,
    isHighEnd: false,
    isMidRange: false,
    isLowEnd: false,
  })

  React.useEffect(() => {
    // Test WebGL support
    const canvas = document.createElement('canvas')
    const webGL = !!canvas.getContext('webgl')
    const webGL2 = !!canvas.getContext('webgl2')

    // Estimate device tier based on available information
    const cores = capabilities.hardwareConcurrency
    const memory = capabilities.memory

    let isHighEnd = false
    let isMidRange = false
    let isLowEnd = false

    if (cores >= 8 && (memory === null || memory >= 8)) {
      isHighEnd = true
    } else if (cores >= 4 && (memory === null || memory >= 4)) {
      isMidRange = true
    } else {
      isLowEnd = true
    }

    setCapabilities(prev => ({
      ...prev,
      webGL,
      webGL2,
      isHighEnd,
      isMidRange,
      isLowEnd,
    }))
  }, [capabilities.hardwareConcurrency, capabilities.memory])

  return capabilities
}

// Performance monitoring component
export const PerformanceMonitor: React.FC<{ enabled?: boolean }> = ({
  enabled = process.env.NODE_ENV === 'development'
}) => {
  const metrics = usePerformance()

  if (!enabled) return null

  return (
    <div className="fixed bottom-4 left-4 bg-black bg-opacity-75 text-white p-2 rounded text-xs font-mono z-50">
      <div>FPS: {metrics.fps}</div>
      <div>Load: {metrics.loadTime}ms</div>
      <div>Render: {metrics.renderTime.toFixed(1)}ms</div>
      {metrics.memoryUsage && <div>Memory: {metrics.memoryUsage}MB</div>}
    </div>
  )
}