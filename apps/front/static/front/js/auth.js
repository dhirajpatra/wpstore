// Authentication Module

class Auth {
    constructor() {
        this.token = localStorage.getItem('auth_token');
        this.customer = null;
    }

    // Check if user is authenticated
    isAuthenticated() {
        return !!this.token;
    }

    // Get current customer data
    async getCurrentCustomer() {
        if (!this.isAuthenticated()) {
            return null;
        }

        try {
            const response = await api.getProfile();
            if (response.success && response.data) {
                this.customer = response.data;
                this.storeCustomerData(response.data);
                return response.data;
            }
            return null;
        } catch (error) {
            console.error('Error getting customer:', error);
            return null;
        }
    }

    // Store customer data in localStorage
    storeCustomerData(customer) {
        localStorage.setItem('customer_data', JSON.stringify(customer));
    }

    // Get cached customer data
    getCachedCustomer() {
        const data = localStorage.getItem('customer_data');
        return data ? JSON.parse(data) : null;
    }

    // Login
    async login(email, password) {
        try {
            const response = await api.login(email, password);
            if (response.success && response.data) {
                this.token = response.data.access_token;
                this.customer = response.data.customer;
                this.storeCustomerData(response.data.customer);
                return { success: true, customer: response.data.customer };
            }
            return { success: false, error: 'Login failed' };
        } catch (error) {
            console.error('Login error:', error);
            return { success: false, error: error.message };
        }
    }

    // Register
    async register(email, password, fullName, phone = null) {
        try {
            const response = await api.register(email, password, fullName, phone);
            if (response.success && response.data) {
                this.token = response.data.access_token;
                this.customer = response.data.customer;
                this.storeCustomerData(response.data.customer);
                return { success: true, customer: response.data.customer };
            }
            return { success: false, error: 'Registration failed' };
        } catch (error) {
            console.error('Registration error:', error);
            return { success: false, error: error.message };
        }
    }

    // Logout
    logout() {
        this.token = null;
        this.customer = null;
        localStorage.removeItem('auth_token');
        localStorage.removeItem('customer_data');
        localStorage.removeItem('onboarding_data');
        window.location.href = 'index.html';
    }

    // Require authentication (redirect if not logged in)
    requireAuth() {
        if (!this.isAuthenticated()) {
            // Store current URL to redirect after login
            sessionStorage.setItem('redirect_after_login', window.location.href);
            window.location.href = 'index.html';
            return false;
        }
        return true;
    }

    // Redirect after login
    redirectAfterLogin() {
        const redirectUrl = sessionStorage.getItem('redirect_after_login');
        if (redirectUrl) {
            sessionStorage.removeItem('redirect_after_login');
            window.location.href = redirectUrl;
        } else {
            window.location.href = 'dashboard.html';
        }
    }

    // Update profile
    async updateProfile(fullName, phone) {
        try {
            const response = await api.updateProfile(fullName, phone);
            if (response.success && response.data) {
                this.customer = response.data;
                this.storeCustomerData(response.data);
                return { success: true, customer: response.data };
            }
            return { success: false, error: 'Update failed' };
        } catch (error) {
            console.error('Update error:', error);
            return { success: false, error: error.message };
        }
    }

    // Get customer ID
    getCustomerId() {
        const customer = this.getCachedCustomer();
        return customer ? customer.id : null;
    }

    // Get customer email
    getCustomerEmail() {
        const customer = this.getCachedCustomer();
        return customer ? customer.email : null;
    }

    // Get customer name
    getCustomerName() {
        const customer = this.getCachedCustomer();
        return customer ? customer.full_name : null;
    }
}

// Create global auth instance
const auth = new Auth();

// Utility function to show login modal (can be customized)
function showLoginPrompt() {
    if (confirm('You need to login to continue. Would you like to login now?')) {
        window.location.href = 'index.html';
    }
}

// Check authentication on protected pages
function checkAuthOnLoad() {
    const protectedPages = ['dashboard.html', 'onboarding.html'];
    const currentPage = window.location.pathname.split('/').pop();
    
    if (protectedPages.includes(currentPage)) {
        if (!auth.requireAuth()) {
            return false;
        }
    }
    return true;
}

// Run on page load
if (typeof document !== 'undefined') {
    document.addEventListener('DOMContentLoaded', () => {
        checkAuthOnLoad();
    });
}
