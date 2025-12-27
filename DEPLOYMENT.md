# Premium Ludo - Deployment Guide

Complete deployment guide for the Premium Ludo frontend application.

## Production Build

### Prerequisites

- Node.js 18+
- npm or yarn
- Modern browser with ES2020 support

### Environment Setup

1. **Create production environment file:**
```bash
cd src/frontend
cp .env.example .env.production
```

2. **Configure environment variables:**
```env
# Production API URL
VITE_API_URL=https://your-api-domain.com

# Environment
VITE_NODE_ENV=production

# Feature Flags
VITE_ENABLE_PERFORMANCE_MONITORING=true
VITE_ENABLE_OFFLINE_MODE=true
VITE_ENABLE_AUDIO=true

# Analytics (Optional)
VITE_GA_TRACKING_ID=G-XXXXXXXXXX
VITE_SENTRY_DSN=https://your-sentry-dsn
```

### Build Process

```bash
# Install dependencies
npm install

# Type check
npm run type-check

# Run tests
npm test

# Build for production
npm run build

# Preview build locally
npm run preview
```

## Deployment Platforms

### Vercel (Recommended)

**Automatic Deployment:**
1. Connect GitHub repository to Vercel
2. Configure environment variables in Vercel dashboard
3. Deploy automatically on push to main branch

**Manual Deployment:**
```bash
# Install Vercel CLI
npm i -g vercel

# Deploy
vercel --prod
```

**Configuration:**
- `vercel.json` already configured
- Includes SPA routing, caching, and security headers
- PWA manifest and service worker support

### Netlify

```bash
# Install Netlify CLI
npm i -g netlify-cli

# Build and deploy
npm run build
netlify deploy --prod --dir=dist
```

**Configuration:**
Create `netlify.toml`:
```toml
[build]
  publish = "dist"
  command = "npm run build"

[[redirects]]
  from = "/*"
  to = "/index.html"
  status = 200

[[headers]]
  for = "/sw.js"
  [headers.values]
    Cache-Control = "no-cache, no-store, must-revalidate"

[[headers]]
  for = "*.js"
  [headers.values]
    Cache-Control = "public, max-age=31536000, immutable"
```

### Cloudflare Pages

1. Connect GitHub repository
2. Configure build settings:
   - Build command: `npm run build`
   - Build output directory: `dist`
   - Node.js version: 18

### AWS S3 + CloudFront

```bash
# Build
npm run build

# Upload to S3
aws s3 sync dist/ s3://your-bucket-name --delete

# Invalidate CloudFront
aws cloudfront create-invalidation --distribution-id YOUR_DISTRIBUTION_ID --paths "/*"
```

## Performance Optimization

### Bundle Analysis

```bash
# Analyze bundle size
npm run build
npx vite-bundle-analyzer dist
```

### Optimization Checklist

- [x] **Code Splitting**: Automatic with Vite
- [x] **Asset Optimization**: Images, fonts, icons optimized
- [x] **Caching Strategy**: Long-term caching for static assets
- [x] **Compression**: Gzip/Brotli enabled
- [x] **Tree Shaking**: Unused code removed
- [x] **Critical CSS**: Above-fold styles inlined
- [x] **Service Worker**: Offline support and caching
- [x] **HTTP/2 Push**: Resource hints and preloading

### Performance Targets

- **First Contentful Paint**: < 1.5s
- **Largest Contentful Paint**: < 2.5s
- **First Input Delay**: < 100ms
- **Cumulative Layout Shift**: < 0.1
- **Time to Interactive**: < 3.0s

## PWA Configuration

### Manifest Features

- **Installable**: Add to home screen
- **Offline Capable**: Service worker caching
- **App-like**: Standalone display mode
- **Fast**: Optimized loading and navigation

### Service Worker

- **Cache Strategy**: Network-first for API, cache-first for assets
- **Offline Fallback**: Custom offline page
- **Background Sync**: Sync data when back online
- **Update Notifications**: Prompt users for app updates

### Icon Requirements

Generate icons for all platforms:
```bash
# Using PWA Asset Generator
npx pwa-asset-generator logo.svg public/icons --index=false --manifest=false
```

Required sizes:
- 72x72, 96x96, 128x128, 144x144, 152x152, 192x192, 384x384, 512x512

## Security Configuration

### Content Security Policy

```html
<meta http-equiv="Content-Security-Policy" content="
  default-src 'self';
  script-src 'self' 'unsafe-eval';
  style-src 'self' 'unsafe-inline' https://fonts.googleapis.com;
  font-src 'self' https://fonts.gstatic.com;
  img-src 'self' data: blob:;
  connect-src 'self' https://your-api-domain.com;
  media-src 'self';
  object-src 'none';
  base-uri 'self';
  frame-ancestors 'none';
">
```

### Security Headers

```json
{
  "X-Content-Type-Options": "nosniff",
  "X-Frame-Options": "DENY",
  "X-XSS-Protection": "1; mode=block",
  "Referrer-Policy": "strict-origin-when-cross-origin",
  "Permissions-Policy": "camera=(), microphone=(), geolocation=()"
}
```

## Monitoring & Analytics

### Performance Monitoring

```javascript
// Initialize performance monitoring
import { PerformanceMonitor } from '@/hooks/usePerformance'

// Track Core Web Vitals
import { getCLS, getFID, getFCP, getLCP, getTTFB } from 'web-vitals'

getCLS(console.log)
getFID(console.log)
getFCP(console.log)
getLCP(console.log)
getTTFB(console.log)
```

### Error Tracking

```bash
# Install Sentry
npm install @sentry/react @sentry/tracing

# Configure in main.tsx
import * as Sentry from "@sentry/react"

Sentry.init({
  dsn: "YOUR_SENTRY_DSN",
  integrations: [new Sentry.BrowserTracing()],
  tracesSampleRate: 0.1,
})
```

### Analytics

```bash
# Google Analytics 4
npm install gtag

# Configure in App.tsx
import { gtag } from 'ga-gtag'

gtag('config', 'GA_TRACKING_ID', {
  page_title: 'Premium Ludo',
  page_location: window.location.href
})
```

## Testing in Production

### Pre-deployment Checklist

- [ ] **Build succeeds** without errors
- [ ] **All tests pass** (unit, integration, e2e)
- [ ] **Performance audit** scores 90+
- [ ] **Accessibility audit** scores 90+
- [ ] **PWA audit** meets all requirements
- [ ] **Security headers** configured
- [ ] **Error tracking** configured
- [ ] **Analytics** configured

### Production Testing

```bash
# Lighthouse CI
npm install -g @lhci/cli
lhci autorun --config=lighthouserc.json

# Performance testing
npm run build
npx serve -s dist
# Test with Chrome DevTools Performance tab

# Accessibility testing
npm install -g @axe-core/cli
axe-core http://localhost:5000
```

### Load Testing

```bash
# Artillery.io
npm install -g artillery
artillery run load-test.yml

# Or K6
k6 run load-test.js
```

## Maintenance

### Updates

```bash
# Check for dependency updates
npm outdated

# Update dependencies
npm update

# Security audit
npm audit

# Fix vulnerabilities
npm audit fix
```

### Monitoring

- **Uptime**: Monitor with UptimeRobot or similar
- **Performance**: Real User Monitoring (RUM)
- **Errors**: Sentry error tracking
- **Analytics**: User behavior and conversion tracking

### Backup Strategy

- **Code**: Git repository (GitHub/GitLab)
- **Deployments**: Tagged releases
- **Configuration**: Environment variables documented
- **Assets**: CDN with versioning

## Troubleshooting

### Common Issues

**Build Failures:**
```bash
# Clear cache
rm -rf node_modules package-lock.json
npm install

# TypeScript errors
npm run type-check
```

**Performance Issues:**
```bash
# Analyze bundle
npm run build
npx vite-bundle-analyzer dist

# Check service worker
Chrome DevTools → Application → Service Workers
```

**PWA Installation Issues:**
```bash
# Validate manifest
Chrome DevTools → Application → Manifest

# Check service worker
Chrome DevTools → Application → Service Workers

# Test offline functionality
Chrome DevTools → Network → Offline
```

### Support

- **Documentation**: Check component README files
- **Issues**: Create GitHub issue with reproduction steps
- **Performance**: Use Chrome DevTools and Lighthouse
- **Accessibility**: Use axe-core and screen readers

---

## Quick Deploy Commands

### Vercel
```bash
npm run build && vercel --prod
```

### Netlify
```bash
npm run build && netlify deploy --prod --dir=dist
```

### AWS S3
```bash
npm run build && aws s3 sync dist/ s3://bucket-name --delete
```

### Docker
```bash
docker build -t premium-ludo-frontend .
docker run -p 80:80 premium-ludo-frontend
```

The Premium Ludo frontend is now ready for production deployment with enterprise-grade performance, security, and monitoring capabilities.