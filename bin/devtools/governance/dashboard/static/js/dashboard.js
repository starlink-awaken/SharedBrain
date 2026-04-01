// Governance Dashboard JavaScript

class Dashboard {
    constructor() {
        this.ws = null;
        this.selectedIssues = new Set();
        this.currentPanel = 'scans';
        this.init();
    }

    init() {
        this.connectWebSocket();
        this.loadScanners();
        this.setupEventListeners();
        this.loadAuditLog();
        this.loadPolicies();
    }

    connectWebSocket() {
        const protocol = window.location.protocol === 'https:' ? 'wss:' : 'ws:';
        const wsUrl = `${protocol}//${window.location.host}/ws`;

        this.ws = new WebSocket(wsUrl);

        this.ws.onopen = () => {
            console.log('WebSocket connected');
            this.updateConnectionStatus(true);
        };

        this.ws.onmessage = (event) => {
            const message = JSON.parse(event.data);
            this.handleWebSocketMessage(message);
        };

        this.ws.onclose = () => {
            console.log('WebSocket disconnected');
            this.updateConnectionStatus(false);
            // Reconnect after 3 seconds
            setTimeout(() => this.connectWebSocket(), 3000);
        };

        this.ws.onerror = (error) => {
            console.error('WebSocket error:', error);
        };
    }

    updateConnectionStatus(connected) {
        const statusEl = document.getElementById('connection-status');
        if (connected) {
            statusEl.textContent = 'Connected';
            statusEl.className = 'badge bg-success';
        } else {
            statusEl.textContent = 'Disconnected';
            statusEl.className = 'badge bg-danger';
        }
    }

    handleWebSocketMessage(message) {
        switch (message.type) {
            case 'scan_complete':
                this.handleScanComplete(message.data);
                break;
            case 'fix_complete':
                this.handleFixComplete(message.data);
                break;
            default:
                console.log('Unknown message type:', message.type);
        }
    }

    async loadScanners() {
        try {
            const response = await fetch('/api/scans');
            const data = await response.json();
            this.renderScannerCheckboxes(data.scanners);
        } catch (error) {
            console.error('Failed to load scanners:', error);
        }
    }

    renderScannerCheckboxes(scanners) {
        const container = document.getElementById('scanner-checkboxes');
        container.innerHTML = scanners.map(scanner => `
            <div class="form-check">
                <input type="checkbox" class="form-check-input scanner-checkbox"
                       id="scanner-${scanner}" value="${scanner}" checked>
                <label class="form-check-label" for="scanner-${scanner}">
                    ${scanner}
                </label>
            </div>
        `).join('');
    }

    setupEventListeners() {
        // Navigation
        document.getElementById('nav-scans').addEventListener('click', (e) => {
            e.preventDefault();
            this.showPanel('scans');
        });

        document.getElementById('nav-audit').addEventListener('click', (e) => {
            e.preventDefault();
            this.showPanel('audit');
        });

        document.getElementById('nav-policies').addEventListener('click', (e) => {
            e.preventDefault();
            this.showPanel('policies');
        });

        // Scan form
        document.getElementById('scan-form').addEventListener('submit', (e) => {
            e.preventDefault();
            this.runScan();
        });

        // Fix selected button
        document.getElementById('fix-selected-btn').addEventListener('click', () => {
            this.fixSelectedIssues();
        });
    }

    showPanel(panel) {
        // Hide all panels
        document.getElementById('scan-panel').style.display = 'none';
        document.getElementById('issues-panel').style.display = 'none';
        document.getElementById('audit-panel').style.display = 'none';
        document.getElementById('policies-panel').style.display = 'none';

        // Update nav links
        document.querySelectorAll('.nav-link').forEach(link => {
            link.classList.remove('active');
        });
        document.getElementById(`nav-${panel}`).classList.add('active');

        // Show selected panel
        if (panel === 'scans') {
            document.getElementById('scan-panel').style.display = 'block';
            document.getElementById('issues-panel').style.display = 'block';
        } else if (panel === 'audit') {
            document.getElementById('audit-panel').style.display = 'block';
        } else if (panel === 'policies') {
            document.getElementById('policies-panel').style.display = 'block';
        }

        this.currentPanel = panel;
    }

    async runScan() {
        const scanners = [];
        document.querySelectorAll('.scanner-checkbox:checked').forEach(checkbox => {
            scanners.push(checkbox.value);
        });

        const paths = document.getElementById('scan-paths').value.split(',').map(p => p.trim());
        const dryRun = document.getElementById('dry-run').checked;
        const autoFix = document.getElementById('auto-fix').checked;

        const btn = document.getElementById('scan-btn');
        btn.disabled = true;
        btn.textContent = 'Scanning...';

        try {
            const response = await fetch('/api/scan', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({
                    scanners: scanners,
                    paths: paths,
                    dry_run: dryRun,
                    auto_fix: autoFix
                })
            });

            const result = await response.json();
            this.handleScanComplete(result);
        } catch (error) {
            console.error('Scan failed:', error);
            alert('Scan failed: ' + error.message);
        } finally {
            btn.disabled = false;
            btn.textContent = 'Run Scan';
        }
    }

    handleScanComplete(result) {
        this.renderIssues(result.issues);
        this.updateStats(result.issues);
        this.addRecentScan(result);
    }

    renderIssues(issues) {
        const container = document.getElementById('issues-list');

        if (issues.length === 0) {
            container.innerHTML = '<div class="alert alert-success">No issues found! 🎉</div>';
            return;
        }

        container.innerHTML = issues.map(issue => `
            <div class="card issue-card ${issue.severity}" data-issue-id="${issue.id}">
                <div class="card-body py-2">
                    <div class="form-check">
                        <input type="checkbox" class="form-check-input issue-checkbox"
                               data-issue-id="${issue.id}" onchange="dashboard.toggleIssue('${issue.id}')">
                        <label class="form-check-label">
                            <span class="badge badge-severity ${issue.severity}">${issue.severity.toUpperCase()}</span>
                            <strong>${issue.scanner}</strong>
                            <span class="text-muted">in ${issue.file_path}:${issue.line_number}</span>
                        </label>
                    </div>
                    <p class="mb-1 mt-2">${issue.description}</p>
                    <small class="text-muted">
                        <strong>Suggestion:</strong> ${issue.suggestion}
                    </small>
                </div>
            </div>
        `).join('');

        document.getElementById('fix-selected-btn').disabled = true;
    }

    toggleIssue(issueId) {
        if (this.selectedIssues.has(issueId)) {
            this.selectedIssues.delete(issueId);
        } else {
            this.selectedIssues.add(issueId);
        }

        const btn = document.getElementById('fix-selected-btn');
        const count = this.selectedIssues.size;
        btn.textContent = `Fix Selected (${count})`;
        btn.disabled = count === 0;
    }

    updateStats(issues) {
        const stats = {
            total: issues.length,
            critical: issues.filter(i => i.severity === 'critical').length,
            high: issues.filter(i => i.severity === 'high').length,
            medium: issues.filter(i => i.severity === 'medium').length,
        };

        document.getElementById('stat-total-issues').textContent = stats.total;
        document.getElementById('stat-critical').textContent = stats.critical;
        document.getElementById('stat-high').textContent = stats.high;
        document.getElementById('stat-medium').textContent = stats.medium;
    }

    addRecentScan(result) {
        const container = document.getElementById('recent-scans');
        const timestamp = new Date().toLocaleTimeString();

        const scanHtml = `
            <div class="scan-record">
                <small class="text-muted">${timestamp}</small>
                <span class="badge bg-primary ms-2">${result.issues_found} issues</span>
                <small class="text-muted ms-2">${(result.duration_ms / 1000).toFixed(2)}s</small>
            </div>
        `;

        // Remove "No scans yet" message if present
        if (container.querySelector('p.text-muted')) {
            container.innerHTML = '';
        }

        container.insertAdjacentHTML('afterbegin', scanHtml);
    }

    async fixSelectedIssues() {
        if (this.selectedIssues.size === 0) {
            return;
        }

        const dryRun = document.getElementById('dry-run').checked;
        const autoFix = document.getElementById('auto-fix').checked;

        if (!autoFix && !confirm('This will fix selected issues. Continue?')) {
            return;
        }

        try {
            const response = await fetch('/api/fix', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({
                    issue_ids: Array.from(this.selectedIssues),
                    dry_run: dryRun,
                    auto_fix: autoFix
                })
            });

            const result = await response.json();
            this.handleFixComplete(result);
        } catch (error) {
            console.error('Fix failed:', error);
            alert('Fix failed: ' + error.message);
        }
    }

    handleFixComplete(result) {
        alert(`Fix complete: ${result.issues_fixed} fixed, ${result.issues_failed} failed`);
        this.selectedIssues.clear();
        document.getElementById('fix-selected-btn').disabled = true;
    }

    async loadAuditLog() {
        try {
            const response = await fetch('/api/audit/records');
            const data = await response.json();
            this.renderAuditLog(data.records);
        } catch (error) {
            console.error('Failed to load audit log:', error);
        }
    }

    renderAuditLog(records) {
        const container = document.getElementById('audit-log');

        if (records.length === 0) {
            container.innerHTML = '<p class="text-muted">No audit records yet</p>';
            return;
        }

        container.innerHTML = records.slice(0, 50).map(record => `
            <div class="audit-record ${record.compliance ? 'compliant' : 'non-compliant'}">
                <div class="d-flex justify-content-between">
                    <strong>${record.auditor}</strong>
                    <small class="text-muted">${new Date(record.audited_at).toLocaleString()}</small>
                </div>
                <div>
                    <span class="badge bg-secondary">${record.action_type}</span>
                    <span class="badge ${record.compliance ? 'bg-success' : 'bg-danger'}">
                        ${record.compliance ? 'Compliant' : 'Non-Compliant'}
                    </span>
                </div>
                ${record.violations.length > 0 ? `
                    <div class="mt-2">
                        <strong>Violations:</strong>
                        <ul class="mb-0">
                            ${record.violations.map(v => `<li>${v}</li>`).join('')}
                        </ul>
                    </div>
                ` : ''}
                ${record.notes ? `<small class="text-muted">${record.notes}</small>` : ''}
            </div>
        `).join('');
    }

    async loadPolicies() {
        try {
            const response = await fetch('/api/policies');
            const data = await response.json();
            this.renderPolicies(data.policies);
        } catch (error) {
            console.error('Failed to load policies:', error);
        }
    }

    renderPolicies(policies) {
        const container = document.getElementById('policies-list');

        if (Object.keys(policies).length === 0) {
            container.innerHTML = '<p class="text-muted">No policies configured</p>';
            return;
        }

        container.innerHTML = Object.values(policies).map(policy => `
            <div class="policy-card">
                <h6>${policy.name}</h6>
                <p class="mb-1 text-muted small">${policy.description}</p>
                <div class="mb-2">
                    <span class="badge bg-info">${policy.scanner}</span>
                    <span class="badge bg-secondary">${policy.severity_threshold}</span>
                </div>
                <div>
                    <span class="badge ${policy.auto_fix_enabled ? 'bg-success' : 'bg-secondary'}">
                        Auto-Fix: ${policy.auto_fix_enabled ? 'Enabled' : 'Disabled'}
                    </span>
                    <span class="badge ${policy.requires_approval ? 'bg-warning' : 'bg-success'}">
                        ${policy.requires_approval ? 'Requires Approval' : 'Auto-Approve'}
                    </span>
                </div>
            </div>
        `).join('');
    }
}

// Initialize dashboard when DOM is ready
let dashboard;
document.addEventListener('DOMContentLoaded', () => {
    dashboard = new Dashboard();
});
