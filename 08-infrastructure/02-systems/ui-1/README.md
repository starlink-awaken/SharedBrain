---
Type: Document
Status: ACTIVE
Version: 1.0
Owner: '@System'
Created: 2026-02-20
Layer: L4
---

# SharedBrain Dashboard

> 🔭 Real-time observability dashboard for SharedBrain system

## Quick Start

### Frontend

```bash
cd web
npm install
npm run dev
# Open http://localhost:3000
```

### Backend

```bash
cd api
pip3 install -r requirements.txt
python3 dashboard_api.py
# API available at http://localhost:8000
```

## Features

- **Phase 1**: Basic framework ✅
  - Health Score Card
  - Component Status Cards
  - Chart Components (Line, Bar, Pie)

- **Phase 2**: Coherence Graph Visualization ✅
  - React Flow based node-edge graph
  - Interactive zoom, pan, drag
  - Maturity-based color coding

- **Phase 3**: Backend API ✅
  - FastAPI REST endpoints
  - SQLite data integration
  - JSON matrix data support

- **Phase 4**: Real-time Data (Coming Soon)
  - WebSocket support
  - Auto-refresh
  - Alert notifications

## API Endpoints

| Endpoint | Description |
|----------|-------------|
| `GET /api/dashboard` | Comprehensive dashboard metrics |
| `GET /api/matrix` | Matrix data for visualization |
| `GET /api/health` | Health check |

## Documentation

See [DASHBOARD_IMPLEMENTATION_REPORT.md](./dashboard-implementation-report.md) for full details.

## Tech Stack

**Frontend:**
- Next.js 14 + TypeScript
- React Flow (Graph visualization)
- Recharts (Charts)
- Tailwind CSS + shadcn/ui

**Backend:**
- FastAPI (Python)
- SQLite (Event log)
- JSON (Matrix data)

## Project Structure

```
ui-1/
├── web/                    # Next.js frontend
│   ├── src/
│   │   ├── app/           # Next.js App Router
│   │   ├── components/    # React components
│   │   └── lib/           # Utilities & API client
│   └── package.json
│
└── api/                    # FastAPI backend
    ├── dashboard_api.py   # Main API endpoints
    └── requirements.txt   # Python dependencies
```

## License

Internal use only - SharedBrain Project
