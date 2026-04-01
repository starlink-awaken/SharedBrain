/**
 * NKS Graph Visualization
 * D3.js-based interactive force-directed graph
 */

class NKSGraph {
    constructor(containerId, options = {}) {
        this.container = document.getElementById(containerId);
        this.options = {
            width: this.container.clientWidth,
            height: this.container.clientHeight,
            nodeRadius: { min: 8, max: 25 },
            linkDistance: 100,
            chargeStrength: -300,
            colors: {
                function: '#4a90d9',
                class: '#5cb85c',
                method: '#9b59b6',
                entry: '#f0ad4e'
            },
            ...options
        };

        this.nodes = [];
        this.links = [];
        this.selectedNode = null;
        this.expandedNodes = new Set();
        this.hiddenNodes = new Set();
        this.transform = d3.zoomIdentity;

        this._initSVG();
        this._initSimulation();
        this._setupZoom();
        this._setupResize();
    }

    /**
     * Initialize SVG container
     */
    _initSVG() {
        // Clear container
        this.container.innerHTML = '';

        // Create SVG
        this.svg = d3.select(this.container)
            .append('svg')
            .attr('width', this.options.width)
            .attr('height', this.options.height)
            .attr('viewBox', [0, 0, this.options.width, this.options.height]);

        // Define arrow markers
        this.svg.append('defs').selectAll('marker')
            .data(['end'])
            .enter().append('marker')
            .attr('id', 'arrow-end')
            .attr('viewBox', '0 -5 10 10')
            .attr('refX', 25)
            .attr('refY', 0)
            .attr('markerWidth', 6)
            .attr('markerHeight', 6)
            .attr('orient', 'auto')
            .append('path')
            .attr('d', 'M0,-5L10,0L0,5')
            .attr('fill', '#334155');

        // Create container group for zoom
        this.g = this.svg.append('g');

        // Create groups for layers
        this.linkGroup = this.g.append('g').attr('class', 'links');
        this.nodeGroup = this.g.append('g').attr('class', 'nodes');

        // Create minimap
        this._initMinimap();
    }

    /**
     * Initialize minimap
     */
    _initMinimap() {
        const minimapContainer = document.getElementById('minimap');
        if (!minimapContainer) return;

        this.minimapWidth = 200;
        this.minimapHeight = 150;

        this.minimapSvg = d3.select(minimapContainer)
            .append('svg')
            .attr('width', this.minimapWidth)
            .attr('height', this.minimapHeight);

        this.minimapG = this.minimapSvg.append('g');
        this.minimapViewport = this.minimapSvg.append('rect')
            .attr('class', 'minimap-viewport')
            .attr('fill', 'rgba(233, 69, 96, 0.3)')
            .attr('stroke', '#e94560')
            .attr('stroke-width', 2);
    }

    /**
     * Initialize force simulation
     */
    _initSimulation() {
        this.simulation = d3.forceSimulation()
            .force('link', d3.forceLink()
                .id(d => d.id)
                .distance(this.options.linkDistance)
                .strength(0.5))
            .force('charge', d3.forceManyBody()
                .strength(this.options.chargeStrength))
            .force('center', d3.forceCenter(
                this.options.width / 2,
                this.options.height / 2))
            .force('collision', d3.forceCollide()
                .radius(d => this._getNodeRadius(d) + 10))
            .force('x', d3.forceX(this.options.width / 2).strength(0.05))
            .force('y', d3.forceY(this.options.height / 2).strength(0.05));
    }

    /**
     * Setup zoom behavior
     */
    _setupZoom() {
        this.zoom = d3.zoom()
            .scaleExtent([0.1, 4])
            .on('zoom', (event) => {
                this.transform = event.transform;
                this.g.attr('transform', event.transform);
                this._updateMinimapViewport();
            });

        this.svg.call(this.zoom)
            .on('dblclick.zoom', null); // Disable double-click zoom
    }

    /**
     * Setup window resize handler
     */
    _setupResize() {
        window.addEventListener('resize', () => {
            this.options.width = this.container.clientWidth;
            this.options.height = this.container.clientHeight;
            
            this.svg
                .attr('width', this.options.width)
                .attr('height', this.options.height);

            this.simulation.force('center', d3.forceCenter(
                this.options.width / 2,
                this.options.height / 2));
            this.simulation.alpha(0.3).restart();
        });
    }

    /**
     * Get node radius based on connectivity
     */
    _getNodeRadius(node) {
        const connections = this.links.filter(l => 
            (l.source.id || l.source) === node.id || 
            (l.target.id || l.target) === node.id
        ).length;
        
        const radius = Math.sqrt(connections) * 3 + this.options.nodeRadius.min;
        return Math.min(radius, this.options.nodeRadius.max);
    }

    /**
     * Get node color based on type
     */
    _getNodeColor(node) {
        return this.options.colors[node.type] || this.options.colors.function;
    }

    /**
     * Render the graph with data
     */
    render(data) {
        // Process nodes and links
        this.nodes = data.nodes || [];
        this.links = data.links || [];

        // Calculate connectivity for node sizing
        this.nodes.forEach(node => {
            node.connections = this.links.filter(l => 
                l.source === node.id || l.target === node.id
            ).length;
        });

        this._renderLinks();
        this._renderNodes();
        this._updateSimulation();
        this._updateMinimap();
    }

    /**
     * Render links
     */
    _renderLinks() {
        const linkSelection = this.linkGroup.selectAll('.link')
            .data(this.links, d => `${d.source.id || d.source}-${d.target.id || d.target}`);

        linkSelection.exit().remove();

        const linkEnter = linkSelection.enter()
            .append('line')
            .attr('class', 'link')
            .attr('marker-end', 'url(#arrow-end)')
            .attr('stroke-width', d => Math.sqrt(d.calls || 1));

        this.linkElements = linkEnter.merge(linkSelection);
    }

    /**
     * Render nodes
     */
    _renderNodes() {
        const nodeSelection = this.nodeGroup.selectAll('.node')
            .data(this.nodes, d => d.id);

        nodeSelection.exit()
            .transition().duration(300)
            .attr('opacity', 0)
            .remove();

        const nodeEnter = nodeSelection.enter()
            .append('g')
            .attr('class', 'node')
            .call(d3.drag()
                .on('start', (e, d) => this._dragstarted(e, d))
                .on('drag', (e, d) => this._dragged(e, d))
                .on('end', (e, d) => this._dragended(e, d)));

        // Add circles
        nodeEnter.append('circle')
            .attr('r', 0)
            .attr('fill', d => this._getNodeColor(d))
            .transition().duration(500)
            .attr('r', d => this._getNodeRadius(d));

        // Add labels
        nodeEnter.append('text')
            .attr('dy', d => this._getNodeRadius(d) + 15)
            .attr('text-anchor', 'middle')
            .text(d => d.name)
            .attr('opacity', 0)
            .transition().duration(500)
            .attr('opacity', 1);

        // Add expand indicator for collapsed nodes
        nodeEnter.append('circle')
            .attr('class', 'expand-indicator')
            .attr('r', 0)
            .attr('fill', '#fff')
            .attr('cx', d => this._getNodeRadius(d) * 0.7)
            .attr('cy', d => -this._getNodeRadius(d) * 0.7);

        this.nodeElements = nodeEnter.merge(nodeSelection);

        // Update existing nodes
        this.nodeElements.select('circle:not(.expand-indicator)')
            .transition().duration(300)
            .attr('r', d => this._getNodeRadius(d))
            .attr('fill', d => this._getNodeColor(d));

        this.nodeElements.select('text')
            .transition().duration(300)
            .attr('dy', d => this._getNodeRadius(d) + 15);

        // Event handlers
        this.nodeElements
            .on('click', (e, d) => this._handleNodeClick(e, d))
            .on('dblclick', (e, d) => this._handleNodeDblClick(e, d))
            .on('contextmenu', (e, d) => this._handleNodeContextMenu(e, d))
            .on('mouseover', (e, d) => this._handleNodeHover(e, d))
            .on('mouseout', (e, d) => this._handleNodeMouseOut(e, d));
    }

    /**
     * Update simulation
     */
    _updateSimulation() {
        this.simulation.nodes(this.nodes);
        this.simulation.force('link').links(this.links);
        this.simulation.alpha(1).restart();

        this.simulation.on('tick', () => {
            this.linkElements
                .attr('x1', d => d.source.x)
                .attr('y1', d => d.source.y)
                .attr('x2', d => d.target.x)
                .attr('y2', d => d.target.y);

            this.nodeElements
                .attr('transform', d => `translate(${d.x},${d.y})`);
        });
    }

    /**
     * Update minimap
     */
    _updateMinimap() {
        if (!this.minimapSvg) return;

        // Calculate bounds
        const xExtent = d3.extent(this.nodes, d => d.x);
        const yExtent = d3.extent(this.nodes, d => d.y);
        
        const bounds = {
            x: xExtent[0] - 50,
            y: yExtent[0] - 50,
            width: (xExtent[1] - xExtent[0]) + 100,
            height: (yExtent[1] - yExtent[0]) + 100
        };

        const scale = Math.min(
            this.minimapWidth / bounds.width,
            this.minimapHeight / bounds.height
        ) * 0.9;

        const translate = [
            (this.minimapWidth - bounds.width * scale) / 2 - bounds.x * scale,
            (this.minimapHeight - bounds.height * scale) / 2 - bounds.y * scale
        ];

        this.minimapScale = scale;
        this.minimapTranslate = translate;

        // Update minimap nodes
        const minimapNodes = this.minimapG.selectAll('circle')
            .data(this.nodes, d => d.id);

        minimapNodes.exit().remove();

        minimapNodes.enter()
            .append('circle')
            .attr('r', 2)
            .attr('fill', d => this._getNodeColor(d))
            .merge(minimapNodes)
            .attr('cx', d => d.x * scale + translate[0])
            .attr('cy', d => d.y * scale + translate[1]);

        this._updateMinimapViewport();
    }

    /**
     * Update minimap viewport rectangle
     */
    _updateMinimapViewport() {
        if (!this.minimapViewport) return;

        const scale = this.transform.k;
        const translate = [this.transform.x, this.transform.y];

        const minimapScale = this.minimapScale || 1;
        const minimapTranslate = this.minimapTranslate || [0, 0];

        const viewportX = (-translate[0] / scale) * minimapScale + minimapTranslate[0];
        const viewportY = (-translate[1] / scale) * minimapScale + minimapTranslate[1];
        const viewportWidth = (this.options.width / scale) * minimapScale;
        const viewportHeight = (this.options.height / scale) * minimapScale;

        this.minimapViewport
            .attr('x', viewportX)
            .attr('y', viewportY)
            .attr('width', viewportWidth)
            .attr('height', viewportHeight);
    }

    // ===== Event Handlers =====

    _handleNodeClick(event, node) {
        event.stopPropagation();
        this.selectNode(node);
        
        if (this.onNodeClick) {
            this.onNodeClick(node);
        }
    }

    _handleNodeDblClick(event, node) {
        event.stopPropagation();
        this.toggleExpandNode(node);
        
        if (this.onNodeDblClick) {
            this.onNodeDblClick(node);
        }
    }

    _handleNodeContextMenu(event, node) {
        event.preventDefault();
        
        if (this.onNodeContextMenu) {
            this.onNodeContextMenu(event, node);
        }
    }

    _handleNodeHover(event, node) {
        this.highlightConnections(node);
        
        if (this.onNodeHover) {
            this.onNodeHover(node);
        }
    }

    _handleNodeMouseOut(event, node) {
        this.clearHighlight();
        
        if (this.onNodeMouseOut) {
            this.onNodeMouseOut(node);
        }
    }

    // ===== Drag Handlers =====

    _dragstarted(event, node) {
        if (!event.active) this.simulation.alphaTarget(0.3).restart();
        node.fx = node.x;
        node.fy = node.y;
    }

    _dragged(event, node) {
        node.fx = event.x;
        node.fy = event.y;
    }

    _dragended(event, node) {
        if (!event.active) this.simulation.alphaTarget(0);
        node.fx = null;
        node.fy = null;
    }

    // ===== Public Methods =====

    /**
     * Select a node
     */
    selectNode(node) {
        // Deselect previous
        this.nodeElements.classed('selected', false);
        
        // Select new
        this.selectedNode = node;
        this.nodeElements.filter(d => d.id === node.id)
            .classed('selected', true);
    }

    /**
     * Expand/collapse a node
     */
    toggleExpandNode(node) {
        if (this.expandedNodes.has(node.id)) {
            this.expandedNodes.delete(node.id);
        } else {
            this.expandedNodes.add(node.id);
        }
        
        this.nodeElements.filter(d => d.id === node.id)
            .classed('collapsed', !this.expandedNodes.has(node.id));
    }

    /**
     * Highlight node connections
     */
    highlightConnections(node) {
        const connectedNodeIds = new Set([node.id]);
        
        this.links.forEach(link => {
            const sourceId = link.source.id || link.source;
            const targetId = link.target.id || link.target;
            
            if (sourceId === node.id) connectedNodeIds.add(targetId);
            if (targetId === node.id) connectedNodeIds.add(sourceId);
        });

        this.nodeElements.classed('dimmed', d => !connectedNodeIds.has(d.id));
        this.linkElements.classed('dimmed', d => 
            (d.source.id || d.source) !== node.id && 
            (d.target.id || d.target) !== node.id
        );
    }

    /**
     * Clear all highlights
     */
    clearHighlight() {
        this.nodeElements.classed('dimmed', false);
        this.linkElements.classed('dimmed', false);
    }

    /**
     * Zoom to a specific node
     */
    zoomToNode(node, scale = 1.5) {
        const x = -node.x * scale + this.options.width / 2;
        const y = -node.y * scale + this.options.height / 2;
        
        this.svg.transition().duration(750)
            .call(this.zoom.transform, d3.zoomIdentity.translate(x, y).scale(scale));
    }

    /**
     * Focus on a node (select + zoom)
     */
    focusNode(nodeId) {
        const node = this.nodes.find(n => n.id === nodeId);
        if (node) {
            this.selectNode(node);
            this.zoomToNode(node);
        }
    }

    /**
     * Add nodes and links dynamically
     */
    addData(newNodes, newLinks) {
        // Add new nodes
        newNodes.forEach(node => {
            if (!this.nodes.find(n => n.id === node.id)) {
                this.nodes.push(node);
            }
        });

        // Add new links
        newLinks.forEach(link => {
            const sourceId = link.source.id || link.source;
            const targetId = link.target.id || link.target;
            const exists = this.links.find(l => {
                const s = l.source.id || l.source;
                const t = l.target.id || l.target;
                return s === sourceId && t === targetId;
            });
            
            if (!exists) {
                this.links.push(link);
            }
        });

        this.render({ nodes: this.nodes, links: this.links });
    }

    /**
     * Reset view
     */
    resetView() {
        this.svg.transition().duration(750)
            .call(this.zoom.transform, d3.zoomIdentity);
    }

    /**
     * Zoom in
     */
    zoomIn() {
        this.svg.transition().duration(300)
            .call(this.zoom.scaleBy, 1.3);
    }

    /**
     * Zoom out
     */
    zoomOut() {
        this.svg.transition().duration(300)
            .call(this.zoom.scaleBy, 0.7);
    }

    /**
     * Export to PNG
     */
    exportPNG(filename = 'nks-call-graph.png') {
        const svgElement = this.svg.node();
        const svgData = new XMLSerializer().serializeToString(svgElement);
        
        const canvas = document.createElement('canvas');
        const ctx = canvas.getContext('2d');
        const img = new Image();
        
        canvas.width = this.options.width * 2;
        canvas.height = this.options.height * 2;
        
        // Fill background
        ctx.fillStyle = '#1a1a2e';
        ctx.fillRect(0, 0, canvas.width, canvas.height);
        
        img.onload = () => {
            ctx.drawImage(img, 0, 0, canvas.width, canvas.height);
            
            const link = document.createElement('a');
            link.download = filename;
            link.href = canvas.toDataURL('image/png');
            link.click();
        };
        
        img.src = 'data:image/svg+xml;base64,' + btoa(unescape(encodeURIComponent(svgData)));
    }

    /**
     * Export to SVG
     */
    exportSVG(filename = 'nks-call-graph.svg') {
        const svgElement = this.svg.node();
        const svgData = new XMLSerializer().serializeToString(svgElement);
        
        const blob = new Blob([svgData], { type: 'image/svg+xml' });
        const url = URL.createObjectURL(blob);
        
        const link = document.createElement('a');
        link.download = filename;
        link.href = url;
        link.click();
        
        URL.revokeObjectURL(url);
    }
}

// Export for use in other modules
if (typeof module !== 'undefined' && module.exports) {
    module.exports = NKSGraph;
}
