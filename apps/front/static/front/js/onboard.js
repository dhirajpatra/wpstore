// Onboarding Flow Module

class OnboardingManager {
    constructor() {
        this.currentStep = 1;
        this.totalSteps = 5;
        this.data = this.loadSavedData();
        this.selectedTemplate = null;
        this.selectedDomain = null;
        this.selectedPlan = null;
    }

    // Load saved data from sessionStorage
    loadSavedData() {
        const saved = sessionStorage.getItem('onboarding_data');
        return saved ? JSON.parse(saved) : {};
    }

    // Save data to sessionStorage
    saveData() {
        sessionStorage.setItem('onboarding_data', JSON.stringify(this.data));
    }

    // Navigate to step
    goToStep(step) {
        if (step < 1 || step > this.totalSteps) return;

        // Hide all step contents
        document.querySelectorAll('.step-content').forEach(el => {
            el.classList.remove('active');
        });

        // Hide all step indicators
        document.querySelectorAll('.step').forEach(el => {
            el.classList.remove('active', 'completed');
        });

        // Show current step
        const stepContent = document.querySelector(`.step-content[data-step="${step}"]`);
        if (stepContent) {
            stepContent.classList.add('active');
        }

        // Update step indicators
        for (let i = 1; i <= this.totalSteps; i++) {
            const stepEl = document.querySelector(`.step[data-step="${i}"]`);
            if (i < step) {
                stepEl.classList.add('completed');
            } else if (i === step) {
                stepEl.classList.add('active');
            }
        }

        this.currentStep = step;
        window.scrollTo(0, 0);
    }

    // Next step
    nextStep() {
        if (this.currentStep < this.totalSteps) {
            this.goToStep(this.currentStep + 1);
        }
    }

    // Previous step
    previousStep() {
        if (this.currentStep > 1) {
            this.goToStep(this.currentStep - 1);
        }
    }

    // Step 1: Account Creation
    async submitAccount(email, fullName, password, phone) {
        try {
            const result = await auth.register(email, password, fullName, phone);
            if (result.success) {
                this.data.customer = result.customer;
                this.saveData();
                return { success: true };
            }
            return { success: false, error: result.error };
        } catch (error) {
            return { success: false, error: error.message };
        }
    }

    // Step 2: Business Info + AI Recommendations
    async submitBusinessInfo(businessName, businessDescription, industry) {
        this.data.businessName = businessName;
        this.data.businessDescription = businessDescription;
        this.data.industry = industry;
        this.saveData();

        // Get AI recommendations
        try {
            const response = await api.getTemplateRecommendation(
                businessDescription,
                industry,
                null,
                []
            );
            return { success: true, recommendations: response };
        } catch (error) {
            console.error('AI recommendation error:', error);
            return { success: true, recommendations: null };
        }
    }

    // Step 3: Load Templates
    async loadTemplates(categoryId = null) {
        try {
            let response;
            if (categoryId) {
                response = await api.getCategoryTemplates(categoryId);
            } else {
                response = await api.getTemplates();
            }

            if (response.success && response.data) {
                return response.data;
            }
            return [];
        } catch (error) {
            console.error('Error loading templates:', error);
            return [];
        }
    }

    // Select Template
    selectTemplate(templateId, templateData) {
        this.selectedTemplate = templateId;
        this.data.template = templateData;
        this.saveData();
    }

    // Step 4: Domain Check
    async checkDomain(domainName) {
        try {
            const response = await api.checkDomain(domainName);
            return response;
        } catch (error) {
            console.error('Domain check error:', error);
            return { success: false, error: error.message };
        }
    }

    // Set Domain
    setDomain(domainName, isSubdomain = false) {
        this.selectedDomain = domainName;
        this.data.domain = {
            name: domainName,
            isSubdomain: isSubdomain
        };
        this.saveData();
    }

    // Step 5: Launch Site
    async launchSite(planId) {
        const customerId = auth.getCustomerId();
        
        if (!customerId) {
            return { success: false, error: 'Not authenticated' };
        }

        try {
            // Create subscription first
            const subscriptionResult = await api.createSubscription(customerId, planId);
            
            if (!subscriptionResult.success) {
                return { success: false, error: 'Failed to create subscription' };
            }

            const subscriptionId = subscriptionResult.data.subscription.id;

            // Register domain if needed
            let domainId = null;
            if (this.data.domain) {
                const domainResult = await api.registerDomain(
                    customerId,
                    this.data.domain.name,
                    this.data.domain.isSubdomain
                );
                if (domainResult.success) {
                    domainId = domainResult.data.id;
                }
            }

            // Provision site
            const siteData = {
                customer_id: customerId,
                subscription_id: subscriptionId,
                template_id: this.selectedTemplate || 1,
                domain_id: domainId,
                site_name: this.data.businessName,
                wp_admin_user: 'admin',
                wp_admin_password: this.generatePassword(),
                wp_admin_email: auth.getCustomerEmail(),
                configuration: {
                    business_description: this.data.businessDescription,
                    industry: this.data.industry
                }
            };

            const provisionResult = await api.provisionSite(siteData);

            if (provisionResult.success) {
                // Clear onboarding data
                sessionStorage.removeItem('onboarding_data');
                return {
                    success: true,
                    siteId: provisionResult.data.site_id,
                    message: provisionResult.data.message
                };
            }

            return { success: false, error: 'Site provisioning failed' };

        } catch (error) {
            console.error('Launch error:', error);
            return { success: false, error: error.message };
        }
    }

    // Generate random password
    generatePassword() {
        const chars = 'ABCDEFGHJKLMNPQRSTUVWXYZabcdefghijkmnpqrstuvwxyz23456789@#$';
        let password = '';
        for (let i = 0; i < 12; i++) {
            password += chars.charAt(Math.floor(Math.random() * chars.length));
        }
        return password;
    }

    // Get summary for final step
    getSummary() {
        return {
            plan: this.data.plan || 'Basic',
            template: this.data.template?.name || 'Not selected',
            domain: this.data.domain?.name || 'Not selected',
            businessName: this.data.businessName || ''
        };
    }
}

// Create global instance
const onboarding = new OnboardingManager();

// Global navigation functions
function nextStep() {
    onboarding.nextStep();
}

function previousStep() {
    onboarding.previousStep();
}

// Initialize onboarding page
if (typeof document !== 'undefined') {
    document.addEventListener('DOMContentLoaded', () => {
        // Check if we're on onboarding page
        if (!window.location.pathname.includes('onboarding.html')) {
            return;
        }

        // Pre-fill email if available
        const trialEmail = sessionStorage.getItem('trial_email');
        if (trialEmail) {
            const emailInput = document.getElementById('email');
            if (emailInput) {
                emailInput.value = trialEmail;
            }
        }

        // Pre-select plan if available
        const selectedPlan = sessionStorage.getItem('selected_plan');
        if (selectedPlan) {
            onboarding.data.plan = selectedPlan;
        }

        // Step 1: Account Form
        const accountForm = document.getElementById('accountForm');
        if (accountForm) {
            accountForm.addEventListener('submit', async (e) => {
                e.preventDefault();
                const submitBtn = accountForm.querySelector('button[type="submit"]');
                submitBtn.disabled = true;
                submitBtn.innerHTML = '<i class="fas fa-spinner fa-spin"></i> Creating account...';

                const result = await onboarding.submitAccount(
                    document.getElementById('email').value,
                    document.getElementById('fullName').value,
                    document.getElementById('password').value,
                    document.getElementById('phone').value || null
                );

                if (result.success) {
                    onboarding.nextStep();
                } else {
                    alert('Error: ' + result.error);
                    submitBtn.disabled = false;
                    submitBtn.innerHTML = 'Next <i class="fas fa-arrow-right ms-2"></i>';
                }
            });
        }

        // Step 2: Business Form
        const businessForm = document.getElementById('businessForm');
        if (businessForm) {
            businessForm.addEventListener('submit', async (e) => {
                e.preventDefault();
                const submitBtn = businessForm.querySelector('button[type="submit"]');
                submitBtn.disabled = true;
                submitBtn.innerHTML = '<i class="fas fa-spinner fa-spin"></i> Getting AI suggestions...';

                const result = await onboarding.submitBusinessInfo(
                    document.getElementById('businessName').value,
                    document.getElementById('businessDescription').value,
                    document.getElementById('industry').value
                );

                if (result.success) {
                    // Show AI recommendations if available
                    if (result.recommendations && result.recommendations.success) {
                        const aiSuggestion = document.getElementById('aiSuggestion');
                        const aiText = document.getElementById('aiRecommendationText');
                        if (aiSuggestion && aiText) {
                            aiText.textContent = result.recommendations.recommendations;
                            aiSuggestion.style.display = 'block';
                        }
                    }

                    // Load templates
                    await loadTemplatesForSelection();
                    onboarding.nextStep();
                } else {
                    alert('Error loading templates');
                    submitBtn.disabled = false;
                    submitBtn.innerHTML = 'Get AI Suggestions <i class="fas fa-robot ms-2"></i>';
                }
            });
        }

        // Step 4: Domain Form
        const domainForm = document.getElementById('domainForm');
        if (domainForm) {
            const checkDomainBtn = document.getElementById('checkDomainBtn');
            const domainResult = document.getElementById('domainResult');

            if (checkDomainBtn) {
                checkDomainBtn.addEventListener('click', async () => {
                    const domainName = document.getElementById('domainName').value;
                    if (!domainName) return;

                    checkDomainBtn.disabled = true;
                    checkDomainBtn.innerHTML = '<i class="fas fa-spinner fa-spin"></i>';

                    const result = await onboarding.checkDomain(domainName + '.com');

                    if (result.success && result.data) {
                        if (result.data.available) {
                            domainResult.className = 'alert alert-success';
                            domainResult.innerHTML = `<i class="fas fa-check-circle"></i> ${domainName}.com is available!`;
                        } else {
                            domainResult.className = 'alert alert-warning';
                            domainResult.innerHTML = `<i class="fas fa-times-circle"></i> ${domainName}.com is not available. Try another name.`;
                        }
                        domainResult.style.display = 'block';
                    }

                    checkDomainBtn.disabled = false;
                    checkDomainBtn.innerHTML = 'Check Availability';
                });
            }

            domainForm.addEventListener('submit', (e) => {
                e.preventDefault();
                const domainName = document.getElementById('domainName').value;
                const useSubdomain = document.getElementById('useSubdomain').checked;

                if (useSubdomain) {
                    onboarding.setDomain(domainName + '.dhanasutra.online', true);
                } else {
                    onboarding.setDomain(domainName + '.com', false);
                }

                // Update summary
                updateSummary();
                onboarding.nextStep();
            });
        }

        // Step 5: Launch Button
        const launchBtn = document.getElementById('launchSiteBtn');
        if (launchBtn) {
            launchBtn.addEventListener('click', async () => {
                if (!confirm('Ready to launch your site?')) return;

                launchBtn.disabled = true;
                launchBtn.innerHTML = '<i class="fas fa-spinner fa-spin me-2"></i> Launching...';

                const result = await onboarding.launchSite(1); // Default to plan ID 1

                if (result.success) {
                    alert('Success! Your site is being created. Redirecting to dashboard...');
                    window.location.href = 'dashboard.html';
                } else {
                    alert('Error: ' + result.error);
                    launchBtn.disabled = false;
                    launchBtn.innerHTML = '<i class="fas fa-rocket me-2"></i> Launch My Site';
                }
            });
        }
    });
}

// Helper Functions
async function loadTemplatesForSelection() {
    const templates = await onboarding.loadTemplates();
    const grid = document.getElementById('templateGrid');
    const selectBtn = document.getElementById('selectTemplateBtn');

    if (!grid) return;

    grid.innerHTML = '';

    templates.forEach(template => {
        const card = document.createElement('div');
        card.className = 'template-card';
        card.innerHTML = `
            <h5>${template.name}</h5>
            <p class="text-muted small">${template.description || 'No description'}</p>
        `;

        card.addEventListener('click', () => {
            document.querySelectorAll('.template-card').forEach(c => c.classList.remove('selected'));
            card.classList.add('selected');
            onboarding.selectTemplate(template.id, template);
            if (selectBtn) selectBtn.disabled = false;
        });

        grid.appendChild(card);
    });
}

function updateSummary() {
    const summary = onboarding.getSummary();
    
    const elements = {
        summaryPlan: document.getElementById('summaryPlan'),
        summaryTemplate: document.getElementById('summaryTemplate'),
        summaryDomain: document.getElementById('summaryDomain'),
        summaryTotal: document.getElementById('summaryTotal')
    };

    if (elements.summaryPlan) elements.summaryPlan.textContent = summary.plan;
    if (elements.summaryTemplate) elements.summaryTemplate.textContent = summary.template;
    if (elements.summaryDomain) elements.summaryDomain.textContent = summary.domain;
}
