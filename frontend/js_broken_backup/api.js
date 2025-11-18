// Base API client
class ApiClient {
    constructor() {
        this.baseUrl = API_URL;
    }

    getHeaders() {
        const householdCode = localStorage.getItem('household_code');
        return {
            'Content-Type': 'application/json',
            'X-Household-Code': householdCode || ''
        };
    }

    async request(endpoint, options = {}) {
        const response = await fetch(`${this.baseUrl}${endpoint}`, {
            ...options,
            headers: {
                ...this.getHeaders(),
                ...options.headers
            }
        });

        if (!response.ok && response.status !== 404) {
            const error = await response.json().catch(() => ({}));
            throw new Error(error.detail || `Error: ${response.status}`);
        }

        return response;
    }
}

const client = new ApiClient();

// Household API
const householdAPI = {
    async create() {
        const response = await client.request('/household/create', {
            method: 'POST',
            body: JSON.stringify({})
        });
        return response.json();
    },

    async join(code) {
        const response = await client.request(`/household/join?code=${encodeURIComponent(code)}`, {
            method: 'POST',
            body: JSON.stringify({})
        });
        return response.json();
    },

    async getCurrent() {
        const response = await client.request('/household/current');
        if (response.status === 404) return null;
        return response.json();
    }
};

// Recipe API
const recipeAPI = {
    async getAll() {
        const response = await client.request('/recipes/');
        return response.json();
    },

    async create(recipe) {
        const response = await client.request('/recipes', {
            method: 'POST',
            body: JSON.stringify(recipe)
        });
        return response.json();
    },

    async update(id, recipe) {
        const response = await client.request(`/recipes/${id}`, {
            method: 'PUT',
            body: JSON.stringify(recipe)
        });
        return response.json();
    },

    async delete(id) {
        await client.request(`/recipes/${id}`, {
            method: 'DELETE'
        });
    }
};

// Product API
const productAPI = {
    async search(query, limit = 20) {
        const params = new URLSearchParams({ q: query, limit });
        const response = await client.request(`/products/search?${params}`);
        return response.json();
    },

    async searchAll(query) {
        const params = new URLSearchParams({ q: query });
        const response = await client.request(`/products/search?${params}`);
        return response.json();
    }
};

// Shopping List API
const shoppingListAPI = {
    async generate(recipes, addToExisting = false) {
        const response = await client.request('/shopping-lists/generate', {
            method: 'POST',
            body: JSON.stringify({ 
                recipes,
                add_to_existing: addToExisting
            })
        });
        return response.json();
    },

    async getRecent(limit = 10) {
        const params = new URLSearchParams({ limit });
        const response = await client.request(`/shopping-lists?${params}`);
        return response.json();
    },

    async toggleItem(listId, itemId) {
        const response = await client.request(`/shopping-lists/${listId}/items/${itemId}/check`, {
            method: 'PUT'
        });
        return response.json();
    },

    async deleteItem(listId, itemId) {
        await client.request(`/shopping-lists/${listId}/items/${itemId}`, {
            method: 'DELETE'
        });
    },

    async addItem(listId, productId, quantity = 1) {
        const response = await client.request(`/shopping-lists/${listId}/items`, {
            method: 'POST',
            body: JSON.stringify({
                product_id: productId,
                quantity
            })
        });
        return response.json();
    }
};

// Meal Plan API
const mealPlanAPI = {
    async getWeek(startDate, endDate) {
        const params = new URLSearchParams({ 
            start_date: startDate,
            end_date: endDate
        });
        const response = await client.request(`/meal-plans/range?${params}`);
        return response.json();
    },

    async add(date, recipeId) {
        const response = await client.request('/meal-plans', {
            method: 'POST',
            body: JSON.stringify({
                date,
                recipe_id: recipeId
            })
        });
        return response.json();
    },

    async delete(id) {
        await client.request(`/meal-plans/${id}`, {
            method: 'DELETE'
        });
    }
};