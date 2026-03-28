"""
---
Type: Organ
Layer: L3
Domain: D-Monitoring
Status: ACTIVE
Version: 2.0.0
Summary: Dashboard 2.0 frontend HTML/JS components
Authority: D-Monitoring/AGENTS.md
---
"""

from __future__ import annotations


class DashboardFrontend:
    """Dashboard 2.0 frontend components."""
    
    @staticmethod
    def get_dashboard_html() -> str:
        """Get complete dashboard HTML with embedded JS/CSS."""
        return f"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>B-OS Dashboard 2.0</title>
    {DashboardFrontend._get_css()}
</head>
<body>
    <div class="dashboard">
        <header class="header">
            <h1>🧠 B-OS Dashboard 2.0</h1>
            <div class="status">
                <span id="connection-status" class="disconnected">●</span>
                <span id="last-update">--:--:--</span>
            </div>
        </header>
        
        <div class="alerts-panel" id="alerts-panel">
            <h2>🚨 Active Alerts</h2>
            <div id="alerts-list" class="alerts-list"></div>
        </div>
        
        <div class="metrics-grid">
            <div class="metric-card">
                <h3>D-Execution</h3>
                <canvas id="chart-execution"></canvas>
                <div class="metric-value" id="value-execution">--</div>
            </div>
            <div class="metric-card">
                <h3>D-Harvest</h3>
                <canvas id="chart-harvest"></canvas>
                <div class="metric-value" id="value-harvest">--</div>
            </div>
            <div class="metric-card">
                <h3>D-Gateway</h3>
                <canvas id="chart-gateway"></canvas>
                <div class="metric-value" id="value-gateway">--</div>
            </div>
            <div class="metric-card">
                <h3>D-Voice</h3>
                <canvas id="chart-voice"></canvas>
                <div class="metric-value" id="value-voice">--</div>
            </div>
        </div>
        
        <div class="system-info">
            <h2>System Information</h2>
            <div class="info-grid" id="system-info"></div>
        </div>
    </div>
    
    {DashboardFrontend._get_js()}
</body>
</html>"""
    
    @staticmethod
    def _get_css() -> str:
        """Get embedded CSS styles."""
        return """<style>
            * { margin: 0; padding: 0; box-sizing: border-box; }
            
            body {
                font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
                background: linear-gradient(135deg, #1a1a2e 0%, #16213e 100%);
                color: #e94560;
                min-height: 100vh;
            }
            
            .dashboard { max-width: 1400px; margin: 0 auto; padding: 20px; }
            
            .header {
                display: flex;
                justify-content: space-between;
                align-items: center;
                padding: 20px 0;
                border-bottom: 2px solid #0f3460;
                margin-bottom: 20px;
            }
            
            .header h1 { font-size: 28px; color: #fff; }
            
            .status { display: flex; align-items: center; gap: 15px; }
            
            #connection-status {
                font-size: 20px;
                transition: color 0.3s;
            }
            
            #connection-status.connected { color: #00d9ff; }
            #connection-status.disconnected { color: #e94560; }
            
            #last-update { color: #a0a0a0; font-size: 14px; }
            
            .alerts-panel {
                background: rgba(233, 69, 96, 0.1);
                border: 1px solid #e94560;
                border-radius: 10px;
                padding: 15px;
                margin-bottom: 20px;
            }
            
            .alerts-panel h2 { color: #e94560; margin-bottom: 10px; }
            
            .alerts-list { display: flex; flex-direction: column; gap: 10px; }
            
            .alert-item {
                background: rgba(233, 69, 96, 0.2);
                padding: 10px 15px;
                border-radius: 5px;
                display: flex;
                justify-content: space-between;
                align-items: center;
            }
            
            .alert-item.critical { border-left: 4px solid #e94560; }
            .alert-item.warning { border-left: 4px solid #ffd700; }
            .alert-item.info { border-left: 4px solid #00d9ff; }
            
            .metrics-grid {
                display: grid;
                grid-template-columns: repeat(auto-fit, minmax(300px, 1fr));
                gap: 20px;
                margin-bottom: 20px;
            }
            
            .metric-card {
                background: rgba(15, 52, 96, 0.5);
                border-radius: 10px;
                padding: 20px;
                border: 1px solid #0f3460;
            }
            
            .metric-card h3 {
                color: #fff;
                margin-bottom: 15px;
                font-size: 16px;
            }
            
            .metric-card canvas {
                width: 100%;
                height: 150px;
                margin-bottom: 10px;
            }
            
            .metric-value {
                font-size: 32px;
                font-weight: bold;
                color: #00d9ff;
                text-align: center;
            }
            
            .system-info {
                background: rgba(15, 52, 96, 0.3);
                border-radius: 10px;
                padding: 20px;
            }
            
            .system-info h2 { color: #fff; margin-bottom: 15px; }
            
            .info-grid {
                display: grid;
                grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
                gap: 15px;
            }
            
            .info-item {
                background: rgba(0, 0, 0, 0.3);
                padding: 15px;
                border-radius: 5px;
            }
            
            .info-label { color: #a0a0a0; font-size: 12px; margin-bottom: 5px; }
            .info-value { color: #fff; font-size: 18px; font-weight: bold; }
            
            @keyframes pulse {
                0%, 100% { opacity: 1; }
                50% { opacity: 0.5; }
            }
            
            .updating { animation: pulse 0.5s ease-in-out; }
        </style>"""
    
    @staticmethod
    def _get_js() -> str:
        """Get embedded JavaScript."""
        return """<script>
            // Dashboard 2.0 Real-time Client
            class DashboardClient {
                constructor() {
                    this.ws = null;
                    this.reconnectAttempts = 0;
                    this.maxReconnectAttempts = 5;
                    this.reconnectDelay = 1000;
                    this.charts = {};
                    this.metricHistory = {};
                    
                    this.init();
                }
                
                init() {
                    this.initCharts();
                    this.connect();
                }
                
                initCharts() {
                    const organs = ['execution', 'harvest', 'gateway', 'voice'];
                    organs.forEach(organ => {
                        const canvas = document.getElementById(`chart-${organ}`);
                        if (canvas) {
                            this.charts[organ] = canvas.getContext('2d');
                            this.metricHistory[organ] = [];
                            this.drawChart(organ, []);
                        }
                    });
                }
                
                connect() {
                    const wsUrl = `ws://${window.location.host}/ws/dashboard`;
                    this.ws = new WebSocket(wsUrl);
                    
                    this.ws.onopen = () => {
                        console.log('[Dashboard] WebSocket connected');
                        this.onConnected();
                    };
                    
                    this.ws.onmessage = (event) => {
                        this.onMessage(JSON.parse(event.data));
                    };
                    
                    this.ws.onclose = () => {
                        console.log('[Dashboard] WebSocket closed');
                        this.onDisconnected();
                        this.reconnect();
                    };
                    
                    this.ws.onerror = (error) => {
                        console.error('[Dashboard] WebSocket error:', error);
                    };
                }
                
                reconnect() {
                    if (this.reconnectAttempts >= this.maxReconnectAttempts) {
                        console.error('[Dashboard] Max reconnection attempts reached');
                        return;
                    }
                    
                    this.reconnectAttempts++;
                    const delay = Math.min(this.reconnectDelay * Math.pow(2, this.reconnectAttempts), 30000);
                    
                    console.log(`[Dashboard] Reconnecting in ${delay}ms...`);
                    setTimeout(() => this.connect(), delay);
                }
                
                onConnected() {
                    this.reconnectAttempts = 0;
                    const statusEl = document.getElementById('connection-status');
                    statusEl.classList.remove('disconnected');
                    statusEl.classList.add('connected');
                }
                
                onDisconnected() {
                    const statusEl = document.getElementById('connection-status');
                    statusEl.classList.remove('connected');
                    statusEl.classList.add('disconnected');
                }
                
                onMessage(data) {
                    // Update last update time
                    const now = new Date();
                    document.getElementById('last-update').textContent = now.toLocaleTimeString();
                    
                    // Update metrics
                    if (data.metrics) {
                        this.updateMetrics(data.metrics);
                    }
                    
                    // Update alerts
                    if (data.alerts) {
                        this.updateAlerts(data.alerts);
                    }
                }
                
                updateMetrics(metrics) {
                    const organMapping = {
                        'D-Execution': 'execution',
                        'D-Harvest': 'harvest',
                        'D-Gateway': 'gateway',
                        'D-Voice': 'voice'
                    };
                    
                    for (const [path, points] of Object.entries(metrics)) {
                        const organ = path.split('/')[0];
                        const metricName = path.split('/')[1];
                        const key = organMapping[organ];
                        
                        if (key && points && points.length > 0) {
                            const latest = points[points.length - 1];
                            const valueEl = document.getElementById(`value-${key}`);
                            if (valueEl) {
                                valueEl.textContent = this.formatValue(latest.v, metricName);
                                valueEl.classList.add('updating');
                                setTimeout(() => valueEl.classList.remove('updating'), 500);
                            }
                            
                            // Update chart
                            this.metricHistory[key] = points.map(p => p.v);
                            this.drawChart(key, this.metricHistory[key]);
                        }
                    }
                }
                
                updateAlerts(alerts) {
                    const container = document.getElementById('alerts-list');
                    
                    if (alerts.length === 0) {
                        container.innerHTML = '<div class="alert-item info">No active alerts</div>';
                        return;
                    }
                    
                    container.innerHTML = alerts.map(alert => `
                        <div class="alert-item ${alert.severity}">
                            <div>
                                <strong>${alert.name}</strong>
                                <div>${alert.message}</div>
                            </div>
                            <button onclick="acknowledgeAlert('${alert.id}')">Ack</button>
                        </div>
                    `).join('');
                }
                
                drawChart(organ, data) {
                    const ctx = this.charts[organ];
                    if (!ctx || data.length === 0) return;
                    
                    const canvas = ctx.canvas;
                    const width = canvas.width = canvas.offsetWidth;
                    const height = canvas.height = canvas.offsetHeight;
                    
                    // Clear
                    ctx.clearRect(0, 0, width, height);
                    
                    // Draw grid
                    ctx.strokeStyle = 'rgba(255,255,255,0.1)';
                    ctx.lineWidth = 1;
                    for (let i = 0; i < 5; i++) {
                        const y = (height / 4) * i;
                        ctx.beginPath();
                        ctx.moveTo(0, y);
                        ctx.lineTo(width, y);
                        ctx.stroke();
                    }
                    
                    // Draw line chart
                    const max = Math.max(...data, 1);
                    const min = Math.min(...data, 0);
                    const range = max - min || 1;
                    
                    ctx.strokeStyle = '#00d9ff';
                    ctx.lineWidth = 2;
                    ctx.beginPath();
                    
                    data.forEach((value, index) => {
                        const x = (index / (data.length - 1 || 1)) * width;
                        const y = height - ((value - min) / range) * height * 0.8 - height * 0.1;
                        
                        if (index === 0) {
                            ctx.moveTo(x, y);
                        } else {
                            ctx.lineTo(x, y);
                        }
                    });
                    
                    ctx.stroke();
                    
                    // Fill area
                    ctx.fillStyle = 'rgba(0, 217, 255, 0.1)';
                    ctx.lineTo(width, height);
                    ctx.lineTo(0, height);
                    ctx.fill();
                }
                
                formatValue(value, metricName) {
                    if (metricName.includes('memory') || metricName.includes('size')) {
                        return this.formatBytes(value);
                    }
                    if (metricName.includes('time') || metricName.includes('latency')) {
                        return `${value.toFixed(2)}ms`;
                    }
                    if (metricName.includes('rate') || metricName.includes('percentage')) {
                        return `${(value * 100).toFixed(1)}%`;
                    }
                    return value.toFixed(2);
                }
                
                formatBytes(bytes) {
                    const units = ['B', 'KB', 'MB', 'GB', 'TB'];
                    let unitIndex = 0;
                    let size = bytes;
                    while (size >= 1024 && unitIndex < units.length - 1) {
                        size /= 1024;
                        unitIndex++;
                    }
                    return `${size.toFixed(2)} ${units[unitIndex]}`;
                }
            }
            
            // Initialize dashboard
            const dashboard = new DashboardClient();
            
            // Global acknowledge function
            async function acknowledgeAlert(alertId) {
                try {
                    const response = await fetch('/api/alerts/acknowledge', {
                        method: 'POST',
                        headers: {'Content-Type': 'application/json'},
                        body: JSON.stringify({alert_id: alertId})
                    });
                    if (response.ok) {
                        console.log('[Dashboard] Alert acknowledged:', alertId);
                    }
                } catch (error) {
                    console.error('[Dashboard] Failed to acknowledge alert:', error);
                }
            }
        </script>"""
