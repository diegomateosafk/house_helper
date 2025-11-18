// Initialize Alpine component
function houseHelper() {
    return {
        // Core state
        loading: false,
        activeTab: 'recipes',
        householdCode: '',
        showHouseholdSetup: false,
        joiningCode: '', // Add missing joiningCode property
        
        // Recipe state
        recipes: [],
        filteredRecipes: [],
        recipeSearchQuery: '',
        showRecipeForm: false,
        showRecipeDetails: false,
        viewingRecipe: null,
        editingRecipe: null,
        recipeForm: {
            name: '',
            instructions: '',
            servings: DEFAULT_SERVINGS,
            prep_time_minutes: null,
            cook_time_minutes: null,
            ingredients: []
        },
        
        // Product search state
        ingredientSearch: '',
        ingredientSearchResults: [],
        productSearchQuery: '',
        productSearchResults: [],
        
        // Shopping list state
        currentList: null,
        selectedRecipes: [],
        recipeServings: {}, // Store adjusted servings for each recipe
        shoppingSearchQuery: '',
        shoppingSearchResults: [],
        
        // Manual item addition state
        manualItemSearch: '',
        selectedManualProduct: null,
        manualSearchResults: [],
        showManualSearch: false,
        
        // Meal planning state
        mealPlans: [],
        weekDates: [],
        currentWeekStart: null,
        showMealPlanModal: false,
        selectedPlanDate: null,
        planRecipeSearch: '',
        planRecipeResults: [],
        
        // Managers
        shoppingManager: null,
        mealPlanManager: null,
        
        // Initialization
        async init() {
            // Check for household code
            this.householdCode = localStorage.getItem(STORAGE_KEYS.HOUSEHOLD_CODE) || '';
            
            if (!this.householdCode) {
                this.showHouseholdSetup = true;
                return;
            }
            
            // Initialize managers
            this.shoppingManager = new ShoppingListManager();
            this.mealPlanManager = new MealPlanManager();
            
            // Verify household exists
            try {
                const household = await householdAPI.getCurrent();
                if (!household) {
                    this.showHouseholdSetup = true;
                    return;
                }
            } catch (error) {
                console.error('Error verifying household:', error);
                this.showHouseholdSetup = true;
                return;
            }
            
            // Load initial data
            await this.loadRecipes();
            await this.loadShoppingList();
            this.initMealPlanning();
        },
        
        // Household methods
        async createHousehold() {
            this.loading = true;
            try {
                const result = await householdAPI.create();
                this.householdCode = result.code;
                localStorage.setItem(STORAGE_KEYS.HOUSEHOLD_CODE, result.code);
                this.showHouseholdSetup = false;
                await this.init();
            } catch (error) {
                alert('Error al crear hogar: ' + error.message);
            } finally {
                this.loading = false;
            }
        },
        
        async joinHousehold() {
            console.log('joinHousehold called, joiningCode:', this.joiningCode);
            if (!this.joiningCode) {
                console.log('No joining code provided');
                return;
            }
            
            this.loading = true;
            try {
                console.log('Calling householdAPI.join with:', this.joiningCode.toUpperCase());
                const result = await householdAPI.join(this.joiningCode.toUpperCase());
                console.log('Join result:', result);
                
                this.householdCode = result.code;
                localStorage.setItem(STORAGE_KEYS.HOUSEHOLD_CODE, result.code);
                this.showHouseholdSetup = false;
                this.joiningCode = ''; // Clear the input
                await this.init();
            } catch (error) {
                console.error('Join error:', error);
                alert('Error al unirse al hogar: ' + error.message);
            } finally {
                this.loading = false;
            }
        },
        
        // Recipe methods
        async loadRecipes() {
            try {
                const data = await recipeAPI.getAll();
                this.recipes = data.recipes || [];
                this.searchRecipes(); // Apply any existing search
            } catch (error) {
                console.error('Error loading recipes:', error);
                alert('Error al cargar recetas');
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
        
        editRecipe(recipe) {
            this.editingRecipe = recipe;
            this.recipeForm = {
                name: recipe.name,
                instructions: recipe.instructions || '',
                servings: recipe.servings || DEFAULT_SERVINGS,
                prep_time_minutes: recipe.prep_time_minutes,
                cook_time_minutes: recipe.cook_time_minutes,
                ingredients: recipe.ingredients.map(ing => ({
                    product_id: ing.product_id,
                    quantity: ing.quantity,
                    notes: ing.notes || '',
                    product: ing.product
                }))
            };
            this.showRecipeForm = true;
        },
        
        async deleteRecipe(recipeId) {
            if (!confirm('¿Estás seguro de que quieres eliminar esta receta?')) return;
            
            this.loading = true;
            try {
                await recipeAPI.delete(recipeId);
                await this.loadRecipes();
                this.showRecipeDetails = false;
            } catch (error) {
                alert('Error al eliminar receta: ' + error.message);
            } finally {
                this.loading = false;
            }
        },
        
        openRecipeForm(recipe = null) {
            if (recipe) {
                this.editingRecipe = recipe;
                this.recipeForm = {
                    name: recipe.name,
                    instructions: recipe.instructions || '',
                    servings: recipe.servings || DEFAULT_SERVINGS,
                    prep_time_minutes: recipe.prep_time_minutes,
                    cook_time_minutes: recipe.cook_time_minutes,
                    ingredients: recipe.ingredients.map(ing => ({
                        product_id: ing.product_id,
                        quantity: ing.quantity,
                        notes: ing.notes || '',
                        product: ing.product
                    }))
                };
            } else {
                this.resetRecipeForm();
            }
            this.showRecipeForm = true;
        },
        
        resetRecipeForm() {
            this.recipeForm = {
                name: '',
                instructions: '',
                servings: DEFAULT_SERVINGS,
                prep_time_minutes: null,
                cook_time_minutes: null,
                ingredients: []
            };
            this.editingRecipe = null;
        },
        
        async saveRecipe() {
            if (!this.recipeForm.name || this.recipeForm.ingredients.length === 0) {
                alert('Por favor completa el nombre y añade al menos un ingrediente');
                return;
            }
            
            this.loading = true;
            try {
                const recipeData = {
                    ...this.recipeForm,
                    ingredients: this.recipeForm.ingredients.map(ing => ({
                        product_id: ing.product_id,
                        quantity: ing.quantity,
                        notes: ing.notes
                    }))
                };
                
                if (this.editingRecipe) {
                    await recipeAPI.update(this.editingRecipe.id, recipeData);
                } else {
                    await recipeAPI.create(recipeData);
                }
                
                await this.loadRecipes();
                this.showRecipeForm = false;
                this.resetRecipeForm();
            } catch (error) {
                alert('Error al guardar receta: ' + error.message);
            } finally {
                this.loading = false;
            }
        },
        
        async deleteRecipe(recipe) {
            if (!confirm(`¿Eliminar "${recipe.name}"?`)) return;
            
            this.loading = true;
            try {
                await recipeAPI.delete(recipe.id);
                await this.loadRecipes();
            } catch (error) {
                alert('Error al eliminar receta: ' + error.message);
            } finally {
                this.loading = false;
            }
        },
        
        // Ingredient search for recipes
        async searchIngredients() {
            if (!this.ingredientSearch || this.ingredientSearch.length < 2) {
                this.ingredientSearchResults = [];
                return;
            }
            
            try {
                const response = await productAPI.search(this.ingredientSearch);
                this.ingredientSearchResults = response.data || [];
            } catch (error) {
                console.error('Error searching ingredients:', error);
                this.ingredientSearchResults = [];
            }
        },
        
        addIngredient(product) {
            const existing = this.recipeForm.ingredients.find(i => i.product_id === product.id);
            if (existing) {
                existing.quantity += 100;
            } else {
                this.recipeForm.ingredients.push({
                    product_id: product.id,
                    quantity: 100,
                    notes: '',
                    product: product
                });
            }
            this.ingredientSearch = '';
            this.ingredientSearchResults = [];
        },
        
        removeIngredient(index) {
            this.recipeForm.ingredients.splice(index, 1);
        },
        
        // Shopping list methods
        async loadShoppingList() {
            this.currentList = await this.shoppingManager.loadCurrentList();
        },
        
        toggleRecipeSelection(recipeId) {
            const index = this.selectedRecipes.indexOf(recipeId);
            if (index > -1) {
                this.selectedRecipes.splice(index, 1);
                delete this.recipeServings[recipeId];
            } else {
                this.selectedRecipes.push(recipeId);
                // Initialize with recipe's default servings
                const recipe = this.recipes.find(r => r.id === recipeId);
                if (recipe) {
                    this.recipeServings[recipeId] = recipe.servings;
                }
            }
        },
        
        getRecipeServings(recipeId) {
            return this.recipeServings[recipeId] || 4;
        },
        
        adjustServings(recipeId, delta) {
            const current = this.recipeServings[recipeId] || 4;
            const newServings = Math.max(1, current + delta);
            this.recipeServings[recipeId] = newServings;
        },
        
        async generateShoppingList(addToExisting = false) {
            if (this.selectedRecipes.length === 0) {
                alert('Selecciona al menos una receta');
                return;
            }
            
            this.loading = true;
            try {
                this.currentList = await this.shoppingManager.generateFromRecipes(
                    this.selectedRecipes,
                    addToExisting
                );
                this.selectedRecipes = [];
                this.activeTab = 'shopping';
            } catch (error) {
                alert('Error al generar lista: ' + error.message);
            } finally {
                this.loading = false;
            }
        },
        
        async toggleShoppingItem(itemId) {
            try {
                await this.shoppingManager.toggleItemCheck(itemId);
                this.currentList = this.shoppingManager.currentList;
            } catch (error) {
                console.error('Error toggling item:', error);
            }
        },
        
        async deleteShoppingItem(itemId) {
            if (!confirm('¿Eliminar este producto de la lista?')) return;
            
            try {
                await this.shoppingManager.deleteItem(itemId);
                this.currentList = this.shoppingManager.currentList;
            } catch (error) {
                alert('Error al eliminar producto');
            }
        },
        
        async searchProductsForShopping() {
            this.shoppingSearchResults = await this.shoppingManager.searchProducts(this.shoppingSearchQuery);
        },
        
        async addProductToShoppingList(product) {
            try {
                await this.shoppingManager.addProductToList(product.id);
                this.currentList = this.shoppingManager.currentList;
                this.shoppingSearchQuery = '';
                this.shoppingSearchResults = [];
            } catch (error) {
                alert('Error al añadir producto: ' + error.message);
            }
        },
        
        async clearShoppingList() {
            if (!confirm('¿Eliminar TODA la lista de compra?')) return;
            
            try {
                // Delete all items from the current list
                if (this.currentList && this.currentList.items) {
                    for (const item of this.currentList.items) {
                        await this.shoppingManager.deleteItem(item.id);
                    }
                }
                this.currentList = null;
                localStorage.removeItem(STORAGE_KEYS.CURRENT_LIST);
            } catch (error) {
                alert('Error al limpiar lista: ' + error.message);
            }
        },
        
        async searchProductsForManual(query) {
            if (!query || query.length < 2) {
                this.manualSearchResults = [];
                return;
            }
            
            try {
                const response = await productAPI.search(query);
                this.manualSearchResults = response.data || [];
            } catch (error) {
                console.error('Error searching products for manual:', error);
            }
        },
        
        selectManualProduct(product) {
            this.selectedManualProduct = product;
            this.manualItemSearch = product.name;
            this.showManualSearch = false;
            this.manualSearchResults = [];
        },
        
        async addManualItem() {
            if (!this.selectedManualProduct) return;
            
            // Use standard quantity of 1000g
            const quantityInGrams = 1000;
            
            try {
                await this.shoppingManager.addProductToList(
                    this.selectedManualProduct.id,
                    quantityInGrams
                );
                this.currentList = this.shoppingManager.currentList;
                
                // Reset manual item form
                this.manualItemSearch = '';
                this.selectedManualProduct = null;
                this.manualSearchResults = [];
            } catch (error) {
                alert('Error al añadir producto: ' + error.message);
            }
        },
        
        getShoppingProgress() {
            return this.shoppingManager.getProgress();
        },
        
        // Product search (general)
        async searchAllProducts() {
            if (!this.productSearchQuery || this.productSearchQuery.length < 2) {
                this.productSearchResults = [];
                return;
            }
            
            try {
                const response = await productAPI.searchAll(this.productSearchQuery);
                this.productSearchResults = response.data || [];
            } catch (error) {
                console.error('Error searching products:', error);
                this.productSearchResults = [];
            }
        },
        
        async addProductDirectlyToList(product, event) {
            // Get the button element for visual feedback
            const button = event?.target;
            const originalText = button?.textContent;
            
            // Use a standard quantity (1 unit = 1000g for now, can be adjusted)
            const quantityInGrams = 1000;
            
            // Initialize shopping manager if not already initialized
            if (!this.shoppingManager) {
                this.shoppingManager = new ShoppingListManager();
            }
            
            // Check if we have a current list, if not create one
            if (!this.currentList) {
                try {
                    // Create a new empty shopping list
                    const response = await shoppingListAPI.generate([], false);
                    this.currentList = response;
                    
                    // Also update the shopping manager's current list
                    this.shoppingManager.currentList = response;
                    
                    saveToStorage(STORAGE_KEYS.CURRENT_LIST, this.currentList);
                } catch (error) {
                    console.error('Error creating shopping list:', error);
                    // Visual error feedback
                    if (button) {
                        button.textContent = '❌ Error';
                        button.classList.add('bg-red-500');
                        setTimeout(() => {
                            button.textContent = originalText;
                            button.classList.remove('bg-red-500');
                        }, 1500);
                    }
                    return;
                }
            }
            
            try {
                // Add the product to the current list
                const response = await shoppingListAPI.addItem(
                    this.currentList.id,
                    product.id,
                    quantityInGrams
                );
                
                // Update the current list with the new item
                if (this.currentList.items) {
                    this.currentList.items.push(response);
                } else {
                    this.currentList.items = [response];
                }
                
                // Update item count
                this.currentList.total_items = (this.currentList.total_items || 0) + 1;
                
                // Save to storage
                saveToStorage(STORAGE_KEYS.CURRENT_LIST, this.currentList);
                
                // Also update the shopping manager's list
                if (this.shoppingManager) {
                    this.shoppingManager.currentList = this.currentList;
                }
                
                // Visual feedback - change button temporarily
                if (button) {
                    button.textContent = '✅ Añadido';
                    button.classList.add('bg-green-500');
                    setTimeout(() => {
                        button.textContent = originalText;
                        button.classList.remove('bg-green-500');
                    }, 1500);
                }
            } catch (error) {
                console.error('Error adding product to list:', error);
                // Visual error feedback
                if (button) {
                    button.textContent = '❌ Error';
                    button.classList.add('bg-red-500');
                    setTimeout(() => {
                        button.textContent = originalText;
                        button.classList.remove('bg-red-500');
                    }, 1500);
                }
            }
        },
        
        // Meal planning methods
        async loadMealPlans() {
            // Update the manager with current week dates
            const startDate = this.weekDates[0]?.date;
            const endDate = this.weekDates[6]?.date;
            
            if (startDate && endDate) {
                try {
                    const plans = await mealPlanAPI.getWeek(startDate, endDate);
                    this.mealPlans = plans;
                    this.mealPlanManager.mealPlans = plans;
                } catch (error) {
                    console.error('Error loading meal plans:', error);
                    this.mealPlans = [];
                }
            }
        },
        
        getMealsForDay(date) {
            if (!this.mealPlans) return [];
            return this.mealPlans.filter(meal => meal.date === date)
                .sort((a, b) => (a.meal_order || 0) - (b.meal_order || 0));
        },
        
        hasAnyMeals() {
            return this.mealPlanManager.hasAnyMeals();
        },
        
        showAddMealModal(date) {
            this.selectedPlanDate = date;
            this.planRecipeSearch = '';
            this.planRecipeResults = this.recipes;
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
        
        showAddMealModal(date) {
            this.selectedPlanDate = date;
            this.showMealPlanModal = true;
            this.planRecipeSearch = '';
            this.searchRecipesForPlan();
        },
        
        async addRecipeToPlan(recipe) {
            try {
                await this.mealPlanManager.addRecipeToPlan(this.selectedPlanDate, recipe.id);
                this.mealPlans = this.mealPlanManager.mealPlans;
                this.showMealPlanModal = false;
            } catch (error) {
                alert('Error al añadir receta: ' + error.message);
            }
        },
        
        async removeMealPlan(mealPlanId) {
            if (!confirm('¿Eliminar esta receta del plan?')) return;
            
            try {
                await this.mealPlanManager.removeMealPlan(mealPlanId);
                this.mealPlans = this.mealPlanManager.mealPlans;
            } catch (error) {
                alert('Error al eliminar del plan');
            }
        },
        
        async clearAllMealPlans() {
            if (!confirm('¿Eliminar TODAS las recetas del plan de esta semana?\n\nEsta acción no se puede deshacer.')) return;
            
            try {
                await this.mealPlanManager.clearAllPlans();
                this.mealPlans = [];
                alert('Plan semanal limpiado');
            } catch (error) {
                alert('Error al limpiar el plan');
            }
        },
        
        // Week navigation
        initMealPlanning() {
            const today = new Date();
            const monday = new Date(today);
            const day = monday.getDay();
            const diff = monday.getDate() - day + (day === 0 ? -6 : 1);
            monday.setDate(diff);
            monday.setHours(0, 0, 0, 0);
            this.currentWeekStart = monday;
            this.generateWeekDays();
            this.loadMealPlans();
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
        
        goToCurrentWeek() {
            this.initMealPlanning();
        },
        
        generateWeekDays() {
            this.weekDates = [];
            const dayNames = ['Lunes', 'Martes', 'Miércoles', 'Jueves', 'Viernes', 'Sábado', 'Domingo'];
            
            for (let i = 0; i < 7; i++) {
                const date = new Date(this.currentWeekStart);
                date.setDate(date.getDate() + i);
                
                const dateStr = date.toISOString().split('T')[0];
                const isToday = dateStr === new Date().toISOString().split('T')[0];
                
                this.weekDates.push({
                    date: dateStr,
                    dayName: dayNames[i],
                    dayNumber: date.getDate(),
                    isToday: isToday
                });
            }
            console.log('Generated weekDates:', this.weekDates);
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
            
            if (start.getMonth() === end.getMonth()) {
                return `${start.getDate()} - ${end.getDate()} de ${startMonth} ${start.getFullYear()}`;
            } else {
                return `${start.getDate()} ${startMonth} - ${end.getDate()} ${endMonth} ${start.getFullYear()}`;
            }
        },
        
        async generateShoppingListFromPlan(addToExisting = false) {
            if (!this.hasAnyMeals()) {
                alert('No hay recetas en el plan');
                return;
            }
            
            this.loading = true;
            try {
                this.currentList = await this.mealPlanManager.generateShoppingList(addToExisting);
                saveToStorage(STORAGE_KEYS.CURRENT_LIST, this.currentList);
                this.activeTab = 'shopping';
            } catch (error) {
                alert('Error al generar lista: ' + error.message);
            } finally {
                this.loading = false;
            }
        },
        
        // Utility methods
        formatDateForModal: formatDateForDisplay,
        formatPrice,
        getDayName,
        formatDate,
        
        isToday(date) {
            return this.mealPlanManager.isToday(date);
        },
        
        isPastDate(date) {
            return this.mealPlanManager.isPastDate(date);
        },
        
        getApiHeaders() {
            return {
                'Content-Type': 'application/json',
                'X-Household-Code': this.householdCode
            };
        },
        
        // Shopping list calculation helpers
        calculateItemPrice(item) {
            if (!item.product?.price) return '0.00';
            
            // Most products don't have unit info, just return the price as-is
            // since it's the price per package/unit
            return parseFloat(item.product.price).toFixed(2);
        },
        
        calculateTotalPrice() {
            if (!this.currentList?.items) return '0.00';
            
            const total = this.currentList.items.reduce((sum, item) => {
                const price = parseFloat(this.calculateItemPrice(item)) || 0;
                return sum + price;
            }, 0);
            
            return total.toFixed(2);
        }
    };
}

// Expose to global scope for Alpine.js
window.houseHelper = houseHelper;