class DataStore:
    """In-memory store for to-do items."""
    def __init__(self):
        self._items = {}
        self._next = 1

    def get_all(self):
        return list(self._items.values())

    def create(self, name):
        if not name:
            raise ValueError("Name required")
        item = { "id": self._next, "name": name }
        self._items[self._next] = item
        self._next += 1
        return item

    def update(self, item_id, new_name):
        item = self._items.get(item_id)
        if item is None:
            raise KeyError(f"Item {item_id} not found")
        if new_name:
            item["name"] = new_name
        return item

    def delete(self, item_id: int) -> None:
        """Remove an item or raise KeyError."""
        if item_id not in self._items:
            # ← this will be caught higher up and turned into a 500
            raise KeyError(f"Item {item_id} not found")
        del self._items[item_id]

    def search(self, query):
        """Search items by name substring (case-insensitive).
        
        Args:
            query: Search term. If empty or None, returns all items.
            
        Returns:
            List of items whose name contains the query (case-insensitive).
        """
        if not query:
            return self.get_all()
        
        query_lower = query.lower()
        return [item for item in self._items.values() 
                if query_lower in item["name"].lower()]
