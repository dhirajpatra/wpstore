# Database Abstraction Layer & Firestore Integration

## Overview

WPStore now uses an abstraction layer for all database operations. This allows seamless switching between different database backends:

- **Firestore** (currently configured)
- **PostgreSQL**
- **MySQL**
- **SQLite** (for development)

## Current Setup

### Environment Configuration

Add these variables to your `.env` file:

```bash
# Database Backend Selection
DB_BACKEND=firestore  # Options: firestore, postgresql, mysql, sqlite

# Firestore Configuration
FIRESTORE_PROJECT_ID=your-project-id
FIRESTORE_CREDENTIALS_PATH=/path/to/serviceAccountKey.json

# PostgreSQL (if needed later)
POSTGRES_HOST=localhost
POSTGRES_PORT=5432
POSTGRES_USER=postgres
POSTGRES_PASSWORD=secure_password
POSTGRES_DATABASE=wpstore

# MySQL (if needed later)
MYSQL_HOST=localhost
MYSQL_PORT=3306
MYSQL_USER=root
MYSQL_PASSWORD=secure_password
MYSQL_DATABASE=wpstore

# SQLite (for development)
SQLITE_DATABASE=db.sqlite3
```

## Architecture

### Abstraction Layers

```
Application Code (Views, Services)
           ↓
    Repository Layer
    (core/db/repositories.py)
           ↓
    Base Repository Interface
    (core/db/base.py)
           ↓
    Implementation Layer
    (core/db/firestore_repo.py, postgresql_repo.py, etc.)
           ↓
    Database Backends
    (Firestore, PostgreSQL, MySQL, SQLite)
```

### File Structure

```
core/
├── db/
│   ├── __init__.py           # Public API
│   ├── base.py               # Abstract base repository
│   ├── config.py             # Backend configuration & selection
│   ├── firestore_repo.py     # Firestore implementation
│   ├── postgresql_repo.py    # PostgreSQL implementation (to be created)
│   ├── mysql_repo.py         # MySQL implementation (to be created)
│   └── repositories.py       # Repository instances for each model
```

## Usage

### Using Repositories in Views

Before (Django ORM - tightly coupled):
```python
from apps.subscriptions.models import Plan

def get_plans(request):
    plans = Plan.objects.filter(is_active=True)
    return render(request, 'plans.html', {'plans': plans})
```

After (Repository pattern - loosely coupled):
```python
from core.db.repositories import get_plan_repo

def get_plans(request):
    repo = get_plan_repo()
    plans = repo.get_active_plans()
    return render(request, 'plans.html', {'plans': plans})
```

### Repository Operations

```python
from core.db.repositories import get_subscription_repo

repo = get_subscription_repo()

# Create
sub_id = repo.create(
    user_id='user123',
    plan_id='plan1',
    status='active',
    amount_paid=10000
)

# Read
subscription = repo.read(sub_id)

# Update
repo.update(sub_id, status='expired')

# Delete
repo.delete(sub_id)

# List with filters
active_subs = repo.list(
    filters={'status': 'active'},
    limit=10
)

# Count
total = repo.count(filters={'status': 'active'})

# Check existence
exists = repo.exists(sub_id)

# Batch operations
ids = repo.batch_create([
    {'user_id': 'user1', 'status': 'active'},
    {'user_id': 'user2', 'status': 'pending'},
])
```

### Advanced Filtering

```python
# Equality filter
repo.list(filters={'status': 'active'})

# Comparison operators (Firestore specific)
repo.list(filters={
    'amount_paid': {'>': 1000},
    'created_at': {'>=': datetime(2026, 3, 1)}
})

# Array contains
repo.list(filters={
    'features': {'array-contains': 'ssl'}
})
```

## Switching Backends

### At Startup (via environment)
```bash
DB_BACKEND=postgresql  # Switch to PostgreSQL
```

### At Runtime (programmatic)
```python
from core.db.config import switch_backend

# Switch from Firestore to PostgreSQL
switch_backend('postgresql')

# All subsequent repository operations use PostgreSQL
```

## Migration Guide: Adding a New Backend

### 1. Create Backend Handler (in `config.py`)

```python
class NewDatabaseBackend(DatabaseBackend):
    """New database backend."""
    
    def _initialize_client(self):
        # Initialize and return client
        return client
```

### 2. Register Backend (in `config.py`)

```python
BACKEND_MAPPING = {
    # ... existing backends
    'newdb': NewDatabaseBackend,
}
```

### 3. Implement Repository (create `newdb_repo.py`)

```python
from .base import BaseRepository

class NewDatabaseRepository(BaseRepository):
    def __init__(self, collection_name: str):
        super().__init__(collection_name)
        self.db = get_database_backend('newdb').get_client()
        # ... implement all abstract methods
```

### 4. Update `.env`

```bash
DB_BACKEND=newdb
NEWDB_CONFIG=value
```

## Current Limitations & Considerations

### Firestore

✅ **Advantages:**
- Fully managed, serverless
- Real-time synchronization
- Automatic scaling
- Built-in authentication

⚠️ **Considerations:**
- Cost model (reads/writes/storage)
- Query limitations (no complex joins)
- Max document size (1 MB)
- No transactions across collections

### Migration from SQLite

To migrate from SQLite to Firestore:

1. **Export data** from SQLite
2. **Transform** to Firestore-compatible format (no relational integrity)
3. **Import** into Firestore collections
4. **Update** environment: `DB_BACKEND=firestore`
5. **Test** thoroughly

## Adding New Repositories

Create a new repository class in `repositories.py`:

```python
class MyNewRepository(FirestoreRepository):
    def __init__(self):
        super().__init__('my_collection')
    
    def custom_query(self, param):
        return self.list(filters={'field': param})


def get_my_new_repo() -> MyNewRepository:
    if 'mynew' not in _repos:
        _repos['mynew'] = MyNewRepository()
    return _repos['mynew']
```

## Best Practices

1. **Always use repositories** - Never query Django models directly
2. **Define custom queries** - Create repository methods for specific queries
3. **Handle errors gracefully** - Repositories return None or False on failure
4. **Use batch operations** - For bulk inserts/updates/deletes
5. **Keep repositories thin** - Business logic should be in services/views
6. **Test with mocks** - Mock repositories for unit tests

## Troubleshooting

### "firebase-admin is required"
```bash
pip install firebase-admin
```

### Firestore credentials not found
```bash
export FIRESTORE_CREDENTIALS_PATH=/path/to/credentials.json
```

### Cannot query certain fields
- Collections must have the same structure
- Index complex queries in Firestore console if needed

## Future Work

- [ ] PostgreSQL implementation
- [ ] MySQL implementation
- [ ] MongoDB implementation
- [ ] Data migration tools
- [ ] Query builder utility
- [ ] Caching layer
- [ ] Connection pooling
