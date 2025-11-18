class MealPlanManager {
    constructor() {
        this.mealPlans = [];
        this.weekDates = [];
    }

    async loadWeekPlans() {
        this.weekDates = getWeekDates();
        const startDate = this.weekDates[0];
        const endDate = this.weekDates[6];

        try {
            const plans = await mealPlanAPI.getWeek(startDate, endDate);
            this.mealPlans = plans;
            saveToStorage(STORAGE_KEYS.MEAL_PLANS, plans);
        } catch (error) {
            console.error('Error loading meal plans:', error);
            // Try to use cached data
            const cached = getFromStorage(STORAGE_KEYS.MEAL_PLANS);
            if (cached) {
                this.mealPlans = cached;
            }
        }

        return this.mealPlans;
    }

    getMealsForDay(date) {
        return this.mealPlans
            .filter(meal => meal.date === date)
            .sort((a, b) => a.meal_order - b.meal_order);
    }

    hasAnyMeals() {
        return this.mealPlans.length > 0;
    }

    async addRecipeToPlan(date, recipeId) {
        const newMealPlan = await mealPlanAPI.add(date, recipeId);
        
        // Reload all plans to get updated data
        await this.loadWeekPlans();
        
        return newMealPlan;
    }

    async removeMealPlan(mealPlanId) {
        await mealPlanAPI.delete(mealPlanId);
        
        // Update local state
        this.mealPlans = this.mealPlans.filter(meal => meal.id !== mealPlanId);
        saveToStorage(STORAGE_KEYS.MEAL_PLANS, this.mealPlans);
    }

    async clearAllPlans() {
        // Delete all meal plans for the current week
        const deletePromises = this.mealPlans.map(meal => 
            mealPlanAPI.delete(meal.id)
        );
        
        await Promise.all(deletePromises);
        
        // Clear local state
        this.mealPlans = [];
        saveToStorage(STORAGE_KEYS.MEAL_PLANS, []);
    }

    async generateShoppingList(addToExisting = false) {
        if (this.mealPlans.length === 0) {
            throw new Error('No hay recetas en el plan');
        }

        // Get unique recipe IDs from meal plan
        const recipeIds = [...new Set(this.mealPlans.map(meal => meal.recipe_id))];
        
        const recipesData = recipeIds.map(id => ({
            recipe_id: id,
            servings: null // Use default servings
        }));

        return await shoppingListAPI.generate(recipesData, addToExisting);
    }

    getWeekDates() {
        return this.weekDates;
    }

    isToday(date) {
        const today = new Date().toISOString().split('T')[0];
        return date === today;
    }

    isPastDate(date) {
        const today = new Date().toISOString().split('T')[0];
        return date < today;
    }
}