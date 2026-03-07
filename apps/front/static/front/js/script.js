// Enhanced script.js with API integration

// Counter Animation
const counters = document.querySelectorAll('.counter');

const animateCounter = (counter) => {
    const target = parseInt(counter.getAttribute('data-target'));
    const duration = 2000;
    const increment = target / (duration / 16);
    let current = 0;
    
    const updateCounter = () => {
        current += increment;
        if (current < target) {
            counter.textContent = Math.floor(current);
            requestAnimationFrame(updateCounter);
        } else {
            counter.textContent = target + (target >= 1000 ? '+' : '');
        }
    };
    
    updateCounter();
};

// Intersection Observer for counters
const observerOptions = {
    threshold: 0.5,
    rootMargin: '0px'
};

const observer = new IntersectionObserver((entries) => {
    entries.forEach(entry => {
        if (entry.isIntersecting) {
            const counter = entry.target;
            animateCounter(counter);
            observer.unobserve(counter);
        }
    });
}, observerOptions);

counters.forEach(counter => observer.observe(counter));

// Enhanced Form submission with API integration
document.getElementById('trialForm').addEventListener('submit', async function(e) {
    e.preventDefault();
    const email = this.querySelector('input[type="email"]').value;
    const submitBtn = this.querySelector('button[type="submit"]');
    
    // Disable button and show loading
    submitBtn.disabled = true;
    submitBtn.innerHTML = '<i class="fas fa-spinner fa-spin me-2"></i>Processing...';
    
    try {
        // Store email in session for onboarding
        sessionStorage.setItem('trial_email', email);
        
        // Redirect to onboarding page
        window.location.href = 'onboarding.html';
        
    } catch (error) {
        console.error('Error:', error);
        alert('An error occurred. Please try again.');
        submitBtn.disabled = false;
        submitBtn.innerHTML = 'Start free trial <i class="fas fa-arrow-right ms-2"></i>';
    }
});

// Pricing card click handlers
document.querySelectorAll('.pricing-card button').forEach(button => {
    button.addEventListener('click', function() {
        const pricingCard = this.closest('.pricing-card');
        const planName = pricingCard.querySelector('h3').textContent;
        
        // Store selected plan
        sessionStorage.setItem('selected_plan', planName);
        
        // Redirect to onboarding
        window.location.href = 'onboarding.html';
    });
});

// Smooth scrolling for navigation links
document.querySelectorAll('a[href^="#"]').forEach(anchor => {
    anchor.addEventListener('click', function (e) {
        e.preventDefault();
        const target = document.querySelector(this.getAttribute('href'));
        if (target) {
            target.scrollIntoView({
                behavior: 'smooth',
                block: 'start'
            });
        }
    });
});

// Add scroll animation to elements
const animateOnScroll = () => {
    const elements = document.querySelectorAll('.feature-card, .testimonial-card, .pricing-card');
    
    elements.forEach(element => {
        const elementTop = element.getBoundingClientRect().top;
        const windowHeight = window.innerHeight;
        
        if (elementTop < windowHeight - 100) {
            element.style.opacity = '1';
            element.style.transform = 'translateY(0)';
        }
    });
};

// Set initial state
document.querySelectorAll('.feature-card, .testimonial-card, .pricing-card').forEach(element => {
    element.style.opacity = '0';
    element.style.transform = 'translateY(30px)';
    element.style.transition = 'all 0.6s ease-out';
});

// Run animation on scroll
window.addEventListener('scroll', animateOnScroll);
animateOnScroll(); // Run once on load

// Check if user is already logged in
document.addEventListener('DOMContentLoaded', () => {
    const token = localStorage.getItem('auth_token');
    if (token) {
        // Update login button to show dashboard
        const loginBtn = document.querySelector('.btn-login');
        if (loginBtn) {
            loginBtn.textContent = 'Dashboard';
            loginBtn.href = 'dashboard.html';
        }
    }
});

// Load pricing dynamically from API
async function loadPricingPlans() {
    try {
        const response = await api.getPlans();
        if (response.success && response.data) {
            updatePricingCards(response.data);
        }
    } catch (error) {
        console.error('Error loading plans:', error);
        // Keep static pricing as fallback
    }
}

function updatePricingCards(plans) {
    plans.forEach(plan => {
        // Update pricing cards with actual data from backend
        const planCard = document.querySelector(`[data-plan="${plan.plan_type}"]`);
        if (planCard) {
            const priceElement = planCard.querySelector('.price');
            if (priceElement) {
                priceElement.innerHTML = `Rs.${plan.price}<span class="price-period">/mo</span>`;
            }
        }
    });
}

// Initialize - Load pricing on page load
if (typeof api !== 'undefined') {
    loadPricingPlans();
}
