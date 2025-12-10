/* ============================================
   MAIN JAVASCRIPT - Expense Tracker
   ============================================ */

// ============================================
// DOM Ready Function
// ============================================

document.addEventListener('DOMContentLoaded', function() {
    console.log('Expense Tracker Loaded');
    
    // Initialize all features
    initializeToasts();
    initializeFormValidation();
    initializeCharts();
    initializeEventListeners();
});

// ============================================
// Toast Notifications
// ============================================

function initializeToasts() {
    // Auto-hide alerts after 5 seconds
    const alerts = document.querySelectorAll('.alert');
    alerts.forEach(alert => {
        setTimeout(() => {
            const bsAlert = new bootstrap.Alert(alert);
            bsAlert.close();
        }, 5000);
    });
}

function showToast(message, type = 'info') {
    const alertDiv = document.createElement('div');
    alertDiv.className = `alert alert-${type} alert-dismissible fade show`;
    alertDiv.role = 'alert';
    alertDiv.innerHTML = `
        ${message}
        <button type="button" class="btn-close" data-bs-dismiss="alert"></button>
    `;
    
    const container = document.querySelector('.container-fluid');
    if (container) {
        container.insertBefore(alertDiv, container.firstChild);
        setTimeout(() => {
            const bsAlert = new bootstrap.Alert(alertDiv);
            bsAlert.close();
        }, 5000);
    }
}

// ============================================
// Form Validation
// ============================================

function initializeFormValidation() {
    // Add real-time validation to forms
    const forms = document.querySelectorAll('form');
    forms.forEach(form => {
        form.addEventListener('submit', function(e) {
            validateForm(e, this);
        });
    });
}

function validateForm(e, form) {
    // Basic HTML5 validation
    if (!form.checkValidity()) {
        e.preventDefault();
        e.stopPropagation();
    }
    form.classList.add('was-validated');
}

// Password visibility toggle
function togglePasswordVisibility(inputId) {
    const input = document.getElementById(inputId);
    if (input) {
        input.type = input.type === 'password' ? 'text' : 'password';
    }
}

// Email validation
function validateEmail(email) {
    const re = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
    return re.test(email);
}

// Amount validation
function validateAmount(amount) {
    const num = parseFloat(amount);
    return !isNaN(num) && num > 0;
}

// ============================================
// Event Listeners
// ============================================

function initializeEventListeners() {
    // Add expense form
    const addExpenseForm = document.querySelector('.quick-add-form');
    if (addExpenseForm) {
        addExpenseForm.addEventListener('submit', function(e) {
            handleAddExpense(e, this);
        });
    }

    // Set today's date as default in date inputs
    setDefaultDate();

    // Search and filter functionality
    setupFilterListeners();

    // Delete confirmation
    setupDeleteConfirmation();
}

// ============================================
// Expense Management
// ============================================

function handleAddExpense(e, form) {
    e.preventDefault();
    
    // Get form data
    const title = form.querySelector('input[name="title"]').value;
    const amount = form.querySelector('input[name="amount"]').value;
    const category = form.querySelector('select[name="category"]').value;
    const date = form.querySelector('input[name="date"]').value;

    // Validate
    if (!title.trim()) {
        showToast('Please enter an expense title', 'danger');
        return;
    }

    if (!validateAmount(amount)) {
        showToast('Please enter a valid amount greater than 0', 'danger');
        return;
    }

    if (!category) {
        showToast('Please select a category', 'danger');
        return;
    }

    if (!date) {
        showToast('Please select a date', 'danger');
        return;
    }

    // If validation passes, submit the form
    form.submit();
}

function deleteExpense(expenseId) {
    if (confirm('Are you sure you want to delete this expense?')) {
        // Form will be submitted
        return true;
    }
    return false;
}

// ============================================
// Date Functions
// ============================================

function setDefaultDate() {
    const dateInputs = document.querySelectorAll('input[type="date"]');
    const today = new Date().toISOString().split('T')[0];
    
    dateInputs.forEach(input => {
        if (!input.value) {
            input.value = today;
        }
    });
}

function formatDate(dateString) {
    const options = { year: 'numeric', month: 'long', day: 'numeric' };
    return new Date(dateString).toLocaleDateString('en-US', options);
}

// ============================================
// Filter and Search
// ============================================

function setupFilterListeners() {
    // Category filter on dashboard
    const categorySelect = document.querySelector('select[name="category"]');
    if (categorySelect) {
        categorySelect.addEventListener('change', function() {
            this.form.submit();
        });
    }

    // Search functionality (if needed)
    const searchInputs = document.querySelectorAll('input[type="search"]');
    searchInputs.forEach(input => {
        input.addEventListener('keyup', debounce(function(e) {
            handleSearch(e);
        }, 300));
    });
}

function handleSearch(e) {
    const query = e.target.value.toLowerCase();
    // Implement search functionality here if needed
    console.log('Searching for:', query);
}

// ============================================
// Delete Confirmation
// ============================================

function setupDeleteConfirmation() {
    const deleteButtons = document.querySelectorAll('button[type="submit"][class*="btn-danger"]');
    deleteButtons.forEach(button => {
        button.addEventListener('click', function(e) {
            if (!confirm('Are you sure you want to delete this expense? This action cannot be undone.')) {
                e.preventDefault();
            }
        });
    });
}

// ============================================
// Charts and Analytics
// ============================================

function initializeCharts() {
    // Initialize any charts here
    // Can use Chart.js library if needed
    console.log('Charts initialized');
}

// ============================================
// Utility Functions
// ============================================

// Debounce function for search
function debounce(func, wait) {
    let timeout;
    return function executedFunction(...args) {
        const later = () => {
            clearTimeout(timeout);
            func(...args);
        };
        clearTimeout(timeout);
        timeout = setTimeout(later, wait);
    };
}

// Format currency
function formatCurrency(amount) {
    return new Intl.NumberFormat('en-US', {
        style: 'currency',
        currency: 'USD'
    }).format(amount);
}

// Format number to 2 decimal places
function formatNumber(num) {
    return parseFloat(num).toFixed(2);
}

// Get category color
function getCategoryColor(category) {
    const colors = {
        'food': '#FF6B6B',
        'transport': '#4ECDC4',
        'shopping': '#45B7D1',
        'utilities': '#FFA07A',
        'entertainment': '#98D8C8',
        'health': '#F7DC6F',
        'education': '#BB8FCE',
        'other': '#85C1E2'
    };
    return colors[category] || '#999999';
}

// Get category icon
function getCategoryIcon(category) {
    const icons = {
        'food': 'fa-utensils',
        'transport': 'fa-car',
        'shopping': 'fa-shopping-bag',
        'utilities': 'fa-bolt',
        'entertainment': 'fa-film',
        'health': 'fa-heartbeat',
        'education': 'fa-book',
        'other': 'fa-tag'
    };
    return icons[category] || 'fa-tag';
}

// ============================================
// Modal Management
// ============================================

function openModal(modalId) {
    const modal = document.getElementById(modalId);
    if (modal) {
        const bsModal = new bootstrap.Modal(modal);
        bsModal.show();
    }
}

function closeModal(modalId) {
    const modal = document.getElementById(modalId);
    if (modal) {
        const bsModal = bootstrap.Modal.getInstance(modal);
        if (bsModal) {
            bsModal.hide();
        }
    }
}

// ============================================
// Animations and Effects
// ============================================

// Smooth scroll to element
function smoothScroll(elementId) {
    const element = document.getElementById(elementId);
    if (element) {
        element.scrollIntoView({ behavior: 'smooth' });
    }
}

// Add animation class
function addAnimation(element, animationClass) {
    if (element) {
        element.classList.add(animationClass);
        element.addEventListener('animationend', function() {
            element.classList.remove(animationClass);
        }, { once: true });
    }
}

// ============================================
// Local Storage
// ============================================

function saveToLocalStorage(key, value) {
    try {
        localStorage.setItem(key, JSON.stringify(value));
        return true;
    } catch (e) {
        console.error('Failed to save to localStorage:', e);
        return false;
    }
}

function getFromLocalStorage(key) {
    try {
        const item = localStorage.getItem(key);
        return item ? JSON.parse(item) : null;
    } catch (e) {
        console.error('Failed to read from localStorage:', e);
        return null;
    }
}

// ============================================
// Performance
// ============================================

// Log page load time
window.addEventListener('load', function() {
    const loadTime = performance.now();
    console.log(`Page loaded in ${loadTime.toFixed(2)}ms`);
});
