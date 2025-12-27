// Service Worker for Premium Ludo
// Provides offline functionality and caching

const CACHE_NAME = 'premium-ludo-v1'
const STATIC_CACHE = 'premium-ludo-static-v1'
const DYNAMIC_CACHE = 'premium-ludo-dynamic-v1'

// Files to cache immediately
const STATIC_ASSETS = [
  '/',
  '/static/js/bundle.js',
  '/static/css/main.css',
  '/manifest.json',
  '/icons/icon-192.png',
  '/icons/icon-512.png',
  // Add other critical assets
]

// API endpoints to cache
const API_ENDPOINTS = [
  '/api/v1/health',
]

// Install event - cache static assets
self.addEventListener('install', (event) => {
  console.log('Service Worker: Installing...')

  event.waitUntil(
    caches.open(STATIC_CACHE)
      .then((cache) => {
        console.log('Service Worker: Caching static assets')
        return cache.addAll(STATIC_ASSETS)
      })
      .then(() => {
        console.log('Service Worker: Installation complete')
        return self.skipWaiting()
      })
      .catch((error) => {
        console.error('Service Worker: Installation failed', error)
      })
  )
})

// Activate event - clean up old caches
self.addEventListener('activate', (event) => {
  console.log('Service Worker: Activating...')

  event.waitUntil(
    caches.keys()
      .then((cacheNames) => {
        return Promise.all(
          cacheNames.map((cacheName) => {
            if (cacheName !== STATIC_CACHE && cacheName !== DYNAMIC_CACHE) {
              console.log('Service Worker: Deleting old cache', cacheName)
              return caches.delete(cacheName)
            }
          })
        )
      })
      .then(() => {
        console.log('Service Worker: Activation complete')
        return self.clients.claim()
      })
  )
})

// Fetch event - serve from cache with network fallback
self.addEventListener('fetch', (event) => {
  const { request } = event
  const url = new URL(request.url)

  // Skip non-GET requests
  if (request.method !== 'GET') {
    return
  }

  // Skip chrome-extension requests
  if (url.protocol === 'chrome-extension:') {
    return
  }

  // Handle different types of requests
  if (isStaticAsset(request)) {
    // Static assets: cache first, then network
    event.respondWith(cacheFirst(request, STATIC_CACHE))
  } else if (isAPIRequest(request)) {
    // API requests: network first, then cache
    event.respondWith(networkFirst(request, DYNAMIC_CACHE))
  } else {
    // Other requests: network first with fallback
    event.respondWith(networkFirstWithFallback(request))
  }
})

// Cache first strategy (for static assets)
async function cacheFirst(request, cacheName) {
  try {
    const cachedResponse = await caches.match(request)
    if (cachedResponse) {
      console.log('Service Worker: Serving from cache', request.url)
      return cachedResponse
    }

    console.log('Service Worker: Fetching from network', request.url)
    const networkResponse = await fetch(request)

    if (networkResponse.ok) {
      const cache = await caches.open(cacheName)
      cache.put(request, networkResponse.clone())
    }

    return networkResponse
  } catch (error) {
    console.error('Service Worker: Cache first failed', error)

    // Return offline fallback for HTML pages
    if (request.destination === 'document') {
      return caches.match('/offline.html')
    }

    throw error
  }
}

// Network first strategy (for API requests)
async function networkFirst(request, cacheName) {
  try {
    console.log('Service Worker: Fetching from network (API)', request.url)
    const networkResponse = await fetch(request)

    if (networkResponse.ok) {
      const cache = await caches.open(cacheName)
      cache.put(request, networkResponse.clone())
    }

    return networkResponse
  } catch (error) {
    console.log('Service Worker: Network failed, trying cache', request.url)
    const cachedResponse = await caches.match(request)

    if (cachedResponse) {
      return cachedResponse
    }

    console.error('Service Worker: Network first failed', error)
    throw error
  }
}

// Network first with offline fallback
async function networkFirstWithFallback(request) {
  try {
    const networkResponse = await fetch(request)

    // Cache successful responses
    if (networkResponse.ok) {
      const cache = await caches.open(DYNAMIC_CACHE)
      cache.put(request, networkResponse.clone())
    }

    return networkResponse
  } catch (error) {
    console.log('Service Worker: Network failed, trying cache', request.url)
    const cachedResponse = await caches.match(request)

    if (cachedResponse) {
      return cachedResponse
    }

    // Return offline page for navigation requests
    if (request.destination === 'document') {
      return caches.match('/offline.html') || new Response(
        'Offline - Premium Ludo is not available right now',
        {
          status: 200,
          statusText: 'OK',
          headers: { 'Content-Type': 'text/html' }
        }
      )
    }

    throw error
  }
}

// Helper functions
function isStaticAsset(request) {
  const url = new URL(request.url)
  const pathname = url.pathname

  return (
    pathname.startsWith('/static/') ||
    pathname.startsWith('/icons/') ||
    pathname.startsWith('/screenshots/') ||
    pathname === '/manifest.json' ||
    pathname === '/favicon.ico' ||
    pathname === '/favicon.svg' ||
    pathname.match(/\.(js|css|png|jpg|jpeg|gif|svg|ico|woff|woff2|ttf|eot)$/)
  )
}

function isAPIRequest(request) {
  const url = new URL(request.url)
  return url.pathname.startsWith('/api/')
}

// Background sync for offline actions
self.addEventListener('sync', (event) => {
  console.log('Service Worker: Background sync', event.tag)

  if (event.tag === 'background-game-sync') {
    event.waitUntil(syncGameData())
  }
})

async function syncGameData() {
  try {
    // Sync any queued game data when back online
    const queuedData = await getQueuedData()

    if (queuedData.length > 0) {
      console.log('Service Worker: Syncing queued game data', queuedData.length)

      for (const data of queuedData) {
        await fetch(data.url, {
          method: data.method,
          headers: data.headers,
          body: data.body,
        })
      }

      await clearQueuedData()
      console.log('Service Worker: Game data sync complete')
    }
  } catch (error) {
    console.error('Service Worker: Background sync failed', error)
  }
}

// IndexedDB helpers for background sync
async function getQueuedData() {
  // Implementation would use IndexedDB to store queued requests
  // For now, return empty array
  return []
}

async function clearQueuedData() {
  // Implementation would clear IndexedDB queue
}

// Push notifications (future enhancement)
self.addEventListener('push', (event) => {
  console.log('Service Worker: Push notification received')

  const options = {
    body: event.data ? event.data.text() : 'New game invitation!',
    icon: '/icons/icon-192.png',
    badge: '/icons/icon-96.png',
    tag: 'ludo-notification',
    renotify: true,
    actions: [
      {
        action: 'open',
        title: 'Open Game',
        icon: '/icons/action-open.png'
      },
      {
        action: 'dismiss',
        title: 'Dismiss',
        icon: '/icons/action-dismiss.png'
      }
    ]
  }

  event.waitUntil(
    self.registration.showNotification('Premium Ludo', options)
  )
})

// Notification click handling
self.addEventListener('notificationclick', (event) => {
  console.log('Service Worker: Notification clicked', event.action)

  event.notification.close()

  if (event.action === 'open') {
    event.waitUntil(
      clients.openWindow('/game')
    )
  }
})

// Message handling from main thread
self.addEventListener('message', (event) => {
  console.log('Service Worker: Message received', event.data)

  if (event.data && event.data.type) {
    switch (event.data.type) {
      case 'SKIP_WAITING':
        self.skipWaiting()
        break

      case 'CACHE_GAME_STATE':
        cacheGameState(event.data.gameState)
        break

      case 'CLEAR_CACHE':
        clearAllCaches()
        break

      default:
        console.log('Service Worker: Unknown message type', event.data.type)
    }
  }
})

// Cache game state for offline play
async function cacheGameState(gameState) {
  try {
    const cache = await caches.open(DYNAMIC_CACHE)
    const response = new Response(JSON.stringify(gameState), {
      headers: { 'Content-Type': 'application/json' }
    })
    await cache.put('/api/game-state', response)
    console.log('Service Worker: Game state cached')
  } catch (error) {
    console.error('Service Worker: Failed to cache game state', error)
  }
}

// Clear all caches
async function clearAllCaches() {
  try {
    const cacheNames = await caches.keys()
    await Promise.all(cacheNames.map(name => caches.delete(name)))
    console.log('Service Worker: All caches cleared')
  } catch (error) {
    console.error('Service Worker: Failed to clear caches', error)
  }
}

console.log('Service Worker: Script loaded')