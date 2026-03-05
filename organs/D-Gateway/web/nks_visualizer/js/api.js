/**
 * NKS API Client
 * Handles communication with NKS MCP Bridge
 */

class NKSApi {
    constructor(baseUrl = '') {
        this.baseUrl = baseUrl;
        this.connected = false;
    }

    /**
     * Check API connectivity
     */
    async checkConnection() {
        try {
            const response = await fetch(`${this.baseUrl}/api/nks/health`, {
                method: 'GET',
                headers: { 'Accept': 'application/json' }
            });
            this.connected = response.ok;
            return this.connected;
        } catch (error) {
            this.connected = false;
            return false;
        }
    }

    /**
     * Get call graph for a function
     * @param {string} functionName - Function name to start from
     * @param {number} depth - Depth of call graph (default: 2)
     * @param {string} direction - 'both', 'upstream', 'downstream'
     */
    async getCallGraph(functionName, depth = 2, direction = 'both') {
        try {
            const response = await fetch(`${this.baseUrl}/api/nks/call_graph`, {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ 
                    function_name: functionName, 
                    depth: depth,
                    direction: direction
                })
            });
            
            if (!response.ok) {
                throw new Error(`HTTP ${response.status}: ${response.statusText}`);
            }
            
            return await response.json();
        } catch (error) {
            console.error('Failed to get call graph:', error);
            // Return mock data for development
            return this._getMockCallGraph(functionName, depth);
        }
    }

    /**
     * Search for entities
     * @param {string} query - Search query
     * @param {string} type - Entity type filter (optional)
     * @param {number} limit - Max results (default: 20)
     */
    async searchEntities(query, type = null, limit = 20) {
        try {
            const params = new URLSearchParams({
                q: query,
                limit: limit.toString()
            });
            
            if (type) {
                params.append('type', type);
            }
            
            const response = await fetch(`${this.baseUrl}/api/nks/search?${params}`, {
                method: 'GET',
                headers: { 'Accept': 'application/json' }
            });
            
            if (!response.ok) {
                throw new Error(`HTTP ${response.status}: ${response.statusText}`);
            }
            
            return await response.json();
        } catch (error) {
            console.error('Failed to search entities:', error);
            // Return mock data for development
            return this._getMockSearchResults(query);
        }
    }

    /**
     * Get entity details
     * @param {string} entityId - Entity ID
     */
    async getEntityDetails(entityId) {
        try {
            const response = await fetch(`${this.baseUrl}/api/nks/entity/${encodeURIComponent(entityId)}`, {
                method: 'GET',
                headers: { 'Accept': 'application/json' }
            });
            
            if (!response.ok) {
                throw new Error(`HTTP ${response.status}: ${response.statusText}`);
            }
            
            return await response.json();
        } catch (error) {
            console.error('Failed to get entity details:', error);
            // Return mock data for development
            return this._getMockEntityDetails(entityId);
        }
    }

    /**
     * Get entity source code
     * @param {string} entityId - Entity ID
     */
    async getEntitySource(entityId) {
        try {
            const response = await fetch(`${this.baseUrl}/api/nks/entity/${encodeURIComponent(entityId)}/source`, {
                method: 'GET',
                headers: { 'Accept': 'application/json' }
            });
            
            if (!response.ok) {
                throw new Error(`HTTP ${response.status}: ${response.statusText}`);
            }
            
            return await response.json();
        } catch (error) {
            console.error('Failed to get entity source:', error);
            return { source: '// Source not available' };
        }
    }

    /**
     * Get statistics
     */
    async getStats() {
        try {
            const response = await fetch(`${this.baseUrl}/api/nks/stats`, {
                method: 'GET',
                headers: { 'Accept': 'application/json' }
            });
            
            if (!response.ok) {
                throw new Error(`HTTP ${response.status}: ${response.statusText}`);
            }
            
            return await response.json();
        } catch (error) {
            console.error('Failed to get stats:', error);
            return { entities: 0, relations: 0 };
        }
    }

    // ===== Mock Data for Development =====
    
    _getMockCallGraph(functionName, depth) {
        const nodes = [
            { id: 'main', name: 'main', type: 'entry', file: 'app.py', line: 10 },
            { id: 'process_request', name: 'process_request', type: 'function', file: 'api/handlers.py', line: 25 },
            { id: 'validate_input', name: 'validate_input', type: 'function', file: 'api/validation.py', line: 15 },
            { id: 'query_db', name: 'query_db', type: 'function', file: 'db/queries.py', line: 42 },
            { id: 'format_response', name: 'format_response', type: 'function', file: 'api/formatters.py', line: 30 },
            { id: 'check_auth', name: 'check_auth', type: 'function', file: 'auth/middleware.py', line: 18 },
            { id: 'UserService', name: 'UserService', type: 'class', file: 'services/user.py', line: 8 },
            { id: 'get_user', name: 'get_user', type: 'method', file: 'services/user.py', line: 25 },
            { id: 'save_user', name: 'save_user', type: 'method', file: 'services/user.py', line: 45 },
            { id: 'log_request', name: 'log_request', type: 'function', file: 'utils/logging.py', line: 12 }
        ];

        const links = [
            { source: 'main', target: 'process_request', calls: 1 },
            { source: 'process_request', target: 'validate_input', calls: 1 },
            { source: 'process_request', target: 'check_auth', calls: 1 },
            { source: 'process_request', target: 'query_db', calls: 2 },
            { source: 'process_request', target: 'format_response', calls: 1 },
            { source: 'process_request', target: 'log_request', calls: 1 },
            { source: 'query_db', target: 'UserService', calls: 1 },
            { source: 'UserService', target: 'get_user', calls: 5 },
            { source: 'UserService', target: 'save_user', calls: 2 },
            { source: 'check_auth', target: 'get_user', calls: 1 }
        ];

        // Add more nodes if depth > 2
        if (depth > 2) {
            nodes.push(
                { id: 'db_connect', name: 'db_connect', type: 'function', file: 'db/connection.py', line: 8 },
                { id: 'execute_query', name: 'execute_query', type: 'function', file: 'db/connection.py', line: 25 }
            );
            links.push(
                { source: 'query_db', target: 'db_connect', calls: 1 },
                { source: 'query_db', target: 'execute_query', calls: 3 }
            );
        }

        return { nodes, links };
    }

    _getMockSearchResults(query) {
        const allEntities = [
            { id: 'process_request', name: 'process_request', type: 'function', file: 'api/handlers.py' },
            { id: 'process_payment', name: 'process_payment', type: 'function', file: 'api/payments.py' },
            { id: 'process_queue', name: 'process_queue', type: 'function', file: 'workers/queue.py' },
            { id: 'Product', name: 'Product', type: 'class', file: 'models/product.py' },
            { id: 'ProductService', name: 'ProductService', type: 'class', file: 'services/product.py' },
            { id: 'get_products', name: 'get_products', type: 'function', file: 'api/products.py' },
            { id: 'update_product', name: 'update_product', type: 'function', file: 'api/products.py' },
            { id: 'User', name: 'User', type: 'class', file: 'models/user.py' },
            { id: 'UserService', name: 'UserService', type: 'class', file: 'services/user.py' },
            { id: 'get_user', name: 'get_user', type: 'method', file: 'services/user.py' },
            { id: 'create_user', name: 'create_user', type: 'function', file: 'api/users.py' },
            { id: 'validate_user', name: 'validate_user', type: 'function', file: 'api/validation.py' }
        ];

        const lowerQuery = query.toLowerCase();
        return allEntities.filter(e => 
            e.name.toLowerCase().includes(lowerQuery) ||
            e.file.toLowerCase().includes(lowerQuery)
        ).slice(0, 20);
    }

    _getMockEntityDetails(entityId) {
        const details = {
            id: entityId,
            name: entityId,
            type: 'function',
            file: 'api/handlers.py',
            line: 25,
            docstring: 'Process an incoming request and return a response.',
            signature: 'def process_request(request: Request) -> Response:',
            parameters: [
                { name: 'request', type: 'Request', default: null }
            ],
            returns: 'Response',
            complexity: 12,
            lines_of_code: 45,
            callers: ['main', 'handle_api_request'],
            callees: ['validate_input', 'query_db', 'format_response', 'check_auth', 'log_request'],
            tags: ['api', 'request-handler']
        };

        if (entityId === 'UserService' || entityId.includes('Service')) {
            details.type = 'class';
            details.signature = 'class UserService:';
        } else if (entityId.includes('_')) {
            const parts = entityId.split('_');
            if (parts[0] === 'get' || parts[0] === 'set' || parts[0] === 'save' || parts[0] === 'update') {
                details.type = 'method';
            }
        }

        return details;
    }
}

// Export for use in other modules
if (typeof module !== 'undefined' && module.exports) {
    module.exports = NKSApi;
}
