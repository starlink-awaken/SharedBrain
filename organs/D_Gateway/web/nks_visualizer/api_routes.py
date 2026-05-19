from __future__ import annotations

import logging
import os

_log = logging.getLogger(__name__)

from flask import jsonify, request, send_from_directory

"""
---
Type: Infrastructure
Status: ACTIVE
Version: 1.0.0
Owner: '@Builder'
Layer: D-Gateway
Constraint: "[!!] Requires NKS MCP Bridge to be running"
Summary: "Flask API routes for NKS Visualizer integration"
Tags:
- nks
- visualization
- api
- gateway
Authority: organs/D-Gateway/AGENTS.md
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Api Routes ≡ API
# 内涵 ≝ {Api, Routes}
# 外延 ≝ {e | e ∈ D-Gateway ∧ implements(e, ApiRoutes)}
# 功能 ⊢ {Api_Routes, Init_Api, Validate_Routes}
# =============================================================================


"""
NKS Visualizer API Routes
Add these routes to organs/D-Gateway/organs/api_server.py
"""


# NKS Visualizer static file routes
def register_nks_visualizer_routes(app: object, nks_bridge: object | None = None) -> None:
    """
    Register NKS Visualizer routes with Flask app

    Args:
        app: Flask application instance
        nks_bridge: NKS MCP Bridge instance (optional)
    """

    # Get visualizer directory path
    visualizer_dir = os.path.join(os.path.dirname(__file__), "..", "web", "nks_visualizer")

    @app.route("/nks_visualizer/")
    def nks_visualizer_index() -> object:
        """Serve the main visualizer page"""
        return send_from_directory(visualizer_dir, "index.html")

    @app.route("/nks_visualizer/<path:path>")
    def nks_visualizer_static(path: str) -> object:
        """Serve static files (CSS, JS, etc.)"""
        return send_from_directory(visualizer_dir, path)

    @app.route("/api/nks/health")
    def nks_health() -> object:
        """Health check endpoint"""
        return jsonify(
            {"status": "ok", "service": "nks", "bridge_connected": nks_bridge is not None}
        )

    @app.route("/api/nks/call_graph", methods=["POST"])
    def nks_call_graph() -> object:
        """
        Get call graph for a function

        Request body:
        {
            "function_name": "process_request",
            "depth": 2,
            "direction": "both"  # "both", "upstream", "downstream"
        }
        """
        if nks_bridge is None:
            return jsonify({"error": "NKS Bridge not available"}), 503

        data = request.json or {}
        function_name = data.get("function_name", "main")
        depth = data.get("depth", 2)
        direction = data.get("direction", "both")

        try:
            result = nks_bridge.execute_tool(
                "nks_get_call_graph",
                {"function_name": function_name, "depth": depth, "direction": direction},
            )
            return jsonify(result)
        except (TypeError, ValueError, AttributeError, RuntimeError) as e:
            return jsonify({"error": str(e)}), 500

    @app.route("/api/nks/search")
    def nks_search() -> object:
        """
        Search for entities

        Query parameters:
        - q: Search query
        - type: Entity type filter (optional)
        - limit: Max results (default: 20)
        """
        if nks_bridge is None:
            return jsonify({"error": "NKS Bridge not available"}), 503

        query = request.args.get("q", "")
        entity_type = request.args.get("type")
        limit = int(request.args.get("limit", 20))

        try:
            result = nks_bridge.execute_tool(
                "nks_query_entity",
                {
                    "name_pattern": f"%{query}%" if query else "%",
                    "entity_type": entity_type,
                    "limit": limit,
                },
            )
            return jsonify(result)
        except (TypeError, ValueError, AttributeError, RuntimeError) as e:
            return jsonify({"error": str(e)}), 500

    @app.route("/api/nks/entity/<entity_id>")
    def nks_entity_details(entity_id: str) -> object:
        """Get entity details"""
        if nks_bridge is None:
            return jsonify({"error": "NKS Bridge not available"}), 503

        try:
            result = nks_bridge.execute_tool("nks_get_entity_details", {"entity_id": entity_id})
            return jsonify(result)
        except (TypeError, ValueError, AttributeError, RuntimeError) as e:
            return jsonify({"error": str(e)}), 500

    @app.route("/api/nks/entity/<entity_id>/source")
    def nks_entity_source(entity_id: str) -> object:
        """Get entity source code"""
        if nks_bridge is None:
            return jsonify({"error": "NKS Bridge not available"}), 503

        try:
            result = nks_bridge.execute_tool("nks_get_entity_source", {"entity_id": entity_id})
            return jsonify(result)
        except (TypeError, ValueError, AttributeError, RuntimeError) as e:
            return jsonify({"error": str(e)}), 500

    @app.route("/api/nks/stats")
    def nks_stats() -> object:
        """Get NKS statistics"""
        if nks_bridge is None:
            return jsonify({"error": "NKS Bridge not available"}), 503

        try:
            result = nks_bridge.execute_tool("nks_get_stats", {})
            return jsonify(result)
        except (TypeError, ValueError, AttributeError, RuntimeError) as e:
            return jsonify({"error": str(e)}), 500


# Example integration with Flask app:
"""
from flask import Flask
from api_routes import register_nks_visualizer_routes

app = Flask(__name__)

# Initialize NKS Bridge (if available)
nks_bridge = None
try:
    from nks_mcp_bridge import NKSBridge
    nks_bridge = NKSBridge()
except ImportError:
    pass

# Register routes
register_nks_visualizer_routes(app, nks_bridge)

if __name__ == '__main__':
    app.run(port=7421)
"""
