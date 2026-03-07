// API Integration Layer
class APIClient {
    constructor() {
        this.baseURL = API_CONFIG.BASE_URL;
        this.token = localStorage.getItem('auth_token');
    }

    // Get auth headers
    getHeaders() {
        const headers = {
            'Content-Type': 'application/json'
        };
        
        if (this.token) {
            headers['Authorization'] = `Bearer ${this.token}`;
        }
        
        return headers;
    }

    // Generic request method
    async request(endpoint, options = {}) {
        const url = `${this.baseURL}${endpoint}`;
        const config = {
            ...options,
            headers: this.getHeaders()
        };

        try {
            const response = await fetch(url, config);
            const data = await response.json();

            if (!response.ok) {
                throw new Error(data.detail || data.message || 'Request failed');
            }

            return data;
        } catch (error) {
            console.error('API Error:', error);
            throw error;
        }
    }

    // GET request
    async get(endpoint) {
        return this.request(endpoint, { method: 'GET' });
    }

    // POST request
    async post(endpoint, data) {
        return this.request(endpoint, {
            method: 'POST',
            body: JSON.stringify(data)
        });
    }

    // PUT request
    async put(endpoint, data) {
        return this.request(endpoint, {
            method: 'PUT',
            body: JSON.stringify(data)
        });
    }

    // DELETE request
    async delete(endpoint) {
        return this.request(endpoint, { method: 'DELETE' });
    }

    // Set auth token
    setToken(token) {
        this.token = token;
        localStorage.setItem('auth_token', token);
    }

    // Clear auth token
    clearToken() {
        this.token = null;
        localStorage.removeItem('auth_token');
    }
}

// Specific API Methods
class DhanasutraAPI extends APIClient {
    // Authentication
    async register(email, password, fullName, phone = null) {
        const data = await this.post(API_CONFIG.ENDPOINTS.REGISTER, {
            email,
            password,
            full_name: fullName,
            phone
        });
        
        if (data.data && data.data.access_token) {
            this.setToken(data.data.access_token);
        }
        
        return data;
    }

    async login(email, password) {
        const data = await this.post(API_CONFIG.ENDPOINTS.LOGIN, {
            email,
            password
        });
        
        if (data.data && data.data.access_token) {
            this.setToken(data.data.access_token);
        }
        
        return data;
    }

    async getProfile() {
        return this.get(API_CONFIG.ENDPOINTS.GET_PROFILE);
    }

    async updateProfile(fullName, phone) {
        return this.put(API_CONFIG.ENDPOINTS.UPDATE_PROFILE, {
            full_name: fullName,
            phone
        });
    }

    logout() {
        this.clearToken();
        window.location.href = 'index.html';
    }

    // Subscriptions
    async getPlans() {
        return this.get(API_CONFIG.ENDPOINTS.GET_PLANS);
    }

    async getPlan(planId) {
        return this.get(API_CONFIG.ENDPOINTS.GET_PLAN(planId));
    }

    async createSubscription(customerId, planId) {
        return this.post(API_CONFIG.ENDPOINTS.CREATE_SUBSCRIPTION, {
            customer_id: customerId,
            plan_id: planId
        });
    }

    async getCustomerSubscriptions(customerId) {
        return this.get(API_CONFIG.ENDPOINTS.GET_CUSTOMER_SUBSCRIPTIONS(customerId));
    }

    // Templates
    async getCategories() {
        return this.get(API_CONFIG.ENDPOINTS.GET_CATEGORIES);
    }

    async getTemplates() {
        return this.get(API_CONFIG.ENDPOINTS.GET_TEMPLATES);
    }

    async getCategoryTemplates(categoryId) {
        return this.get(API_CONFIG.ENDPOINTS.GET_CATEGORY_TEMPLATES(categoryId));
    }

    async getTemplate(templateId) {
        return this.get(API_CONFIG.ENDPOINTS.GET_TEMPLATE(templateId));
    }

    // Domains
    async checkDomain(domainName) {
        return this.post(API_CONFIG.ENDPOINTS.CHECK_DOMAIN, {
            domain_name: domainName
        });
    }

    async registerDomain(customerId, domainName, isSubdomain = false) {
        return this.post(API_CONFIG.ENDPOINTS.REGISTER_DOMAIN, {
            customer_id: customerId,
            domain_name: domainName,
            is_subdomain: isSubdomain
        });
    }

    // Site Provisioning
    async provisionSite(siteData) {
        return this.post(API_CONFIG.ENDPOINTS.PROVISION_SITE, siteData);
    }

    async getSiteStatus(siteId) {
        return this.get(API_CONFIG.ENDPOINTS.GET_SITE_STATUS(siteId));
    }

    async getSite(siteId) {
        return this.get(API_CONFIG.ENDPOINTS.GET_SITE(siteId));
    }

    async getCustomerSites(customerId) {
        return this.get(API_CONFIG.ENDPOINTS.GET_CUSTOMER_SITES(customerId));
    }

    // Payments
    async createPaymentOrder(amount, currency = 'INR') {
        return this.post(API_CONFIG.ENDPOINTS.CREATE_ORDER, {
            amount,
            currency
        });
    }

    async processPayment(paymentData) {
        return this.post(API_CONFIG.ENDPOINTS.PROCESS_PAYMENT, paymentData);
    }

    async verifyPayment(paymentId, gatewayPaymentId, gatewayOrderId, gatewaySignature) {
        return this.post(API_CONFIG.ENDPOINTS.VERIFY_PAYMENT, {
            payment_id: paymentId,
            gateway_payment_id: gatewayPaymentId,
            gateway_order_id: gatewayOrderId,
            gateway_signature: gatewaySignature
        });
    }

    // AI Agents
    async getTemplateRecommendation(businessDescription, industry, budget, featuresNeeded) {
        return this.post(API_CONFIG.ENDPOINTS.AI_TEMPLATE_RECOMMEND, {
            business_description: businessDescription,
            industry,
            budget,
            features_needed: featuresNeeded
        });
    }

    async chatWithSupport(message, sessionId = null) {
        return this.post(API_CONFIG.ENDPOINTS.AI_CHAT, {
            message,
            session_id: sessionId
        });
    }

    async generateProductDescription(productName, category, keyFeatures, targetAudience = null) {
        return this.post(API_CONFIG.ENDPOINTS.AI_PRODUCT_DESCRIPTION, {
            product_name: productName,
            category,
            key_features: keyFeatures,
            target_audience: targetAudience
        });
    }

    async generateBlogPost(topic, keywords, tone = 'professional') {
        return this.post(API_CONFIG.ENDPOINTS.AI_BLOG_POST, {
            topic,
            keywords,
            tone
        });
    }

    async generateHomepageCopy(businessName, businessType, uniqueValueProp) {
        return this.post(API_CONFIG.ENDPOINTS.AI_HOMEPAGE_COPY, {
            business_name: businessName,
            business_type: businessType,
            unique_value_prop: uniqueValueProp
        });
    }

    // Health Check
    async checkHealth() {
        return this.get(API_CONFIG.ENDPOINTS.HEALTH);
    }

    async checkServicesHealth() {
        return this.get(API_CONFIG.ENDPOINTS.SERVICES_HEALTH);
    }
}

// Create global API instance
const api = new DhanasutraAPI();
