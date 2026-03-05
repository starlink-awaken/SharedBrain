/**
 * NKS Visualizer Application
 * Main application controller
 */

class NKSVisualizerApp {
    constructor() {
        this.api = new NKSApi('/api');
        this.graph = null;
        this.currentSearchResults = [];
        this.contextMenuNode = null;
        
        this.init();
    }

    async init() {
        this._initGraph();
        this._initEventListeners();
        this._initKeyboardShortcuts();
        
        // Check API connection
        const connected = await this.api.checkConnection();
        this._updateConnectionStatus(connected);
        
        // Load initial graph
        await this._loadInitialGraph();
    }

    /**
     * Initialize graph visualization
     */
    _initGraph() {
        this.graph = new NKSGraph('graph-canvas', {
            width: document.getElementById('graph-canvas').clientWidth,
            height: document.getElementById('graph-canvas').clientHeight
        });

        // Set up graph event handlers
        this.graph.onNodeClick = (node) => this._handleNodeClick(node);
        this.graph.onNodeDblClick = (node) => this._handleNodeDblClick(node);
        this.graph.onNodeContextMenu = (event, node) => this._handleNodeContextMenu(event, node);
        this.graph.onNodeHover = (node) => this._handleNodeHover(node);
    }

    /**
     * Initialize event listeners
     */
    _initEventListeners() {
        // Search
        document.getElementById('search-btn').addEventListener('click', () => this._performSearch());
        document.getElementById('search-input').addEventListener('keypress', (e) => {
            if (e.key === 'Enter') this._performSearch();
        });

        // Toolbar
        document.getElementById('zoom-in').addEventListener('click', () => this.graph.zoomIn());
        document.getElementById('zoom-out').addEventListener('click', () => this.graph.zoomOut());
        document.getElementById('reset-view').addEventListener('click', () => this.graph.resetView());
        document.getElementById('expand-all').addEventListener('click', () => this._expandAll());
        document.getElementById('collapse-all').addEventListener('click', () => this._collapseAll());
        document.getElementById('export-png').addEventListener('click', () => this.graph.exportPNG());
        document.getElementById('export-svg').addEventListener('click', () => this.graph.exportSVG());

        // Details panel
        document.getElementById('close-details').addEventListener('click', () => this._closeDetails());
        document.getElementById('focus-node').addEventListener('click', () => this._focusSelectedNode());
        document.getElementById('view-source').addEventListener('click', () => this._viewSource());

        // Context menu
        document.addEventListener('click', () => this._hideContextMenu());
        document.getElementById('context-menu').addEventListener('click', (e) => {
            e.stopPropagation();
            this._handleContextMenuAction(e.target.dataset.action);
        });

        // Graph container click to close panels
        document.getElementById('graph-canvas').addEventListener('click', (e) => {
            if (e.target.id === 'graph-canvas') {
                this._closeDetails();
            }
        });
    }

    /**
     * Initialize keyboard shortcuts
     */
    _initKeyboardShortcuts() {
        document.addEventListener('keydown', (e) => {
            // Don't trigger shortcuts when typing in input
            if (e.target.tagName === 'INPUT') return;

            switch (e.key.toLowerCase()) {
                case '+':
                case '=':
                    e.preventDefault();
                    this.graph.zoomIn();
                    break;
                case '-':
                case '_':
                    e.preventDefault();
                    this.graph.zoomOut();
                    break;
                case '0':
                case 'r':
                    e.preventDefault();
                    this.graph.resetView();
                    break;
                case 'f':
                    e.preventDefault();
                    document.getElementById('search-input').focus();
                    break;
                case 'escape':
                    this._closeDetails();
                    this._hideContextMenu();
                    break;
                case 's':
                    if (e.ctrlKey || e.metaKey) {
                        e.preventDefault();
                        this.graph.exportPNG();
                    }
                    break;
            }
        });
    }

    /**
     * Load initial graph data
     */
    async _loadInitialGraph() {
        this._showLoading(true);
        
        try {
            // Try to get entry points first
            const data = await this.api.getCallGraph('main', 2);
            this.graph.render(data);
            this._showToast('Graph loaded successfully', 'success');
        } catch (error) {
            console.error('Failed to load initial graph:', error);
            this._showToast('Failed to load graph. Using mock data.', 'warning');
            
            // Use mock data
            const mockData = this.api._getMockCallGraph('main', 2);
            this.graph.render(mockData);
        } finally {
            this._showLoading(false);
        }
    }

    /**
     * Perform search
     */
    async _performSearch() {
        const query = document.getElementById('search-input').value.trim();
        if (!query) return;

        this._showLoading(true);
        
        try {
            const results = await this.api.searchEntities(query);
            this.currentSearchResults = results;
            this._renderSearchResults(results);
        } catch (error) {
            console.error('Search failed:', error);
            this._showToast('Search failed', 'error');
        } finally {
            this._showLoading(false);
        }
    }

    /**
     * Render search results
     */
    _renderSearchResults(results) {
        const container = document.getElementById('search-results');
        container.innerHTML = '';

        if (results.length === 0) {
            container.innerHTML = '<div class="empty-state"><p>No results found</p></div>';
            return;
        }

        results.forEach(entity => {
            const item = document.createElement('div');
            item.className = 'result-item';
            item.innerHTML = `
                <div class="name">
                    <span class="type-badge type-${entity.type}">${entity.type}</span>
                    ${entity.name}
                </div>
                <div class="meta">${entity.file}</div>
            `;
            item.addEventListener('click', () => this._handleSearchResultClick(entity));
            container.appendChild(item);
        });
    }

    /**
     * Handle search result click
     */
    async _handleSearchResultClick(entity) {
        this._showLoading(true);
        
        try {
            // Load call graph for selected entity
            const data = await this.api.getCallGraph(entity.name, 2);
            this.graph.render(data);
            
            // Focus on the selected node
            setTimeout(() => {
                this.graph.focusNode(entity.id || entity.name);
            }, 500);
            
            this._showToast(`Loaded call graph for ${entity.name}`, 'success');
        } catch (error) {
            console.error('Failed to load call graph:', error);
            this._showToast('Failed to load call graph', 'error');
        } finally {
            this._showLoading(false);
        }
    }

    /**
     * Handle node click
     */
    async _handleNodeClick(node) {
        this._showLoading(true);
        
        try {
            const details = await this.api.getEntityDetails(node.id);
            this._renderNodeDetails(details);
            this._openDetails();
        } catch (error) {
            console.error('Failed to load node details:', error);
            // Show basic details from node
            this._renderBasicNodeDetails(node);
            this._openDetails();
        } finally {
            this._showLoading(false);
        }
    }

    /**
     * Handle node double click
     */
    async _handleNodeDblClick(node) {
        this._showLoading(true);
        
        try {
            // Expand: load deeper call graph
            const data = await this.api.getCallGraph(node.name, 3);
            this.graph.addData(data.nodes, data.links);
            this._showToast(`Expanded ${node.name}`, 'info');
        } catch (error) {
            console.error('Failed to expand node:', error);
        } finally {
            this._showLoading(false);
        }
    }

    /**
     * Handle node context menu
     */
    _handleNodeContextMenu(event, node) {
        this.contextMenuNode = node;
        const menu = document.getElementById('context-menu');
        
        menu.style.left = `${event.pageX}px`;
        menu.style.top = `${event.pageY}px`;
        menu.classList.remove('hidden');
    }

    /**
     * Hide context menu
     */
    _hideContextMenu() {
        document.getElementById('context-menu').classList.add('hidden');
        this.contextMenuNode = null;
    }

    /**
     * Handle context menu action
     */
    _handleContextMenuAction(action) {
        if (!this.contextMenuNode) return;

        switch (action) {
            case 'focus':
                this.graph.focusNode(this.contextMenuNode.id);
                break;
            case 'expand':
                this._handleNodeDblClick(this.contextMenuNode);
                break;
            case 'collapse':
                this.graph.toggleExpandNode(this.contextMenuNode);
                break;
            case 'hide':
                // Hide node (would need implementation in graph)
                this._showToast('Hide not implemented yet', 'warning');
                break;
            case 'highlight':
                this.graph.highlightConnections(this.contextMenuNode);
                break;
            case 'view-source':
                this._viewSourceForNode(this.contextMenuNode);
                break;
        }

        this._hideContextMenu();
    }

    /**
     * Handle node hover
     */
    _handleNodeHover(node) {
        // Could show tooltip here
    }

    /**
     * Render node details panel
     */
    _renderNodeDetails(details) {
        document.getElementById('entity-name').textContent = details.name;
        document.getElementById('entity-type').textContent = details.type;
        document.getElementById('entity-type').className = `badge type-${details.type}`;
        document.getElementById('entity-file').textContent = details.file || 'Unknown';
        document.getElementById('entity-line').textContent = details.line || 'N/A';
        
        // Stats
        const incoming = details.callers ? details.callers.length : 0;
        const outgoing = details.callees ? details.callees.length : 0;
        document.getElementById('stat-incoming').innerHTML = `In: <b>${incoming}</b>`;
        document.getElementById('stat-outgoing').innerHTML = `Out: <b>${outgoing}</b>`;
        
        // Relations
        this._renderRelationList('entity-callers', details.callers);
        this._renderRelationList('entity-callees', details.callees);
        
        // Source code (optional)
        if (details.signature) {
            document.getElementById('entity-code').querySelector('code').textContent = 
                details.signature + '\n' + (details.docstring || '');
            document.getElementById('code-section').classList.remove('hidden');
        } else {
            document.getElementById('code-section').classList.add('hidden');
        }
    }

    /**
     * Render basic node details when API fails
     */
    _renderBasicNodeDetails(node) {
        document.getElementById('entity-name').textContent = node.name;
        document.getElementById('entity-type').textContent = node.type;
        document.getElementById('entity-type').className = `badge type-${node.type}`;
        document.getElementById('entity-file').textContent = node.file || 'Unknown';
        document.getElementById('entity-line').textContent = node.line || 'N/A';
        document.getElementById('stat-incoming').innerHTML = 'In: <b>-</b>';
        document.getElementById('stat-outgoing').innerHTML = 'Out: <b>-</b>';
        document.getElementById('entity-callers').innerHTML = '';
        document.getElementById('entity-callees').innerHTML = '';
        document.getElementById('code-section').classList.add('hidden');
    }

    /**
     * Render relation list
     */
    _renderRelationList(elementId, items) {
        const list = document.getElementById(elementId);
        list.innerHTML = '';
        
        if (!items || items.length === 0) {
            list.innerHTML = '<li class="text-muted">None</li>';
            return;
        }
        
        items.forEach(item => {
            const li = document.createElement('li');
            li.textContent = item;
            li.addEventListener('click', () => {
                this.graph.focusNode(item);
                this._handleNodeClick({ id: item, name: item });
            });
            list.appendChild(li);
        });
    }

    /**
     * Open details panel
     */
    _openDetails() {
        document.getElementById('details-empty').classList.add('hidden');
        document.getElementById('details-content').classList.remove('hidden');
        document.getElementById('details-panel').classList.add('open');
    }

    /**
     * Close details panel
     */
    _closeDetails() {
        document.getElementById('details-panel').classList.remove('open');
        this.graph.selectNode(null);
    }

    /**
     * Focus selected node
     */
    _focusSelectedNode() {
        if (this.graph.selectedNode) {
            this.graph.zoomToNode(this.graph.selectedNode);
        }
    }

    /**
     * View source for selected node
     */
    async _viewSource() {
        const node = this.graph.selectedNode;
        if (!node) return;
        
        await this._viewSourceForNode(node);
    }

    /**
     * View source for a node
     */
    async _viewSourceForNode(node) {
        this._showLoading(true);
        
        try {
            const source = await this.api.getEntitySource(node.id);
            
            // Show source in details panel
            document.getElementById('entity-code').querySelector('code').textContent = 
                source.source || '// Source not available';
            document.getElementById('code-section').classList.remove('hidden');
            document.getElementById('code-section').scrollIntoView({ behavior: 'smooth' });
        } catch (error) {
            console.error('Failed to load source:', error);
            this._showToast('Failed to load source code', 'error');
        } finally {
            this._showLoading(false);
        }
    }

    /**
     * Expand all nodes
     */
    _expandAll() {
        this.graph.nodes.forEach(node => {
            this.graph.expandedNodes.add(node.id);
        });
        this.graph.nodeElements.classed('collapsed', false);
        this._showToast('All nodes expanded', 'info');
    }

    /**
     * Collapse all nodes
     */
    _collapseAll() {
        this.graph.expandedNodes.clear();
        this.graph.nodeElements.classed('collapsed', true);
        this._showToast('All nodes collapsed', 'info');
    }

    /**
     * Update connection status indicator
     */
    _updateConnectionStatus(connected) {
        const indicator = document.getElementById('status-indicator');
        
        if (connected) {
            indicator.textContent = '● Connected';
            indicator.className = 'status-connected';
        } else {
            indicator.textContent = '● Offline (Mock)';
            indicator.className = 'status-error';
        }
    }

    /**
     * Show/hide loading overlay
     */
    _showLoading(show) {
        const overlay = document.getElementById('loading-overlay');
        overlay.classList.toggle('hidden', !show);
    }

    /**
     * Show toast notification
     */
    _showToast(message, type = 'info') {
        const container = document.getElementById('toast-container');
        const toast = document.createElement('div');
        toast.className = `toast ${type}`;
        toast.textContent = message;
        
        container.appendChild(toast);
        
        // Auto remove after animation
        setTimeout(() => {
            toast.remove();
        }, 3500);
    }
}

// Initialize app when DOM is ready
document.addEventListener('DOMContentLoaded', () => {
    window.app = new NKSVisualizerApp();
});
