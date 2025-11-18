// Date formatting utilities
function formatDateForDisplay(date) {
    if (!date) return '';
    const d = new Date(date + 'T00:00:00'); // Add time to avoid timezone issues
    return `${WEEKDAYS[d.getDay()]}, ${d.getDate()} de ${MONTHS[d.getMonth()]}`;
}

function getWeekDates() {
    const today = new Date();
    const currentDay = today.getDay();
    const diff = currentDay === 0 ? -6 : 1 - currentDay; // If Sunday, go back 6 days, else go to Monday
    
    const monday = new Date(today);
    monday.setDate(today.getDate() + diff);
    monday.setHours(0, 0, 0, 0);
    
    const dates = [];
    for (let i = 0; i < 7; i++) {
        const date = new Date(monday);
        date.setDate(monday.getDate() + i);
        dates.push(date.toISOString().split('T')[0]);
    }
    
    return dates;
}

function formatDate(date) {
    const d = new Date(date);
    const day = d.getDate();
    const month = MONTHS[d.getMonth()];
    return `${day} ${month}`;
}

function getDayName(date) {
    const d = new Date(date + 'T00:00:00');
    return WEEKDAYS[d.getDay()];
}

// Storage utilities
function getFromStorage(key) {
    try {
        const item = localStorage.getItem(key);
        return item ? JSON.parse(item) : null;
    } catch (e) {
        console.error('Error reading from storage:', e);
        return null;
    }
}

function saveToStorage(key, value) {
    try {
        localStorage.setItem(key, JSON.stringify(value));
    } catch (e) {
        console.error('Error saving to storage:', e);
    }
}

function removeFromStorage(key) {
    try {
        localStorage.removeItem(key);
    } catch (e) {
        console.error('Error removing from storage:', e);
    }
}

// Price formatting
function formatPrice(price) {
    if (!price && price !== 0) return 'N/A';
    return price.toFixed(2) + '€';
}

// Quantity formatting
function formatQuantity(quantity, unit = 'g') {
    if (!quantity) return '';
    if (unit === 'g' && quantity >= 1000) {
        return (quantity / 1000).toFixed(1) + ' kg';
    }
    return quantity + ' ' + unit;
}