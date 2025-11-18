// House Helper Alpine.js Application v2
function houseHelper() {
    return {
        // API Configuration
        API_URL: 'http://localhost:8000/api/v1',
        
        // State
        activeTab: 'recipes',
        loading: false,
        
        // Household
        householdCode: null,
        showHouseholdSetup: false,
        joiningCode: '',
        
        // Recipes
        recipes: [],
        recipeSearchQuery: '',
        filteredRecipes: [],
        showRecipeForm: false,
        showRecipeDetails: false,
        viewingRecipe: null,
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
        recipeServings: {}, // Store adjusted servings for each recipe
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
        
        // Meal Planning
        currentWeekStart: null,
        weekDays: [],
        mealPlans: [],
        showMealPlanModal: false,
        selectedPlanDate: null,
        planRecipeSearch: '',
        planRecipeResults: [],
        
        // Initialize
        async init() {
            // Check for household code
            this.householdCode = localStorage.getItem('household_code');
            
            if (!this.householdCode) {
                this.showHouseholdSetup = true;
                return;
            }
            
            // Load app data
            await this.loadRecipes();
            await this.loadCurrentShoppingList();
            this.initMealPlanning();
        },
        
        // ============ HOUSEHOLD ============
        
        async createHousehold() {
            try {
                const response = await fetch(`${this.API_URL}/household/create`, {
                    method: 'POST',
                    headers: {
                        'Content-Type': 'application/json'
                    }
                });
                
                if (response.ok) {
                    const data = await response.json();
                    this.householdCode = data.code;
                    localStorage.setItem('household_code', data.code);
                    this.showHouseholdSetup = false;
                    await this.init(); // Reload app
                }
            } catch (error) {
                console.error('Error creating household:', error);
                this.showError('Error al crear hogar');
            }
        },
        
        async joinHousehold() {
            if (!this.joiningCode) return;
            
            try {
                const response = await fetch(`${this.API_URL}/household/join?code=${this.joiningCode}`, {
                    method: 'POST',
                    headers: {
                        'Content-Type': 'application/json'
                    }
                });
                
                if (response.ok) {
                    const data = await response.json();
                    this.householdCode = data.code;
                    localStorage.setItem('household_code', data.code);
                    this.showHouseholdSetup = false;
                    await this.init(); // Reload app
                } else if (response.status === 404) {
                    this.showError('Código no encontrado');
                }
            } catch (error) {
                console.error('Error joining household:', error);
                this.showError('Error al unirse al hogar');
            }
        },
        
        getApiHeaders() {
            return {
                'Content-Type': 'application/json',
                'X-Household-Code': this.householdCode
            };
        },
        
        // ============ RECIPES ============
        
        async loadRecipes() {
            try {
                const response = await fetch(`${this.API_URL}/recipes`, {
                    headers: this.getApiHeaders()
                });
                
                if (!response.ok) {
                    const error = await response.json().catch(() => ({ detail: 'Error al cargar recetas' }));
                    throw new Error(error.detail || 'Error al cargar recetas');
                }
                
                const data = await response.json();
                this.recipes = data.recipes || [];
                this.searchRecipes(); // Apply any existing search
            } catch (error) {
                console.error('Error loading recipes:', error);
                this.showError('Error al cargar recetas');
            }
        },
        
        searchRecipes() {
            if (!this.recipeSearchQuery) {
                this.filteredRecipes = this.recipes;
                return;
            }
            
            const query = this.recipeSearchQuery.toLowerCase();
            this.filteredRecipes = this.recipes.filter(recipe => {
                // Search in recipe name
                if (recipe.name.toLowerCase().includes(query)) return true;
                
                // Search in ingredients
                return recipe.ingredients.some(ing => 
                    ing.product.name.toLowerCase().includes(query)
                );
            });
        },
        
        viewRecipeDetails(recipe) {
            this.viewingRecipe = recipe;
            this.showRecipeDetails = true;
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
                const response = await fetch(`${this.API_URL}/products/search?q=${encodeURIComponent(query)}&limit=10`, {
                    headers: this.getApiHeaders()
                });
                
                if (!response.ok) {
                    console.error('Product search failed:', response.status);
                    this.searchResults = [];
                    return;
                }
                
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
                        headers: this.getApiHeaders(),
                        body: JSON.stringify(payload)
                    });
                } else {
                    response = await fetch(`${this.API_URL}/recipes`, {
                        method: 'POST',
                        headers: this.getApiHeaders(),
                        body: JSON.stringify(payload)
                    });
                }
                
                if (!response.ok) {
                    const error = await response.json();
                    throw new Error(error.detail || 'Error al guardar receta');
                }
                
                await this.loadRecipes();
                this.searchRecipes(); // Refresh search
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
                    method: 'DELETE',
                    headers: this.getApiHeaders()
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
                delete this.recipeServings[recipeId]; // Remove servings adjustment
            } else {
                this.selectedRecipes.push(recipeId);
                // Initialize with recipe's default servings
                const recipe = this.recipes.find(r => r.id === recipeId);
                if (recipe) {
                    this.recipeServings[recipeId] = recipe.servings;
                }
            }
        },
        
        adjustServings(recipeId, change) {
            if (!this.recipeServings[recipeId]) {
                const recipe = this.recipes.find(r => r.id === recipeId);
                this.recipeServings[recipeId] = recipe ? recipe.servings : 4;
            }
            
            const newServings = this.recipeServings[recipeId] + change;
            if (newServings >= 1 && newServings <= 20) {
                this.recipeServings[recipeId] = newServings;
            }
        },
        
        getRecipeServings(recipeId) {
            if (this.recipeServings[recipeId]) {
                return this.recipeServings[recipeId];
            }
            const recipe = this.recipes.find(r => r.id === recipeId);
            return recipe ? recipe.servings : 4;
        },
        
        // ============ SHOPPING LIST ============
        
        async generateShoppingList(addToExisting = false) {
            if (this.selectedRecipes.length === 0) {
                alert('Selecciona al menos una receta');
                return;
            } else if (addToExisting === null) {
                addToExisting = false; // No current list, create new
            }
            
            this.loading = true;
            try {
                // Build request with serving adjustments
                const recipesData = this.selectedRecipes.map(recipeId => ({
                    recipe_id: recipeId,
                    servings: this.recipeServings[recipeId] || null
                }));
                
                const response = await fetch(`${this.API_URL}/shopping-lists/generate`, {
                    method: 'POST',
                    headers: this.getApiHeaders(),
                    body: JSON.stringify({ 
                        recipes: recipesData,
                        add_to_existing: addToExisting
                    })
                });
                
                if (!response.ok) {
                    const error = await response.json();
                    throw new Error(error.detail || 'Error al generar lista');
                }
                
                const data = await response.json();
                this.currentList = data;
                this.selectedRecipes = [];
                this.recipeServings = {}; // Clear servings
                this.activeTab = 'shopping';
                
            } catch (error) {
                console.error('Error generating shopping list:', error);
                alert(error.message || 'Error al generar lista de compra');
            } finally {
                this.loading = false;
            }
        },
        
        async loadCurrentShoppingList() {
            try {
                const response = await fetch(`${this.API_URL}/shopping-lists?limit=1`, {
                    headers: this.getApiHeaders()
                });
                
                if (!response.ok) {
                    console.error('Failed to load shopping list:', response.status);
                    this.currentList = null;
                    return;
                }
                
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
                    { 
                        method: 'PUT',
                        headers: this.getApiHeaders()
                    }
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
        
        async clearShoppingList() {
            if (!this.currentList || !this.currentList.items || this.currentList.items.length === 0) {
                alert('La lista ya está vacía');
                return;
            }
            
            if (!confirm('¿Eliminar TODOS los productos de la lista de compra?\n\nEsta acción no se puede deshacer.')) return;
            
            try {
                // Delete all items from the current shopping list
                for (const item of this.currentList.items) {
                    await fetch(`${this.API_URL}/shopping-lists/${this.currentList.id}/items/${item.id}`, {
                        method: 'DELETE',
                        headers: this.getApiHeaders()
                    });
                }
                
                // Reload shopping list
                await this.loadCurrentShoppingList();
                alert('Lista de compra limpiada');
                
            } catch (error) {
                console.error('Error clearing shopping list:', error);
                alert('Error al limpiar la lista');
            }
        },
        
        async deleteShoppingItem(itemId) {
            if (!confirm('¿Eliminar este producto de la lista?')) return;
            
            try {
                const response = await fetch(
                    `${this.API_URL}/shopping-lists/${this.currentList.id}/items/${itemId}`,
                    { 
                        method: 'DELETE',
                        headers: this.getApiHeaders()
                    }
                );
                
                if (!response.ok) {
                    throw new Error('Error al eliminar item');
                }
                
                // Remove from local state
                this.currentList.items = this.currentList.items.filter(i => i.id !== itemId);
                // Update counters
                this.currentList.total_items = this.currentList.items.length;
                this.currentList.checked_items = this.currentList.items.filter(i => i.checked).length;
                
            } catch (error) {
                console.error('Error deleting item:', error);
                alert('Error al eliminar el item');
            }
        },
        
        // Manual item addition
        async searchProductsForManual(query) {
            if (!query || query.length < 2) {
                this.manualSearchResults = [];
                return;
            }
            
            try {
                const response = await fetch(`${this.API_URL}/products/search?q=${encodeURIComponent(query)}&limit=10`, {
                    headers: this.getApiHeaders()
                });
                
                if (!response.ok) {
                    console.error('Product search failed:', response.status);
                    this.manualSearchResults = [];
                    return;
                }
                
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
                    headers: this.getApiHeaders(),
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
                const listResponse = await fetch(`${this.API_URL}/shopping-lists/${this.currentList.id}`, {
                    headers: this.getApiHeaders()
                });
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
                    `${this.API_URL}/products/search?q=${encodeURIComponent(this.productSearchQuery)}&limit=20`,
                    { headers: this.getApiHeaders() }
                );
                
                if (!response.ok) {
                    console.error('Product search failed:', response.status);
                    this.productSearchResults = [];
                    return;
                }
                
                const data = await response.json();
                this.productSearchResults = data.data || [];
            } catch (error) {
                console.error('Error searching all products:', error);
            } finally {
                this.loading = false;
            }
        },
        
        // ============ UTILITIES ============
        
        calculateTotalPrice() {
            if (!this.currentList || !this.currentList.items) return '0.00';
            
            let total = 0;
            this.currentList.items.forEach(item => {
                if (item.product && item.product.price && item.product.unit) {
                    // Unit is in kg, convert to grams
                    const unitInGrams = item.product.unit * 1000;
                    // Calculate how many units we need
                    const unitsNeeded = Math.ceil(item.quantity / unitInGrams);
                    total += unitsNeeded * parseFloat(item.product.price);
                }
            });
            
            return total.toFixed(2);
        },
        
        calculateItemPrice(item) {
            if (!item.product || !item.product.price || !item.product.unit) return '0.00';
            
            // Unit is in kg, convert to grams
            const unitInGrams = item.product.unit * 1000;
            const unitsNeeded = Math.ceil(item.quantity / unitInGrams);
            const price = unitsNeeded * parseFloat(item.product.price);
            return price.toFixed(2);
        },
        
        calculateUnitsNeeded(quantity, unitSize) {
            if (!unitSize || unitSize === 0) return 1;
            // Unit is in kg, convert to grams
            const unitInGrams = unitSize * 1000;
            return Math.ceil(quantity / unitInGrams);
        },
        
        showError(message) {
            alert(message);
        },
        
        // ============ MEAL PLANNING ============
        
        initMealPlanning() {
            // Set current week
            this.goToCurrentWeek();
            // Load meal plans
            this.loadMealPlans();
            
            // Initialize drag zones after DOM is ready
            setTimeout(() => {
                this.initAllDragZones();
            }, 500);
        },
        
        goToCurrentWeek() {
            const today = new Date();
            today.setHours(12, 0, 0, 0); // Set to noon to avoid timezone issues
            const dayOfWeek = today.getDay();
            const diff = (dayOfWeek === 0 ? -6 : 1) - dayOfWeek; // Get Monday
            const monday = new Date(today);
            monday.setDate(today.getDate() + diff);
            
            this.currentWeekStart = monday;
            this.generateWeekDays();
        },
        
        previousWeek() {
            const newStart = new Date(this.currentWeekStart);
            newStart.setDate(newStart.getDate() - 7);
            this.currentWeekStart = newStart;
            this.generateWeekDays();
            this.loadMealPlans();
        },
        
        nextWeek() {
            const newStart = new Date(this.currentWeekStart);
            newStart.setDate(newStart.getDate() + 7);
            this.currentWeekStart = newStart;
            this.generateWeekDays();
            this.loadMealPlans();
        },
        
        generateWeekDays() {
            this.weekDays = [];
            const dayNames = ['Lunes', 'Martes', 'Miércoles', 'Jueves', 'Viernes', 'Sábado', 'Domingo'];
            const monthNames = ['ene', 'feb', 'mar', 'abr', 'may', 'jun', 'jul', 'ago', 'sep', 'oct', 'nov', 'dic'];
            
            console.log('Generating week days starting from:', this.currentWeekStart);
            
            for (let i = 0; i < 7; i++) {
                const date = new Date(this.currentWeekStart);
                date.setDate(date.getDate() + i);
                
                // Fix: Use local date formatting instead of ISO to avoid timezone issues
                const year = date.getFullYear();
                const month = String(date.getMonth() + 1).padStart(2, '0');
                const day = String(date.getDate()).padStart(2, '0');
                const dateStr = `${year}-${month}-${day}`;
                
                console.log(`Day ${i}: ${dayNames[i]} = ${dateStr}`);
                
                this.weekDays.push({
                    date: dateStr,
                    dayName: dayNames[i],
                    dateStr: `${date.getDate()} ${monthNames[date.getMonth()]}`
                });
            }
            console.log('Generated weekDays:', this.weekDays);
        },
        
        getWeekRangeText() {
            if (!this.currentWeekStart) return '';
            
            const start = new Date(this.currentWeekStart);
            const end = new Date(start);
            end.setDate(end.getDate() + 6);
            
            const monthNames = ['enero', 'febrero', 'marzo', 'abril', 'mayo', 'junio', 
                              'julio', 'agosto', 'septiembre', 'octubre', 'noviembre', 'diciembre'];
            
            const startMonth = monthNames[start.getMonth()];
            const endMonth = monthNames[end.getMonth()];
            
            if (startMonth === endMonth) {
                return `${start.getDate()} - ${end.getDate()} ${startMonth}`;
            } else {
                return `${start.getDate()} ${startMonth} - ${end.getDate()} ${endMonth}`;
            }
        },
        
        async loadMealPlans() {
            if (!this.currentWeekStart) return;
            
            try {
                // Fix: Use local date formatting to match generateWeekDays
                const year = this.currentWeekStart.getFullYear();
                const month = String(this.currentWeekStart.getMonth() + 1).padStart(2, '0');
                const day = String(this.currentWeekStart.getDate()).padStart(2, '0');
                const weekStart = `${year}-${month}-${day}`;
                
                console.log('Loading meal plans for week starting:', weekStart);
                const response = await fetch(`${this.API_URL}/meal-plans/week?week_start=${weekStart}`, {
                    headers: this.getApiHeaders()
                });
                
                if (!response.ok) {
                    console.error('Failed to load meal plans:', response.status);
                    this.mealPlans = [];
                    return;
                }
                
                const data = await response.json();
                this.mealPlans = data.meal_plans || [];
                console.log('Loaded meal plans:', this.mealPlans);
                console.log('Meal plan dates:', this.mealPlans.map(m => m.date));
                
                // Re-initialize drag zones after meal plans are loaded
                this.$nextTick(() => {
                    this.initAllDragZones();
                });
            } catch (error) {
                console.error('Error loading meal plans:', error);
            }
        },
        
        getMealsForDay(date) {
            // Debug: Log what we're comparing
            console.log('Getting meals for date:', date);
            console.log('Available meal dates:', this.mealPlans.map(m => m.date));
            
            const meals = this.mealPlans.filter(meal => meal.date === date)
                                        .sort((a, b) => a.meal_order - b.meal_order);
            console.log('Found meals:', meals.length);
            return meals;
        },
        
        hasAnyMeals() {
            return this.mealPlans.length > 0;
        },
        
        showAddMealModal(date) {
            this.selectedPlanDate = date;
            this.planRecipeSearch = '';
            this.planRecipeResults = this.recipes; // Show all recipes initially
            this.showMealPlanModal = true;
        },
        
        searchRecipesForPlan() {
            if (!this.planRecipeSearch) {
                this.planRecipeResults = this.recipes;
                return;
            }
            
            const query = this.planRecipeSearch.toLowerCase();
            this.planRecipeResults = this.recipes.filter(recipe => 
                recipe.name.toLowerCase().includes(query)
            );
        },
        
        async addRecipeToPlan(recipe) {
            console.log('Adding recipe to date:', this.selectedPlanDate, 'Recipe:', recipe.id);
            try {
                const response = await fetch(`${this.API_URL}/meal-plans`, {
                    method: 'POST',
                    headers: this.getApiHeaders(),
                    body: JSON.stringify({
                        date: this.selectedPlanDate,
                        recipe_id: recipe.id
                    })
                });
                
                if (!response.ok) {
                    const error = await response.json();
                    throw new Error(error.detail || 'Error al añadir receta');
                }
                
                const newMealPlan = await response.json();
                console.log('Created meal plan:', newMealPlan);
                
                // Reload meal plans
                await this.loadMealPlans();
                this.showMealPlanModal = false;
                
            } catch (error) {
                console.error('Error adding recipe to plan:', error);
                alert(error.message || 'Error al añadir receta al plan');
            }
        },
        
        async removeMealPlan(mealPlanId) {
            if (!confirm('¿Eliminar esta receta del plan?')) return;
            
            try {
                const response = await fetch(`${this.API_URL}/meal-plans/${mealPlanId}`, {
                    method: 'DELETE',
                    headers: this.getApiHeaders()
                });
                
                if (!response.ok) {
                    throw new Error('Error al eliminar del plan');
                }
                
                // Reload meal plans
                await this.loadMealPlans();
                
            } catch (error) {
                console.error('Error removing meal plan:', error);
                alert('Error al eliminar del plan');
            }
        },
        
        async clearAllMealPlans() {
            if (!confirm('¿Eliminar TODAS las recetas del plan de esta semana?\n\nEsta acción no se puede deshacer.')) return;
            
            try {
                // Delete all meal plans for the current week
                for (const meal of this.mealPlans) {
                    await fetch(`${this.API_URL}/meal-plans/${meal.id}`, {
                        method: 'DELETE',
                        headers: this.getApiHeaders()
                    });
                }
                
                // Reload meal plans
                await this.loadMealPlans();
                alert('Plan semanal limpiado');
                
            } catch (error) {
                console.error('Error clearing meal plans:', error);
                alert('Error al limpiar el plan');
            }
        },
        
        formatDateForModal(date) {
            if (!date) return '';
            const d = new Date(date + 'T00:00:00'); // Add time to avoid timezone issues
            const dayNames = ['domingo', 'lunes', 'martes', 'miércoles', 'jueves', 'viernes', 'sábado'];
            const monthNames = ['enero', 'febrero', 'marzo', 'abril', 'mayo', 'junio', 
                              'julio', 'agosto', 'septiembre', 'octubre', 'noviembre', 'diciembre'];
            
            return `${dayNames[d.getDay()]}, ${d.getDate()} de ${monthNames[d.getMonth()]}`;
        },
        
        async generateShoppingListFromPlan(addToExisting = false) {
            if (this.mealPlans.length === 0) {
                alert('No hay recetas en el plan');
                return;
            }
            
            // Get unique recipe IDs from meal plan
            const recipeIds = [...new Set(this.mealPlans.map(meal => meal.recipe_id))];
            
            this.loading = true;
            try {
                const recipesData = recipeIds.map(id => ({
                    recipe_id: id,
                    servings: null // Use default servings
                }));
                
                const response = await fetch(`${this.API_URL}/shopping-lists/generate`, {
                    method: 'POST',
                    headers: this.getApiHeaders(),
                    body: JSON.stringify({ 
                        recipes: recipesData,
                        add_to_existing: addToExisting
                    })
                });
                
                if (!response.ok) {
                    const error = await response.json();
                    throw new Error(error.detail || 'Error al generar lista');
                }
                
                const data = await response.json();
                this.currentList = data;
                this.activeTab = 'shopping';
                
            } catch (error) {
                console.error('Error generating shopping list from plan:', error);
                alert(error.message || 'Error al generar lista de compra');
            } finally {
                this.loading = false;
            }
        },
        
        // Initialize all drag zones
        initAllDragZones() {
            if (typeof Sortable === 'undefined') {
                console.warn('SortableJS not loaded');
                return;
            }
            
            // Find all day containers and initialize them
            document.querySelectorAll('[data-date]').forEach(element => {
                // Check if already initialized
                if (element._sortable) {
                    element._sortable.destroy();
                }
                this.initDayDropzone(element);
            });
        },
        
        // Drag and Drop functionality
        initDayDropzone(element) {
            if (typeof Sortable === 'undefined') return;
            
            const dayDate = element.dataset.date;
            console.log('Initializing drag zone for date:', dayDate);
            
            element._sortable = new Sortable(element, {
                group: 'meal-plans',
                animation: 150,
                ghostClass: 'opacity-50',
                dragClass: 'shadow-lg',
                handle: '.meal-card',
                
                onEnd: async (evt) => {
                    // Get the meal ID
                    const mealId = evt.item.dataset.mealId;
                    if (!mealId) return;
                    
                    // Get the new date
                    const newDate = evt.to.dataset.date;
                    if (!newDate) return;
                    
                    // Get the new order based on position
                    const newOrder = Array.from(evt.to.children)
                                         .filter(el => el.classList.contains('meal-card'))
                                         .indexOf(evt.item);
                    
                    // Update via API
                    try {
                        const response = await fetch(`${this.API_URL}/meal-plans/${mealId}`, {
                            method: 'PUT',
                            headers: this.getApiHeaders(),
                            body: JSON.stringify({
                                date: newDate,
                                meal_order: newOrder
                            })
                        });
                        
                        if (!response.ok) {
                            throw new Error('Error al mover receta');
                        }
                        
                        // Reload meal plans
                        await this.loadMealPlans();
                        
                    } catch (error) {
                        console.error('Error moving meal:', error);
                        alert('Error al mover la receta');
                        // Reload to reset the view
                        await this.loadMealPlans();
                    }
                }
            });
        },
        
        // ============ UTILITIES ============
        
        showError(message) {
            // Simple error display - you could enhance this with a toast notification
            alert(message);
        }
    };
}