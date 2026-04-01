---
Type: Organ
Status: ACTIVE
Version: 1.0.0
Owner: '@Sisyphus'
Layer: L3
Constraint: '[!!] AUTO_ADDED_METADATA'
Summary: 'Auto-generated metadata for README.md'
Tags:
- auto-metadata
Authority: organs/D-Gateway/AGENTS.md
---

# NKS Call Graph Visualizer

Interactive web-based visualization for B-OS NKS (Neural Knowledge System) call graphs.

## Features

- 🔍 **Interactive Graph Visualization**: Force-directed graph using D3.js
- 🔎 **Search**: Find entities by name or file
- 📊 **Entity Details**: View detailed information on click
- 🎯 **Zoom & Pan**: Navigate large graphs with ease
- 🖼️ **Export**: Save as PNG or SVG
- ⌨️ **Keyboard Shortcuts**: Quick navigation

## Quick Start

### Option 1: Serve via D-Gateway

The visualizer is served as static files through D-Gateway:

```bash
# Start D-Gateway (includes visualizer static files)
python -m organs.D-Gateway.organs.api_server

# Access at
open http://localhost:7421/nks_visualizer/
```

### Option 2: Direct File Access

Open `index.html` directly in a browser (mock data will be used):

```bash
# Using Python simple server
cd organs/D-Gateway/web/nks_visualizer
python -m http.server 8080

# Access at
open http://localhost:8080
```

## Usage

### Basic Navigation

| Action | Method |
|--------|--------|
| Pan | Drag on empty area |
| Zoom | Mouse wheel or +/- buttons |
| Select Node | Click on node |
| Expand Node | Double-click node |
| Context Menu | Right-click on node |
| Reset View | Click ⟲ button or press `R` |

### Search

1. Type entity name in search box
2. Press Enter or click Search
3. Click result to load its call graph

### Keyboard Shortcuts

| Key | Action |
|-----|--------|
| `+` / `=` | Zoom in |
| `-` / `_` | Zoom out |
| `0` / `R` | Reset view |
| `F` | Focus search box |
| `Esc` | Close panels |
| `Ctrl+S` | Export PNG |

### Entity Types

| Color | Type | Description |
|-------|------|-------------|
| 🔵 Blue | Function | Regular functions |
| 🟢 Green | Class | Class definitions |
| 🟣 Purple | Method | Class methods |
| 🟠 Orange | Entry Point | Application entry points |

## API Endpoints

The visualizer expects these API endpoints:

### `GET /api/nks/health`
Health check endpoint.

**Response:**
```json
{"status": "ok"}
```

### `POST /api/nks/call_graph`
Get call graph for a function.

**Request:**
```json
{
  "function_name": "process_request",
  "depth": 2,
  "direction": "both"
}
```

**Response:**
```json
{
  "nodes": [
    {"id": "main", "name": "main", "type": "entry", "file": "app.py", "line": 10},
    {"id": "process_request", "name": "process_request", "type": "function", "file": "api.py", "line": 25}
  ],
  "links": [
    {"source": "main", "target": "process_request", "calls": 1}
  ]
}
```

### `GET /api/nks/search`
Search for entities.

**Query Parameters:**
- `q`: Search query
- `type`: Entity type filter (optional)
- `limit`: Max results (default: 20)

**Response:**
```json
[
  {"id": "process_request", "name": "process_request", "type": "function", "file": "api.py"}
]
```

### `GET /api/nks/entity/:id`
Get entity details.

**Response:**
```json
{
  "id": "process_request",
  "name": "process_request",
  "type": "function",
  "file": "api/handlers.py",
  "line": 25,
  "signature": "def process_request(request: Request) -> Response:",
  "docstring": "Process an incoming request.",
  "callers": ["main", "handle_api"],
  "callees": ["validate_input", "query_db"]
}
```

### `GET /api/nks/entity/:id/source`
Get entity source code.

**Response:**
```json
{
  "source": "def process_request(request):\n    ..."
}
```

## File Structure

```
nks_visualizer/
├── index.html          # Main page
├── css/
│   └── style.css      # Styles (dark theme)
├── js/
│   ├── api.js         # NKS API client
│   ├── graph.js       # D3.js graph visualization
│   └── app.js         # Main application logic
└── README.md          # This file
```

## Development

### Adding New Features

1. **Graph Features**: Modify `js/graph.js`
   - Add new D3.js behaviors
   - Customize node/link rendering
   - Add animation effects

2. **API Integration**: Modify `js/api.js`
   - Add new endpoint wrappers
   - Handle new data formats
   - Add error handling

3. **UI Components**: Modify `js/app.js` and `index.html`
   - Add new panels
   - Implement new interactions
   - Add keyboard shortcuts

### Customization

#### Colors

Edit CSS variables in `style.css`:

```css
:root {
  --color-function: #4a90d9;
  --color-class: #5cb85c;
  --color-method: #9b59b6;
  --color-entry: #f0ad4e;
}
```

#### Graph Physics

Edit simulation parameters in `js/graph.js`:

```javascript
this.simulation = d3.forceSimulation()
    .force('charge', d3.forceManyBody().strength(-300))
    .force('link', d3.forceLink().distance(100));
```

## Integration with B-OS

To integrate with B-OS D-Gateway, add these routes to `api_server.py`:

```python
@app.route('/nks_visualizer/')
def nks_visualizer():
    return send_from_directory('web/nks_visualizer', 'index.html')

@app.route('/nks_visualizer/<path:path>')
def nks_visualizer_static(path):
    return send_from_directory('web/nks_visualizer', path)
```

## Troubleshooting

### Graph Not Rendering

1. Check browser console for JavaScript errors
2. Verify D3.js is loaded (CDN connectivity)
3. Check API connectivity indicator

### Search Not Working

1. Verify API endpoints are accessible
2. Check network tab for failed requests
3. Mock data will be used if API is unavailable

### Export Fails

1. Check browser permissions
2. Disable popup blockers
3. Try different browser

## License

Part of SharedBrain B-OS - See project LICENSE
