// House Helper Alpine.js Application
function houseHelper() {
    return {
        // API Configuration
        API_URL: 'http://localhost:8000/api/v1',
        
        // State
        activeTab: 'recipes',
        loading: false,
        
        // Recipes
        recipes: [],
        showRecipeForm: false,
        editingRecipe: null,
        recipeForm: {
            name: '',
            instructions: '',
            servings: 4,
            prep_time_minutes: null,
            cook_time_minutes: null,
            ingredients: []
        },
        
        // Recipe ingredients search
        ingredientSearch: '',
        ingredientQuantity: 100,
        selectedIngredient: null,
        searchResults: [],
        showIngredientSearch: false,
        
        // Shopping List
        selectedRecipes: [],
        currentList: null,
        
        // Manual item addition
        manualItemSearch: '',
        manualItemQuantity: 100,
        selectedManualProduct: null,
        manualSearchResults: [],
        showManualSearch: false,
        
        // Product search
        productSearchQuery: '',
        productSearchResults: [],
        
        // Initialize
        async init() {
            await this.loadRecipes();
            await this.loadCurrentShoppingList();
        },
        
        // ============ RECIPES ============
        
        async loadRecipes() {
            try {
                const response = await fetch(`${this.API_URL}/recipes`);
                const data = await response.json();
                this.recipes = data.recipes || [];
            } catch (error) {
                console.error('Error loading recipes:', error);
                this.showError('Error al cargar recetas');
            }
        },
        
        resetRecipeForm() {
            this.recipeForm = {
                name: '',
                instructions: '',
                servings: 4,
                prep_time_minutes: null,
                cook_time_minutes: null,
                ingredients: []
            };
            this.ingredientSearch = '';
            this.ingredientQuantity = 100;
            this.selectedIngredient = null;
            this.searchResults = [];
        },
        
        async searchProducts(query) {
            if (!query || query.length < 2) {
                this.searchResults = [];
                return;
            }
            
            try {
                const response = await fetch(`${this.API_URL}/products/search?q=${encodeURIComponent(query)}&limit=10`);
                const data = await response.json();
                this.searchResults = data.data || [];
            } catch (error) {
                console.error('Error searching products:', error);
            }
        },
        
        selectIngredient(product) {
            this.selectedIngredient = product;
            this.ingredientSearch = product.name;
            this.showIngredientSearch = false;
            this.searchResults = [];
        },
        
        addIngredient() {
            if (!this.selectedIngredient || !this.ingredientQuantity) return;
            
            // Check if already added
            const exists = this.recipeForm.ingredients.find(i => i.product_id === this.selectedIngredient.id);
            if (exists) {
                alert('Este producto ya está en la receta');
                return;
            }
            
            this.recipeForm.ingredients.push({
                product_id: this.selectedIngredient.id,
                quantity: this.ingredientQuantity,
                product: this.selectedIngredient
            });
            
            // Reset
            this.ingredientSearch = '';
            this.ingredientQuantity = 100;
            this.selectedIngredient = null;
            this.searchResults = [];
        },
        
        async saveRecipe() {
            this.loading = true;
            
            try {
                const payload = {
                    name: this.recipeForm.name,
                    instructions: this.recipeForm.instructions || null,
                    servings: this.recipeForm.servings || 4,
                    prep_time_minutes: this.recipeForm.prep_time_minutes || null,
                    cook_time_minutes: this.recipeForm.cook_time_minutes || null,
                    ingredients: this.recipeForm.ingredients.map(i => ({
                        product_id: i.product_id,
                        quantity: i.quantity,
                        notes: i.notes || null
                    }))
                };
                
                let response;
                if (this.editingRecipe) {
                    response = await fetch(`${this.API_URL}/recipes/${this.editingRecipe.id}`, {
                        method: 'PUT',
                        headers: { 'Content-Type': 'application/json' },
                        body: JSON.stringify(payload)
                    });
                } else {
                    response = await fetch(`${this.API_URL}/recipes`, {
                        method: 'POST',
                        headers: { 'Content-Type': 'application/json' },
                        body: JSON.stringify(payload)
                    });
                }
                
                if (!response.ok) {
                    const error = await response.json();
                    throw new Error(error.detail || 'Error al guardar receta');
                }
                
                await this.loadRecipes();
                this.showRecipeForm = false;
                this.resetRecipeForm();
                this.editingRecipe = null;
                
            } catch (error) {
                console.error('Error saving recipe:', error);
                alert(error.message || 'Error al guardar la receta');
            } finally {
                this.loading = false;
            }
        },
        
        editRecipe(recipe) {
            this.editingRecipe = recipe;
            this.recipeForm = {
                name: recipe.name,
                instructions: recipe.instructions,
                servings: recipe.servings,
                prep_time_minutes: recipe.prep_time_minutes,
                cook_time_minutes: recipe.cook_time_minutes,
                ingredients: recipe.ingredients.map(i => ({
                    product_id: i.product_id,
                    quantity: i.quantity,
                    notes: i.notes,
                    product: i.product
                }))
            };
            this.showRecipeForm = true;
        },
        
        async deleteRecipe(recipeId) {
            if (!confirm('¿Estás seguro de eliminar esta receta?')) return;
            
            this.loading = true;
            try {
                const response = await fetch(`${this.API_URL}/recipes/${recipeId}`, {
                    method: 'DELETE'
                });
                
                if (!response.ok) {
                    throw new Error('Error al eliminar receta');
                }
                
                await this.loadRecipes();
                // Remove from selected if it was selected
                this.selectedRecipes = this.selectedRecipes.filter(id => id !== recipeId);
                
            } catch (error) {
                console.error('Error deleting recipe:', error);
                alert('Error al eliminar la receta');
            } finally {
                this.loading = false;
            }
        },
        
        toggleRecipeSelection(recipeId) {
            const index = this.selectedRecipes.indexOf(recipeId);
            if (index > -1) {
                this.selectedRecipes.splice(index, 1);
            } else {
                this.selectedRecipes.push(recipeId);
            }
        },
        
        // ============ SHOPPING LIST ============
        
        async generateShoppingList() {
            if (this.selectedRecipes.length === 0) {
                alert('Selecciona al menos una receta');
                return;
            }
            
            this.loading = true;
            try {
                const recipeIds = this.selectedRecipes.join(',');
                const response = await fetch(`${this.API_URL}/shopping-lists/generate?recipe_ids=${recipeIds}`, {
                    method: 'POST'
                });
                
                if (!response.ok) {
                    const error = await response.json();
                    throw new Error(error.detail || 'Error al generar lista');
                }
                
                const data = await response.json();
                this.currentList = data;
                this.selectedRecipes = [];
                this.activeTab = 'shopping';
                
                // Clear recipe selections
                document.querySelectorAll('input[type="checkbox"]').forEach(cb => {
                    if (cb.value && this.recipes.find(r => r.id === cb.value)) {
                        cb.checked = false;
                    }
                });
                
            } catch (error) {
                console.error('Error generating shopping list:', error);
                alert(error.message || 'Error al generar lista de compra');
            } finally {
                this.loading = false;
            }
        },
        
        async loadCurrentShoppingList() {
            try {
                const response = await fetch(`${this.API_URL}/shopping-lists?limit=1`);
                const data = await response.json();
                if (data && data.length > 0) {
                    this.currentList = data[0];
                }
            } catch (error) {
                console.error('Error loading shopping list:', error);
            }
        },
        
        async toggleItemCheck(itemId) {
            try {
                const response = await fetch(
                    `${this.API_URL}/shopping-lists/${this.currentList.id}/items/${itemId}/check`,
                    { method: 'PUT' }
                );
                
                if (!response.ok) {
                    throw new Error('Error al actualizar item');
                }
                
                const data = await response.json();
                
                // Update local state
                const item = this.currentList.items.find(i => i.id === itemId);
                if (item) {
                    item.checked = data.checked;
                    // Update counters
                    this.currentList.checked_items = this.currentList.items.filter(i => i.checked).length;
                }
                
            } catch (error) {
                console.error('Error toggling item:', error);
                alert('Error al actualizar el item');
            }
        },
        
        // Manual item addition
        async searchProductsForManual(query) {
            if (!query || query.length < 2) {
                this.manualSearchResults = [];
                return;
            }
            
            try {
                const response = await fetch(`${this.API_URL}/products/search?q=${encodeURIComponent(query)}&limit=10`);
                const data = await response.json();
                this.manualSearchResults = data.data || [];
            } catch (error) {
                console.error('Error searching products:', error);
            }
        },
        
        selectManualProduct(product) {
            this.selectedManualProduct = product;
            this.manualItemSearch = product.name;
            this.showManualSearch = false;
            this.manualSearchResults = [];
        },
        
        async addManualItem() {
            if (!this.selectedManualProduct || !this.manualItemQuantity || !this.currentList) return;
            
            this.loading = true;
            try {
                const response = await fetch(`${this.API_URL}/shopping-lists/${this.currentList.id}/items`, {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({
                        product_id: this.selectedManualProduct.id,
                        quantity: this.manualItemQuantity
                    })
                });
                
                if (!response.ok) {
                    const error = await response.json();
                    throw new Error(error.detail || 'Error al añadir producto');
                }
                
                // Reload the shopping list
                const listResponse = await fetch(`${this.API_URL}/shopping-lists/${this.currentList.id}`);
                this.currentList = await listResponse.json();
                
                // Reset
                this.manualItemSearch = '';
                this.manualItemQuantity = 100;
                this.selectedManualProduct = null;
                this.manualSearchResults = [];
                
            } catch (error) {
                console.error('Error adding manual item:', error);
                alert(error.message || 'Error al añadir producto');
            } finally {
                this.loading = false;
            }
        },
        
        // ============ PRODUCT SEARCH ============
        
        async searchAllProducts() {
            if (!this.productSearchQuery || this.productSearchQuery.length < 2) {
                this.productSearchResults = [];
                return;
            }
            
            this.loading = true;
            try {
                const response = await fetch(
                    `${this.API_URL}/products/search?q=${encodeURIComponent(this.productSearchQuery)}&limit=20`
                );
                const data = await response.json();
                this.productSearchResults = data.data || [];
            } catch (error) {
                console.error('Error searching all products:', error);
            } finally {
                this.loading = false;
            }
        },
        
        // ============ UTILITIES ============
        
        showError(message) {
            alert(message);
        }
    };
}