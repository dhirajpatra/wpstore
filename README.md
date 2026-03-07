# WPStore — Django Monolithic Application

Order management system for selling pre-configured WooCommerce/WordPress sites.

## Architecture

```
wpstore/
├── apps/
│   ├── accounts/        # User auth, registration, profile
│   ├── subscriptions/   # Plans, Razorpay payment
│   ├── catalog/         # Categories & templates
│   ├── orders/          # 3-step order wizard
│   ├── notifications/   # In-app + email notifications
│   └── adminpanel/      # Admin fulfillment panel
├── templates/           # Bootstrap 5 HTML templates
└── wpstore/             # Django settings & URLs
```

## Quick Start

### Hostinger API Setup

This project uses the Hostinger Python SDK to perform domain availability checks during order setup. You need to set the `HOSTINGER_API_KEY` environment variable with your Hostinger API key:

```bash
export HOSTINGER_API_KEY="your_hostinger_api_key_here"
```

Make sure this variable is available when running Django (e.g. in your `.env`).


```bash
python3 -m venv venv && source venv/bin/activate
pip install -r requirements.txt
cp .env.example .env        # Fill in email, Razorpay keys
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

## Key URLs

- `/`                   Landing page
- `/subscriptions/`     Pricing plans
- `/orders/new/`        New order wizard
- `/manage/`            Admin fulfillment dashboard

## Make User Admin (Staff)

```bash
python manage.py shell -c "
from apps.accounts.models import User
u = User.objects.get(username='yourusername')
u.is_staff = True; u.save()
print('Done')
"
```

## Create Sample Data

> **Note:** Plan prices have been updated to ₹1000, ₹2000, and ₹3000. Running `python manage.py migrate` will adjust existing database records accordingly via a data migration.


```python
# Run in: python manage.py shell
from apps.subscriptions.models import Plan
from apps.catalog.models import Category, Template

Plan.objects.create(name='Basic', slug='basic', price=1000, billing_cycle='monthly',
    max_sites=1, features=['1 WooCommerce Site','Free SSL','Email Setup'])
Plan.objects.create(name='Pro', slug='pro', price=2000, billing_cycle='monthly',
    max_sites=3, features=['3 Sites','Free SSL','Email Setup','Priority Support'], is_featured=True)

cat = Category.objects.create(name='Fashion', slug='fashion', icon='fa-shirt')
Template.objects.create(name='FashionStore Pro', slug='fashionstore-pro', category=cat,
    template_path='/hostinger/templates/fashionstore', is_featured=True,
    features=['WooCommerce','Mobile Responsive','Razorpay','Product Catalog'])
```

## Future: Microservices

Each app is isolated and can be extracted into its own service:
- `accounts` → Auth Service
- `subscriptions` → Billing Service
- `catalog` → Catalog Service
- `orders` → Order Service
- `notifications` → Notification Service
