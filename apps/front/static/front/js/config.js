// API Configuration
const API_CONFIG = {
    BASE_URL: 'http://localhost:8000', // Change to your production URL
    ENDPOINTS: {
        // Authentication
        REGISTER: '/auth/register',
        LOGIN: '/auth/login',
        GET_PROFILE: '/auth/me',
        UPDATE_PROFILE: '/auth/me',
        
        // Subscriptions
        GET_PLANS: '/subscriptions/plans',
        GET_PLAN: (id) => `/subscriptions/plans/${id}`,
        CREATE_SUBSCRIPTION: '/subscriptions',
        GET_CUSTOMER_SUBSCRIPTIONS: (customerId) => `/subscriptions/customer/${customerId}`,
        
        // Templates
        GET_CATEGORIES: '/templates/categories',
        GET_TEMPLATES: '/templates',
        GET_CATEGORY_TEMPLATES: (categoryId) => `/templates/categories/${categoryId}/templates`,
        GET_TEMPLATE: (id) => `/templates/${id}`,
        
        // Domains
        CHECK_DOMAIN: '/domains/check',
        REGISTER_DOMAIN: '/domains/register',
        GET_CUSTOMER_DOMAINS: (customerId) => `/domains/customer/${customerId}`,
        
        // Site Provisioning
        PROVISION_SITE: '/sites/provision',
        GET_SITE_STATUS: (siteId) => `/sites/${siteId}/status`,
        GET_SITE: (siteId) => `/sites/${siteId}`,
        GET_CUSTOMER_SITES: (customerId) => `/sites/customer/${customerId}`,
        
        // Payments
        CREATE_ORDER: '/payments/create-order',
        PROCESS_PAYMENT: '/payments/process',
        VERIFY_PAYMENT: '/payments/verify',
        GET_CUSTOMER_PAYMENTS: (customerId) => `/payments/customer/${customerId}`,
        
        // AI Agents
        AI_TEMPLATE_RECOMMEND: '/ai/template-recommend',
        AI_CHAT: '/ai/chat',
        AI_PRODUCT_DESCRIPTION: '/ai/content/product-description',
        AI_BLOG_POST: '/ai/content/blog-post',
        AI_HOMEPAGE_COPY: '/ai/content/homepage-copy',
        
        // Health
        HEALTH: '/health',
        SERVICES_HEALTH: '/services/health'
    }
};

// Helper function to get full URL
const getApiUrl = (endpoint) => {
    return `${API_CONFIG.BASE_URL}${endpoint}`;
};

// Export for use in other files
if (typeof module !== 'undefined' && module.exports) {
    module.exports = { API_CONFIG, getApiUrl };
}
