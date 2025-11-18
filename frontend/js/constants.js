// API Configuration
// Allow override via window.ENV or detect automatically
// Priority: window.ENV.API_URL > auto-detect based on hostname
const API_URL = (() => {
    // Check if API_URL is set via window.ENV (can be configured per environment)
    if (window.ENV && window.ENV.API_URL) {
        return window.ENV.API_URL;
    }

    // Auto-detect based on current hostname for local development and network access
    const hostname = window.location.hostname;
    const port = '8000';

    if (hostname === 'localhost' || hostname === '127.0.0.1') {
        return `http://localhost:${port}/api/v1`;
    }

    // For network access (e.g., mobile devices on same network)
    return `http://${hostname}:${port}/api/v1`;
})();

// Storage Keys
const STORAGE_KEYS = {
    HOUSEHOLD_CODE: 'household_code',
    CURRENT_LIST: 'currentShoppingList',
    MEAL_PLANS: 'mealPlans'
};

// UI Constants
const WEEKDAYS = ['Domingo', 'Lunes', 'Martes', 'Miércoles', 'Jueves', 'Viernes', 'Sábado'];
const MONTHS = ['enero', 'febrero', 'marzo', 'abril', 'mayo', 'junio', 
                'julio', 'agosto', 'septiembre', 'octubre', 'noviembre', 'diciembre'];

// Default Values
const DEFAULT_SERVINGS = 4;
const SEARCH_DEBOUNCE_MS = 300;