# Ludo Premium

A digital Ludo board game with a React/TypeScript frontend and FastAPI/Python backend. Features PWA support, offline capability, and accessibility compliance.

## Tech Stack

| Layer | Technology |
|-------|------------|
| Frontend | React 18, TypeScript, Vite, Tailwind CSS, Zustand, Framer Motion |
| Backend | FastAPI, Python 3.11+, Pydantic, SQLAlchemy |
| Database | PostgreSQL (via asyncpg), Redis (caching) |
| Infrastructure | Docker, GitHub Actions, Terraform (AWS) |

## Development Setup

### Prerequisites

- Node.js >= 20.0.0
- Python >= 3.11
- Docker >= 24.0.0

### Quick Start (Docker)

```bash
docker-compose up
# Frontend: http://localhost:3000
# Backend: http://localhost:8000
```

### Manual Setup

**Frontend:**
```bash
cd src/frontend
npm install
npm run dev
```

**Backend:**
```bash
cd src/backend
pip install -r requirements.txt
uvicorn main:app --reload
```

## Commands

### Frontend (src/frontend/)

| Command | Description |
|---------|-------------|
| `npm run dev` | Start development server |
| `npm run build` | Production build |
| `npm test` | Run unit tests (Vitest) |
| `npm run test:coverage` | Tests with coverage |
| `npm run lint` | ESLint check |
| `npm run lint:fix` | ESLint auto-fix |
| `npm run type-check` | TypeScript check |
| `npm run format` | Prettier format |

### Backend (src/backend/)

| Command | Description |
|---------|-------------|
| `pytest` | Run all tests |
| `pytest tests/backend/test_api_games.py` | Run specific test file |
| `pytest --cov=src/backend` | Tests with coverage |
| `black .` | Format code |
| `ruff check .` | Lint code |
| `ruff --fix .` | Lint and auto-fix |

## Project Structure

```
ludo/
├── src/
│   ├── frontend/           # React application
│   │   └── src/
│   │       ├── components/ # UI components (game/, ui/, layout/, pwa/)
│   │       ├── pages/      # Page components (Home, Game, Settings)
│   │       ├── stores/     # Zustand state management
│   │       ├── hooks/      # Custom React hooks
│   │       ├── lib/        # Utilities (api, storage)
│   │       └── types/      # TypeScript types
│   └── backend/            # FastAPI application
│       ├── api/routes/     # API endpoints (auth, games, users)
│       ├── models/         # Data models
│       ├── schemas/        # Pydantic schemas
│       ├── services/       # Business logic
│       ├── middleware/     # Auth, rate limiting
│       └── utils/          # Utilities
├── tests/
│   ├── frontend/           # Frontend tests
│   ├── backend/            # Backend tests
│   └── database/           # Database tests
├── docs/
│   ├── architecture/       # Technical architecture docs
│   └── guides/             # Developer, API, deployment guides
├── infra/terraform/        # AWS infrastructure
├── scripts/                # Deployment scripts
├── security/               # Security reports and compliance
└── .github/workflows/      # CI/CD pipelines
```

## Documentation

- [Developer Guide](docs/guides/DEVELOPER_GUIDE.md)
- [API Reference](docs/guides/API_REFERENCE.md)
- [Deployment Guide](docs/guides/DEPLOYMENT_GUIDE.md)
- [User Guide](docs/guides/USER_GUIDE.md)
- [Technical Architecture](docs/architecture/TECHNICAL_ARCHITECTURE.md)

## Docker

```bash
# Development (with hot reload)
docker-compose up

# Development with admin tools (Adminer, Redis Commander)
docker-compose --profile dev-tools up

# Production
docker-compose -f docker-compose.prod.yml up
```

## Infrastructure

Terraform configuration for AWS deployment is in `infra/terraform/`:

```bash
cd infra/terraform
terraform init
terraform plan -var-file=environments/production.tfvars
terraform apply
```

## CI/CD

GitHub Actions workflows in `.github/workflows/`:

- `ci.yml` - Build, test, lint, security scanning
- `deploy-staging.yml` - Staging deployment
- `deploy-production.yml` - Production deployment
- `rollback.yml` - Rollback procedures

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md) for development guidelines.

## License

MIT License - see [LICENSE](LICENSE) for details.
