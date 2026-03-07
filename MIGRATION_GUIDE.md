# Migration Guide: From Django ORM to Repository Pattern

This guide explains how to gradually migrate WPStore from using Django ORM directly to using the repository pattern with Firestore backend.

## Phase 1: Understanding the Repository Pattern

The **repository pattern** acts as an abstraction layer between your application code and the database:

```
Application Code (Views, Services)
           ↓
    Repository (Data Access Layer)
           ↓
    Database Implementation (Firestore, PostgreSQL, etc.)
           ↓
    Database
```

### Benefits

1. **Database Independence** - Switch databases without changing application code
2. **Testability** - Easily mock repositories for unit tests
3. **Maintainability** - Centralized data access logic
4. **Consistency** - All database operations follow same pattern

## Phase 2: Before & After Examples

### Example 1: Getting Active Plans

**Before (Django ORM):**
```python
# views.py
from apps.subscriptions.models import Plan

def plans_view(request):
    plans = Plan.objects.filter(is_active=True).order_by('price')
    return render(request, 'plans.html', {'plans': plans})
```

**After (Repository Pattern):**
```python
# views.py
from core.db.repositories import get_plan_repo

def plans_view(request):
    plan_repo = get_plan_repo()
    plans = plan_repo.get_active_plans()
    return render(request, 'plans.html', {'plans': plans})
```

**Repository Implementation:**
```python
# core/db/repositories.py
class PlanRepository(FirestoreRepository):
    def __init__(self):
        super().__init__('plans')
    
    def get_active_plans(self):
        return self.list(filters={'is_active': True})
```

### Example 2: Getting User's Active Subscription

**Before (Django ORM):**
```python
# views.py
from apps.subscriptions.models import Subscription

def my_subscription_view(request):
    subscription = Subscription.objects.filter(
        user=request.user,
        status='active'
    ).first()
    return render(request, 'subscription.html', {'subscription': subscription})
```

**After (Repository Pattern):**
```python
# views.py
from core.db.repositories import get_subscription_repo

def my_subscription_view(request):
    sub_repo = get_subscription_repo()
    subscription = sub_repo.get_active_for_user(request.user.id)
    return render(request, 'subscription.html', {'subscription': subscription})
```

**Repository Implementation:**
```python
# core/db/repositories.py
class SubscriptionRepository(FirestoreRepository):
    def __init__(self):
        super().__init__('subscriptions')
    
    def get_active_for_user(self, user_id: str):
        results = self.list(filters={
            'user_id': user_id,
            'status': 'active'
        })
        return results[0] if results else None
```

### Example 3: Creating a New Subscription

**Before (Django ORM):**
```python
# views.py
from apps.subscriptions.models import Subscription, Plan
from django.utils import timezone

def create_subscription(request, plan_id):
    plan = Plan.objects.get(id=plan_id)
    subscription = Subscription.objects.create(
        user=request.user,
        plan=plan,
        status='active',
        amount_paid=plan.get_discounted_price(),
        started_at=timezone.now(),
        expires_at=timezone.now() + timedelta(days=365)
    )
    return redirect('subscriptions:my_subscription')
```

**After (Repository Pattern):**
```python
# views.py
from core.db.repositories import get_subscription_repo, get_plan_repo
from datetime import datetime, timedelta

def create_subscription(request, plan_id):
    plan_repo = get_plan_repo()
    sub_repo = get_subscription_repo()
    
    plan = plan_repo.read(plan_id)
    if not plan:
        messages.error(request, 'Plan not found')
        return redirect('subscriptions:plans')
    
    sub_id = sub_repo.create(
        user_id=request.user.id,
        plan_id=plan_id,
        status='active',
        amount_paid=plan.get('discounted_price', plan.get('price')),
        started_at=datetime.utcnow(),
        expires_at=datetime.utcnow() + timedelta(days=365)
    )
    
    messages.success(request, 'Subscription created successfully')
    return redirect('subscriptions:my_subscription')
```

### Example 4: Updating a Record

**Before (Django ORM):**
```python
# views.py
def update_order_status(request, order_id):
    order = Order.objects.get(id=order_id)
    order.status = 'completed'
    order.completed_at = timezone.now()
    order.save()
    return redirect('orders:list')
```

**After (Repository Pattern):**
```python
# views.py
from core.db.repositories import get_order_repo
from datetime import datetime

def update_order_status(request, order_id):
    order_repo = get_order_repo()
    success = order_repo.update(
        order_id,
        status='completed',
        completed_at=datetime.utcnow()
    )
    if success:
        messages.success(request, 'Order status updated')
    else:
        messages.error(request, 'Failed to update order')
    return redirect('orders:list')
```

### Example 5: Deleting a Record

**Before (Django ORM):**
```python
# views.py
def delete_notification(request, notification_id):
    notification = Notification.objects.get(id=notification_id)
    notification.delete()
    return redirect('notifications:list')
```

**After (Repository Pattern):**
```python
# views.py
from core.db.repositories import get_notification_repo

def delete_notification(request, notification_id):
    notif_repo = get_notification_repo()
    success = notif_repo.delete(notification_id)
    if success:
        messages.success(request, 'Notification deleted')
    else:
        messages.error(request, 'Failed to delete notification')
    return redirect('notifications:list')
```

## Phase 3: Migration Strategy

### Step 1: Start with New Features
Implement new features using repositories from the start:
- Don't modify existing views yet
- Create new repositories as needed
- Keep both ORM and repositories running temporarily

### Step 2: Migrate by Module
Work through modules one at a time:
1. `accounts` - User management
2. `subscriptions` - Plans and subscriptions
3. `catalog` - Templates and categories
4. `orders` - Order management
5. `notifications` - Notifications

### Step 3: Migrate Views Gradually

For each module:
```python
# Step 1: Identify all ORM queries
grep -r "\.objects\." apps/module_name/

# Step 2: Create corresponding repository methods
# Edit: core/db/repositories.py

# Step 3: Update views to use repositories
# Edit: apps/module_name/views.py

# Step 4: Test thoroughly
# Test both public API and edge cases

# Step 5: Remove ORM imports
# Delete: from apps.module_name.models import X
```

### Step 4: Remove Django Models (Optional)

Once fully migrated to Firestore:
- Remove Django ORM model definitions
- Remove Django migrations
- Clean up Django admin registrations
- Simplify settings.py (remove database config)

## Phase 4: Data Migration

When ready to fully switch from SQLite/PostgreSQL to Firestore:

### 1. Export Data
```bash
# Export from current database
python manage.py dumpdata > backup.json
```

### 2. Transform Data
```python
# transform.py
import json
from datetime import datetime

with open('backup.json', 'r') as f:
    data = json.load(f)

firestore_data = []
for item in data:
    doc = {
        'id': str(item['pk']),
        'model': item['model'],
    }
    doc.update(item['fields'])
    # Convert timestamps
    for field in ['created_at', 'updated_at']:
        if field in doc and doc[field]:
            doc[field] = datetime.fromisoformat(doc[field].replace('Z', '+00:00'))
    firestore_data.append(doc)

with open('transformed.json', 'w') as f:
    json.dump(firestore_data, f)
```

### 3. Import to Firestore
```python
# import_firestore.py
import json
from core.db.repositories import (
    get_user_repo, get_plan_repo, get_subscription_repo,
    get_order_repo, get_template_repo, get_category_repo
)

repos = {
    'accounts.user': get_user_repo(),
    'subscriptions.plan': get_plan_repo(),
    'subscriptions.subscription': get_subscription_repo(),
    'orders.order': get_order_repo(),
    'catalog.template': get_template_repo(),
    'catalog.category': get_category_repo(),
}

with open('transformed.json', 'r') as f:
    data = json.load(f)

for item in data:
    model_type = item.pop('model')
    repo = repos.get(model_type)
    if repo:
        doc_id = item.pop('id', None)
        repo.create(**item)  # Or use specific ID if needed
    else:
        print(f"No repository for {model_type}")

print("Import complete!")
```

### 4. Verify Data
```python
# verify.py
from core.db.repositories import (
    get_user_repo, get_plan_repo, get_subscription_repo
)

user_repo = get_user_repo()
plan_repo = get_plan_repo()
sub_repo = get_subscription_repo()

print(f"Users: {user_repo.count()}")
print(f"Plans: {plan_repo.count()}")
print(f"Subscriptions: {sub_repo.count()}")
```

### 5. Switch Configuration
```bash
# Update .env
DB_BACKEND=firestore
FIRESTORE_PROJECT_ID=your-project-id
FIRESTORE_CREDENTIALS_PATH=/path/to/credentials.json
```

### 6. Test Everything
- Test all critical user flows
- Check all reports
- Verify payment processing
- Test notifications

## Common Challenges & Solutions

### Challenge 1: Transactions Across Collections
**Problem:** Firestore doesn't support transactions across collections like SQL databases do.

**Solution:**
1. Redesign data structure to minimize cross-collection dependencies
2. Use batch operations
3. Implement application-level transaction logic
4. Consider keeping SQLite for complex transactions

### Challenge 2: Complex Queries
**Problem:** Some complex SQL queries might be difficult in Firestore.

**Solution:**
1. Add custom query methods in repositories
2. Use database-specific implementations (PostgresRepository, etc.)
3. Keep a fallback implementation for complex scenarios

### Challenge 3: User Authentication
**Problem:** Firestore doesn't handle Django's user authentication.

**Solution:**
1. Keep Django's `User` model in SQLite (or use Firebase Auth)
2. OR fully migrate to Firebase authentication
3. Use custom authentication middleware

## Monitoring & Maintenance

### Key Metrics to Track
- Query performance
- Firestore read/write costs
- Error rates during migration
- User impact

### Health Checks
```python
# core/health.py
def check_database():
    try:
        repo = get_user_repo()
        repo.count()
        return True, "Database OK"
    except Exception as e:
        return False, f"Database Error: {str(e)}"

def check_repositories():
    repos = [
        ('Users', get_user_repo()),
        ('Plans', get_plan_repo()),
        ('Subscriptions', get_subscription_repo()),
    ]
    
    results = {}
    for name, repo in repos:
        try:
            count = repo.count()
            results[name] = f"OK ({count} records)"
        except Exception as e:
            results[name] = f"Error: {str(e)}"
    
    return results
```

## Rollback Plan

If issues occur:

1. **Stop accepting new requests** to cloud database
2. **Revert to previous database** (SQLite/PostgreSQL)
3. **Change `DB_BACKEND` env variable** back to `sqlite`
4. **Investigate issues** with the new backend
5. **Fix and redeploy**

This ensures minimal downtime for users during migration.

## Timeline Estimate

- Phase 1: Understanding & Setup - 1-2 days
- Phase 2: New feature development - N/A (ongoing)
- Phase 3: Gradual migration - 2-4 weeks per module (5 modules total = ~10-20 weeks)
- Phase 4: Full data migration - 1-2 weeks
- Monitoring & stabilization - 1-2 weeks

**Total estimate: 3-5 months** for full migration

## Resources

- [Firestore Documentation](https://firebase.google.com/docs/firestore)
- [DATABASE_ABSTRACTION.md](DATABASE_ABSTRACTION.md) - Architecture overview
- [Repository Pattern](https://martinfowler.com/eaaCatalog/repository.html) - Martin Fowler's article
- [Clean Architecture](https://blog.cleancoder.com/uncle-bob/2012/08/13/the-clean-architecture.html) - Robert C. Martin

## Questions & Support

For questions or issues:
1. Check `DATABASE_ABSTRACTION.md` for technical reference
2. Review examples in `core/db/repositories.py`
3. Check existing implementations in `core/db/firestore_repo.py`
