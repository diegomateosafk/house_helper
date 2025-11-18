// API Configuration
// Dynamically set API URL based on current hostname for network access
const API_URL = window.location.hostname === 'localhost' 
    ? 'http://localhost:8000/api/v1'
    : `http://${window.location.hostname}:8000/api/v1`;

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