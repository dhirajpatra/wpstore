// Dashboard Module

class Dashboard {
    constructor() {
        this.customer = null;
        this.sites = [];
        this.subscriptions = [];
        this.domains = [];
        this.payments = [];
        this.chatSessionId = this.generateSessionId();
    }

    // Initialize dashboard
    async init() {
        // Require authentication
        if (!auth.requireAuth()) {
            return;
        }

        // Load customer data
        await this.loadCustomerData();
        
        // Load dashboard data
        await this.loadDashboardData();

        // Setup event listeners
        this.setupEventListeners();

        // Show initial section
        this.showSection('overview');
    }

    // Load customer data
    async loadCustomerData() {
        try {
            this.customer = await auth.getCurrentCustomer();
            if (this.customer) {
                this.updateUserInfo();
            }
        } catch (error) {
            console.error('Error loading customer:', error);
        }
    }

    // Update user info in UI
    updateUserInfo() {
        const userName = document.getElementById('userName');
        const userAvatar = document.getElementById('userAvatar');

        if (userName && this.customer) {
            userName.textContent = this.customer.full_name;
        }

        if (userAvatar && this.customer) {
            const initials = this.customer.full_name
                .split(' ')
                .map(n => n[0])
                .join('')
                .toUpperCase();
            userAvatar.textContent = initials;
        }
    }

    // Load all dashboard data
    async loadDashboardData() {
        if (!this.customer) return;

        try {
            await Promise.all([
                this.loadSites(),
                this.loadSubscriptions(),
                this.loadDomains(),
                this.loadPayments()
            ]);

            this.updateStatCards();
            this.renderRecentSites();
        } catch (error) {
            console.error('Error loading dashboard data:', error);
        }
    }

    // Load sites
    async loadSites() {
        try {
            const response = await api.getCustomerSites(this.customer.id);
            if (response.success && response.data) {
                this.sites = response.data;
            }
        } catch (error) {
            console.error('Error loading sites:', error);
            this.sites = [];
        }
    }

    // Load subscriptions
    async loadSubscriptions() {
        try {
            const response = await api.getCustomerSubscriptions(this.customer.id);
            if (response.success && response.data) {
                this.subscriptions = response.data;
            }
        } catch (error) {
            console.error('Error loading subscriptions:', error);
            this.subscriptions = [];
        }
    }

    // Load domains
    async loadDomains() {
        try {
            const response = await api.get(API_CONFIG.ENDPOINTS.GET_CUSTOMER_DOMAINS(this.customer.id));
            if (response.success && response.data) {
                this.domains = response.data;
            }
        } catch (error) {
            console.error('Error loading domains:', error);
            this.domains = [];
        }
    }

    // Load payments
    async loadPayments() {
        try {
            const response = await api.get(API_CONFIG.ENDPOINTS.GET_CUSTOMER_PAYMENTS(this.customer.id));
            if (response.success && response.data) {
                this.payments = response.data;
            }
        } catch (error) {
            console.error('Error loading payments:', error);
            this.payments = [];
        }
    }

    // Update stat cards
    updateStatCards() {
        const totalSites = document.getElementById('totalSites');
        const activeSites = document.getElementById('activeSites');
        const pendingSites = document.getElementById('pendingSites');
        const totalDomains = document.getElementById('totalDomains');

        if (totalSites) totalSites.textContent = this.sites.length;
        
        const active = this.sites.filter(s => s.status === 'active').length;
        if (activeSites) activeSites.textContent = active;

        const pending = this.sites.filter(s => s.status === 'provisioning' || s.status === 'pending').length;
        if (pendingSites) pendingSites.textContent = pending;

        if (totalDomains) totalDomains.textContent = this.domains.length;
    }

    // Render recent sites
    renderRecentSites() {
        const container = document.getElementById('recentSites');
        if (!container) return;

        if (this.sites.length === 0) {
            container.innerHTML = `
                <div class="empty-state">
                    <i class="fas fa-globe"></i>
                    <h5>No sites yet</h5>
                    <p>Create your first site to get started</p>
                    <a href="onboarding.html" class="btn btn-primary">Create Site</a>
                </div>
            `;
            return;
        }

        const recent = this.sites.slice(0, 3);
        container.innerHTML = recent.map(site => this.renderSiteCard(site)).join('');
    }

    // Render site card
    renderSiteCard(site) {
        const statusClass = site.status.toLowerCase();
        return `
            <div class="site-card">
                <div class="site-card-header">
                    <h5>${site.site_name}</h5>
                    <span class="site-status ${statusClass}">${site.status}</span>
                </div>
                <div class="site-card-body">
                    <p>${site.site_url || 'Provisioning...'}</p>
                </div>
                <div class="site-card-footer">
                    ${site.status === 'active' ? `
                        <a href="${site.site_url}" target="_blank" class="btn btn-sm btn-primary">
                            <i class="fas fa-external-link-alt"></i> Visit Site
                        </a>
                        <a href="${site.wp_admin_url}" target="_blank" class="btn btn-sm btn-outline-primary">
                            <i class="fas fa-cog"></i> Admin
                        </a>
                    ` : `
                        <button class="btn btn-sm btn-outline-primary" onclick="dashboard.checkSiteStatus(${site.id})">
                            <i class="fas fa-sync"></i> Check Status
                        </button>
                    `}
                </div>
            </div>
        `;
    }

    // Check site status
    async checkSiteStatus(siteId) {
        try {
            const response = await api.getSiteStatus(siteId);
            if (response.success && response.data) {
                const { site, job } = response.data;
                
                if (job) {
                    alert(`Site Status: ${site.status}\nProgress: ${job.progress_percentage}%\nCurrent Step: ${job.current_step || 'Processing'}`);
                } else {
                    alert(`Site Status: ${site.status}`);
                }

                // Reload sites if status changed
                await this.loadSites();
                this.renderSitesList();
            }
        } catch (error) {
            alert('Error checking status: ' + error.message);
        }
    }

    // Render sites list
    renderSitesList() {
        const container = document.getElementById('sitesList');
        if (!container) return;

        if (this.sites.length === 0) {
            container.innerHTML = `
                <div class="empty-state">
                    <i class="fas fa-globe"></i>
                    <h5>No sites yet</h5>
                    <p>Create your first site to get started</p>
                    <a href="onboarding.html" class="btn btn-primary">Create Site</a>
                </div>
            `;
            return;
        }

        container.innerHTML = this.sites.map(site => this.renderSiteCard(site)).join('');
    }

    // Render subscription info
    renderSubscriptionInfo() {
        const container = document.getElementById('subscriptionInfo');
        if (!container) return;

        if (this.subscriptions.length === 0) {
            container.innerHTML = `
                <div class="alert alert-info">
                    <h5>No active subscription</h5>
                    <p>Choose a plan to get started</p>
                    <a href="index.html#pricing" class="btn btn-primary">View Plans</a>
                </div>
            `;
            return;
        }

        const currentSub = this.subscriptions[0];
        container.innerHTML = `
            <div class="dashboard-card">
                <div class="card-body">
                    <h5>${currentSub.plan.name} Plan</h5>
                    <p class="h3">Rs.${currentSub.plan.price}/month</p>
                    <p>Status: <span class="badge bg-success">${currentSub.subscription.status}</span></p>
                    <p>Started: ${new Date(currentSub.subscription.start_date).toLocaleDateString()}</p>
                    ${currentSub.subscription.end_date ? `<p>Ends: ${new Date(currentSub.subscription.end_date).toLocaleDateString()}</p>` : ''}
                    <hr>
                    <h6>Features:</h6>
                    <ul>
                        ${Object.entries(currentSub.plan.features || {}).map(([key, value]) => 
                            `<li>${key.replace(/_/g, ' ')}: ${value === true ? '✓' : value}</li>`
                        ).join('')}
                    </ul>
                    <button class="btn btn-outline-primary">Upgrade Plan</button>
                </div>
            </div>
        `;
    }

    // Render domains list
    renderDomainsList() {
        const container = document.getElementById('domainsList');
        if (!container) return;

        if (this.domains.length === 0) {
            container.innerHTML = `
                <div class="empty-state">
                    <i class="fas fa-link"></i>
                    <h5>No domains yet</h5>
                    <p>Add a domain to your site</p>
                </div>
            `;
            return;
        }

        container.innerHTML = `
            <div class="table-responsive">
                <table class="table">
                    <thead>
                        <tr>
                            <th>Domain</th>
                            <th>Type</th>
                            <th>Status</th>
                            <th>SSL</th>
                            <th>Actions</th>
                        </tr>
                    </thead>
                    <tbody>
                        ${this.domains.map(domain => `
                            <tr>
                                <td>${domain.domain_name}</td>
                                <td>${domain.is_subdomain ? 'Subdomain' : 'Custom Domain'}</td>
                                <td><span class="badge bg-${domain.status === 'active' ? 'success' : 'warning'}">${domain.status}</span></td>
                                <td><span class="badge bg-${domain.ssl_status === 'active' ? 'success' : 'secondary'}">${domain.ssl_status}</span></td>
                                <td>
                                    <button class="btn btn-sm btn-outline-primary">Manage</button>
                                </td>
                            </tr>
                        `).join('')}
                    </tbody>
                </table>
            </div>
        `;
    }

    // Render billing info
    renderBillingInfo() {
        const container = document.getElementById('billingInfo');
        if (!container) return;

        if (this.payments.length === 0) {
            container.innerHTML = `
                <div class="alert alert-info">
                    <h5>No payment history</h5>
                    <p>Your payment history will appear here</p>
                </div>
            `;
            return;
        }

        container.innerHTML = `
            <div class="table-responsive">
                <table class="table">
                    <thead>
                        <tr>
                            <th>Date</th>
                            <th>Amount</th>
                            <th>Status</th>
                            <th>Method</th>
                            <th>Invoice</th>
                        </tr>
                    </thead>
                    <tbody>
                        ${this.payments.map(payment => `
                            <tr>
                                <td>${new Date(payment.created_at).toLocaleDateString()}</td>
                                <td>Rs.${payment.amount}</td>
                                <td><span class="badge bg-${payment.status === 'completed' ? 'success' : 'warning'}">${payment.status}</span></td>
                                <td>${payment.payment_method || payment.gateway}</td>
                                <td><button class="btn btn-sm btn-outline-primary">View</button></td>
                            </tr>
                        `).join('')}
                    </tbody>
                </table>
            </div>
        `;
    }

    // Show section
    showSection(sectionName) {
        // Update menu
        document.querySelectorAll('.sidebar-menu li').forEach(li => {
            li.classList.remove('active');
            const link = li.querySelector('a');
            if (link && link.dataset.section === sectionName) {
                li.classList.add('active');
            }
        });

        // Update content
        document.querySelectorAll('.content-section').forEach(section => {
            section.classList.remove('active');
        });

        const section = document.getElementById(`${sectionName}-section`);
        if (section) {
            section.classList.add('active');
        }

        // Update page title
        const pageTitle = document.getElementById('pageTitle');
        if (pageTitle) {
            pageTitle.textContent = sectionName.charAt(0).toUpperCase() + sectionName.slice(1);
        }

        // Load section-specific data
        switch(sectionName) {
            case 'sites':
                this.renderSitesList();
                break;
            case 'subscription':
                this.renderSubscriptionInfo();
                break;
            case 'domains':
                this.renderDomainsList();
                break;
            case 'billing':
                this.renderBillingInfo();
                break;
            case 'settings':
                this.loadSettings();
                break;
        }
    }

    // Load settings
    loadSettings() {
        if (!this.customer) return;

        const settingsFullName = document.getElementById('settingsFullName');
        const settingsEmail = document.getElementById('settingsEmail');
        const settingsPhone = document.getElementById('settingsPhone');

        if (settingsFullName) settingsFullName.value = this.customer.full_name;
        if (settingsEmail) settingsEmail.value = this.customer.email;
        if (settingsPhone) settingsPhone.value = this.customer.phone || '';
    }

    // Setup event listeners
    setupEventListeners() {
        // Sidebar navigation
        document.querySelectorAll('.sidebar-menu a').forEach(link => {
            link.addEventListener('click', (e) => {
                e.preventDefault();
                const section = link.dataset.section;
                if (section) {
                    this.showSection(section);
                }
            });
        });

        // Logout button
        const logoutBtn = document.getElementById('logoutBtn');
        if (logoutBtn) {
            logoutBtn.addEventListener('click', () => {
                if (confirm('Are you sure you want to logout?')) {
                    auth.logout();
                }
            });
        }

        // Settings form
        const settingsForm = document.getElementById('settingsForm');
        if (settingsForm) {
            settingsForm.addEventListener('submit', async (e) => {
                e.preventDefault();
                await this.saveSettings();
            });
        }

        // Chat functionality
        this.setupChat();
    }

    // Setup chat
    setupChat() {
        const chatInput = document.getElementById('chatInput');
        const sendBtn = document.getElementById('sendChatBtn');

        if (chatInput && sendBtn) {
            const sendMessage = async () => {
                const message = chatInput.value.trim();
                if (!message) return;

                // Add user message to chat
                this.addChatMessage(message, 'user');
                chatInput.value = '';

                // Send to AI
                try {
                    const response = await api.chatWithSupport(message, this.chatSessionId);
                    if (response.success && response.response) {
                        this.addChatMessage(response.response, 'bot');
                    }
                } catch (error) {
                    this.addChatMessage('Sorry, I encountered an error. Please try again.', 'bot');
                }
            };

            sendBtn.addEventListener('click', sendMessage);
            chatInput.addEventListener('keypress', (e) => {
                if (e.key === 'Enter') {
                    sendMessage();
                }
            });
        }
    }

    // Add chat message
    addChatMessage(text, type) {
        const container = document.getElementById('chatMessages');
        if (!container) return;

        const messageDiv = document.createElement('div');
        messageDiv.className = `chat-message ${type}`;
        messageDiv.innerHTML = `
            <div class="message-avatar">
                <i class="fas fa-${type === 'bot' ? 'robot' : 'user'}"></i>
            </div>
            <div class="message-content">
                <p>${text}</p>
            </div>
        `;

        container.appendChild(messageDiv);
        container.scrollTop = container.scrollHeight;
    }

    // Save settings
    async saveSettings() {
        const fullName = document.getElementById('settingsFullName').value;
        const phone = document.getElementById('settingsPhone').value;

        try {
            const result = await auth.updateProfile(fullName, phone);
            if (result.success) {
                alert('Settings saved successfully!');
                this.customer = result.customer;
                this.updateUserInfo();
            } else {
                alert('Error saving settings: ' + result.error);
            }
        } catch (error) {
            alert('Error: ' + error.message);
        }
    }

    // Generate session ID
    generateSessionId() {
        return 'session_' + Date.now() + '_' + Math.random().toString(36).substr(2, 9);
    }
}

// Create global instance
const dashboard = new Dashboard();

// Global function to show section
function showSection(sectionName) {
    dashboard.showSection(sectionName);
}

// Initialize on page load
if (typeof document !== 'undefined') {
    document.addEventListener('DOMContentLoaded', () => {
        // Only initialize if we're on dashboard page
        if (window.location.pathname.includes('dashboard.html')) {
            dashboard.init();
        }
    });
}
