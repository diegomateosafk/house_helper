class ShoppingListManager {
    constructor() {
        this.currentList = null;
        this.searchQuery = '';
        this.searchResults = [];
    }

    async loadCurrentList() {
        // Try to get from storage first
        const stored = getFromStorage(STORAGE_KEYS.CURRENT_LIST);
        if (stored) {
            this.currentList = stored;
        }

        // Then fetch latest from server
        try {
            const lists = await shoppingListAPI.getRecent(1);
            if (lists.length > 0 && !lists[0].completed_at) {
                this.currentList = lists[0];
                saveToStorage(STORAGE_KEYS.CURRENT_LIST, this.currentList);
            }
        } catch (error) {
            console.error('Error loading shopping list:', error);
        }

        return this.currentList;
    }

    async generateFromRecipes(selectedRecipeIds, addToExisting = false) {
        const recipesData = selectedRecipeIds.map(id => ({
            recipe_id: id,
            servings: null // Use default servings
        }));

        const list = await shoppingListAPI.generate(recipesData, addToExisting);
        this.currentList = list;
        saveToStorage(STORAGE_KEYS.CURRENT_LIST, list);
        return list;
    }

    async toggleItemCheck(itemId) {
        if (!this.currentList) return;

        const result = await shoppingListAPI.toggleItem(this.currentList.id, itemId);
        
        // Update local state
        const item = this.currentList.items.find(i => i.id === itemId);
        if (item) {
            item.checked = result.checked;
            
            // Update counts
            this.currentList.checked_items = this.currentList.items.filter(i => i.checked).length;
            
            // Save to storage
            saveToStorage(STORAGE_KEYS.CURRENT_LIST, this.currentList);
        }

        return result;
    }

    async deleteItem(itemId) {
        if (!this.currentList) return;

        await shoppingListAPI.deleteItem(this.currentList.id, itemId);
        
        // Update local state
        this.currentList.items = this.currentList.items.filter(i => i.id !== itemId);
        this.currentList.total_items = this.currentList.items.length;
        this.currentList.checked_items = this.currentList.items.filter(i => i.checked).length;
        
        // Save to storage
        saveToStorage(STORAGE_KEYS.CURRENT_LIST, this.currentList);
    }

    async searchProducts(query) {
        if (!query) {
            this.searchResults = [];
            return [];
        }

        this.searchQuery = query;
        this.searchResults = await productAPI.search(query);
        return this.searchResults;
    }

    async addProductToList(productId) {
        if (!this.currentList) {
            // Create a new list if none exists
            const list = await shoppingListAPI.generate([], false);
            this.currentList = list;
        }

        const newItem = await shoppingListAPI.addItem(this.currentList.id, productId, 1);
        
        // Add to local state
        this.currentList.items.push(newItem);
        this.currentList.total_items = this.currentList.items.length;
        
        // Save to storage
        saveToStorage(STORAGE_KEYS.CURRENT_LIST, this.currentList);
        
        return newItem;
    }

    getProgress() {
        if (!this.currentList || this.currentList.total_items === 0) {
            return 0;
        }
        return Math.round((this.currentList.checked_items / this.currentList.total_items) * 100);
    }

    clearList() {
        this.currentList = null;
        saveToStorage(STORAGE_KEYS.CURRENT_LIST, null);
    }
}