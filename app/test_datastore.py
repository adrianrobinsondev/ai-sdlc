"""Unit tests for DataStore class (all CRUD + search operations)."""
import pytest
from datastore import DataStore


class TestDataStoreCreate:
    """Tests for DataStore.create() method."""
    
    def test_create_single_item(self):
        """Test creating a single item."""
        store = DataStore()
        item = store.create("Buy milk")
        
        assert item["id"] == 1
        assert item["name"] == "Buy milk"
    
    def test_create_multiple_items_increment_ids(self):
        """Test that IDs increment correctly when creating multiple items."""
        store = DataStore()
        item1 = store.create("First task")
        item2 = store.create("Second task")
        item3 = store.create("Third task")
        
        assert item1["id"] == 1
        assert item2["id"] == 2
        assert item3["id"] == 3
    
    def test_create_empty_name_raises_error(self):
        """Test that creating an item with empty name raises ValueError."""
        store = DataStore()
        with pytest.raises(ValueError, match="Name required"):
            store.create("")
    
    def test_create_none_name_raises_error(self):
        """Test that creating an item with None name raises ValueError."""
        store = DataStore()
        with pytest.raises(ValueError, match="Name required"):
            store.create(None)
    
    def test_create_item_is_persisted(self):
        """Test that created items are stored in the datastore."""
        store = DataStore()
        store.create("Task 1")
        store.create("Task 2")
        
        all_items = store.get_all()
        assert len(all_items) == 2
        assert all_items[0]["name"] == "Task 1"
        assert all_items[1]["name"] == "Task 2"


class TestDataStoreRead:
    """Tests for DataStore.get_all() method."""
    
    def test_get_all_empty_store(self):
        """Test getting all items from an empty store."""
        store = DataStore()
        items = store.get_all()
        
        assert items == []
        assert isinstance(items, list)
    
    def test_get_all_returns_list(self):
        """Test that get_all returns a list."""
        store = DataStore()
        store.create("Task 1")
        store.create("Task 2")
        
        items = store.get_all()
        assert isinstance(items, list)
        assert len(items) == 2
    
    def test_get_all_returns_all_items(self):
        """Test that get_all returns all created items."""
        store = DataStore()
        store.create("Task 1")
        store.create("Task 2")
        store.create("Task 3")
        
        items = store.get_all()
        assert len(items) == 3
        names = [item["name"] for item in items]
        assert "Task 1" in names
        assert "Task 2" in names
        assert "Task 3" in names
    
    def test_get_all_preserves_item_structure(self):
        """Test that get_all returns items with id and name."""
        store = DataStore()
        store.create("Test task")
        
        items = store.get_all()
        item = items[0]
        
        assert "id" in item
        assert "name" in item
        assert item["id"] == 1
        assert item["name"] == "Test task"


class TestDataStoreUpdate:
    """Tests for DataStore.update() method."""
    
    def test_update_existing_item(self):
        """Test updating an existing item's name."""
        store = DataStore()
        store.create("Old name")
        
        updated = store.update(1, "New name")
        
        assert updated["id"] == 1
        assert updated["name"] == "New name"
    
    def test_update_persists_change(self):
        """Test that update changes are persisted."""
        store = DataStore()
        store.create("Old name")
        store.update(1, "New name")
        
        items = store.get_all()
        assert items[0]["name"] == "New name"
    
    def test_update_nonexistent_item_raises_keyerror(self):
        """Test that updating a non-existent item raises KeyError."""
        store = DataStore()
        with pytest.raises(KeyError, match="Item 999 not found"):
            store.update(999, "New name")
    
    def test_update_empty_name(self):
        """Test that updating with empty name keeps original."""
        store = DataStore()
        store.create("Original name")
        
        updated = store.update(1, "")
        
        assert updated["name"] == "Original name"
    
    def test_update_none_name(self):
        """Test that updating with None name keeps original."""
        store = DataStore()
        store.create("Original name")
        
        updated = store.update(1, None)
        
        assert updated["name"] == "Original name"
    
    def test_update_multiple_items_independently(self):
        """Test updating multiple items independently."""
        store = DataStore()
        store.create("Item 1")
        store.create("Item 2")
        store.create("Item 3")
        
        store.update(1, "Updated 1")
        store.update(3, "Updated 3")
        
        items = store.get_all()
        names = {item["id"]: item["name"] for item in items}
        
        assert names[1] == "Updated 1"
        assert names[2] == "Item 2"  # unchanged
        assert names[3] == "Updated 3"


class TestDataStoreDelete:
    """Tests for DataStore.delete() method."""
    
    def test_delete_existing_item(self):
        """Test deleting an existing item."""
        store = DataStore()
        store.create("Task to delete")
        
        store.delete(1)
        
        items = store.get_all()
        assert len(items) == 0
    
    def test_delete_nonexistent_item_raises_keyerror(self):
        """Test that deleting a non-existent item raises KeyError."""
        store = DataStore()
        with pytest.raises(KeyError, match="Item 999 not found"):
            store.delete(999)
    
    def test_delete_from_multiple_items(self):
        """Test deleting one item from multiple items."""
        store = DataStore()
        store.create("Item 1")
        store.create("Item 2")
        store.create("Item 3")
        
        store.delete(2)
        
        items = store.get_all()
        assert len(items) == 2
        assert all(item["id"] != 2 for item in items)
    
    def test_delete_does_not_affect_other_items(self):
        """Test that deleting one item doesn't affect others."""
        store = DataStore()
        store.create("Keep this")
        store.create("Delete this")
        store.create("Keep this too")
        
        store.delete(2)
        
        items = store.get_all()
        names = [item["name"] for item in items]
        assert "Keep this" in names
        assert "Keep this too" in names
        assert "Delete this" not in names
    
    def test_delete_returns_none(self):
        """Test that delete returns None."""
        store = DataStore()
        store.create("Item")
        
        result = store.delete(1)
        
        assert result is None


class TestDataStoreSearch:
    """Tests for DataStore.search() method."""
    
    def test_search_empty_query_returns_all(self):
        """Test that empty query returns all items."""
        store = DataStore()
        store.create("Buy milk")
        store.create("Walk dog")
        store.create("Write code")
        
        results = store.search("")
        
        assert len(results) == 3
    
    def test_search_none_query_returns_all(self):
        """Test that None query returns all items."""
        store = DataStore()
        store.create("Buy milk")
        store.create("Walk dog")
        
        results = store.search(None)
        
        assert len(results) == 2
    
    def test_search_exact_match(self):
        """Test searching for exact item name."""
        store = DataStore()
        store.create("Buy milk")
        store.create("Walk dog")
        store.create("Write code")
        
        results = store.search("Buy milk")
        
        assert len(results) == 1
        assert results[0]["name"] == "Buy milk"
    
    def test_search_partial_match(self):
        """Test searching for partial substring."""
        store = DataStore()
        store.create("Buy milk")
        store.create("Walk dog")
        store.create("Buy groceries")
        
        results = store.search("Buy")
        
        assert len(results) == 2
        names = [item["name"] for item in results]
        assert "Buy milk" in names
        assert "Buy groceries" in names
    
    def test_search_case_insensitive(self):
        """Test that search is case-insensitive."""
        store = DataStore()
        store.create("Buy Milk")
        store.create("Walk Dog")
        store.create("Write CODE")
        
        results_lower = store.search("buy")
        results_upper = store.search("BUY")
        results_mixed = store.search("bUy")
        
        assert len(results_lower) == 1
        assert len(results_upper) == 1
        assert len(results_mixed) == 1
        assert results_lower[0]["name"] == "Buy Milk"
    
    def test_search_no_matches(self):
        """Test searching for non-existent substring."""
        store = DataStore()
        store.create("Buy milk")
        store.create("Walk dog")
        
        results = store.search("xyz")
        
        assert results == []
    
    def test_search_empty_store(self):
        """Test searching in empty store."""
        store = DataStore()
        
        results = store.search("anything")
        
        assert results == []
    
    def test_search_multiple_matches(self):
        """Test searching that returns multiple matches."""
        store = DataStore()
        store.create("task")
        store.create("my task")
        store.create("task list")
        store.create("tasks to do")
        
        results = store.search("task")
        
        assert len(results) == 4
    
    def test_search_returns_item_structure(self):
        """Test that search returns items with correct structure."""
        store = DataStore()
        store.create("Test item")
        
        results = store.search("Test")
        
        assert len(results) == 1
        item = results[0]
        assert "id" in item
        assert "name" in item
        assert isinstance(item["id"], int)
        assert isinstance(item["name"], str)


class TestDataStoreIntegration:
    """Integration tests for DataStore with multiple operations."""
    
    def test_full_workflow_create_read_update_delete(self):
        """Test a full CRUD workflow."""
        store = DataStore()
        
        # Create
        item = store.create("Buy milk")
        assert item["id"] == 1
        
        # Read
        items = store.get_all()
        assert len(items) == 1
        
        # Update
        updated = store.update(1, "Buy organic milk")
        assert updated["name"] == "Buy organic milk"
        
        # Verify update
        items = store.get_all()
        assert items[0]["name"] == "Buy organic milk"
        
        # Delete
        store.delete(1)
        items = store.get_all()
        assert len(items) == 0
    
    def test_create_search_update_workflow(self):
        """Test creating, searching, and updating items."""
        store = DataStore()
        store.create("Buy milk")
        store.create("Buy eggs")
        store.create("Walk dog")
        
        # Search for items
        results = store.search("Buy")
        assert len(results) == 2
        
        # Update one of the search results
        store.update(results[0]["id"], "Buy fresh milk")
        
        # Verify update in search
        results = store.search("fresh")
        assert len(results) == 1
        assert results[0]["name"] == "Buy fresh milk"
    
    def test_multiple_instances_independent(self):
        """Test that multiple DataStore instances are independent."""
        store1 = DataStore()
        store2 = DataStore()
        
        store1.create("Task in store 1")
        store2.create("Task in store 2")
        
        items1 = store1.get_all()
        items2 = store2.get_all()
        
        assert len(items1) == 1
        assert len(items2) == 1
        assert items1[0]["name"] == "Task in store 1"
        assert items2[0]["name"] == "Task in store 2"
