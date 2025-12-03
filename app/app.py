import logging
from flask import Flask, request, jsonify
from auth import requires_auth
from datastore import DataStore

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = Flask(__name__)
store = DataStore()

@app.route('/items', methods=['GET'])
@requires_auth
def list_items():
    """List all to-do items."""
    logger.info("GET /items called by %s", request.remote_addr)
    return jsonify(store.get_all()), 200

@app.route('/items', methods=['POST'])
@requires_auth
def create_item():
    """Create a new to-do item. Expects JSON { "name": str }."""
    data = request.get_json() or {}
    logger.info("POST /items called by %s with data: %s", request.remote_addr, data)
    try:
        item = store.create(data['name'])
    except (KeyError, ValueError):
        logger.warning("POST /items invalid request from %s: %s", request.remote_addr, data)
        return jsonify({"error": "Invalid request"}), 400
    logger.info("Item created: %s", item)
    return jsonify(item), 201

@app.route('/items/<int:item_id>', methods=['PATCH'])
@requires_auth
def update_item(item_id):
    """Rename an existing item."""
    data = request.get_json() or {}
    logger.info("PATCH /items/%d called by %s with data: %s", item_id, request.remote_addr, data)
    try:
        item = store.update(item_id, data.get('name'))
    except KeyError:
        logger.warning("PATCH /items/%d not found for %s", item_id, request.remote_addr)
        return jsonify({"error": "Not found"}), 404
    logger.info("Item updated: %s", item)
    return jsonify(item), 200

@app.route('/items/<int:item_id>', methods=['DELETE'])
@requires_auth
def delete_item(item_id):
    """Delete an item by ID."""
    logger.info("DELETE /items/%d called by %s", item_id, request.remote_addr)
    try:
        store.delete(item_id)
    except KeyError:
        logger.warning("DELETE /items/%d not found for %s", item_id, request.remote_addr)
        return jsonify({"error": "Not found"}), 404
    logger.info("Item %d deleted", item_id)
    return '', 204

@app.route('/items/count', methods=['GET'])
@requires_auth
def count_items():
    """Return the number of items in the list."""
    count = len(store.get_all())
    logger.info("GET /items/count called by %s, count: %d", request.remote_addr, count)
    return jsonify({"count": count}), 200

@app.route('/items/search', methods=['GET'])
@requires_auth
def search_items():
    """Search to-do items by name substring (case-insensitive).
    
    Query parameters:
        q: Search term (optional). If omitted or empty, returns all items.
    """
    query = request.args.get('q', '')
    logger.info("GET /items/search called by %s with query: '%s'", request.remote_addr, query)
    return jsonify(store.search(query)), 200

if __name__ == '__main__':
    app.run(debug=True)
