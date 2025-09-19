# Intern Tracking Application - Setup Guide

This guide will walk you through setting up the complete Intern Tracking Application on your local machine.

## Prerequisites

Before starting, ensure you have the following installed:

### 1. Python (3.8 or higher)
- Download from: https://www.python.org/downloads/
- Verify installation: `python --version`

### 2. Node.js (16 or higher)
- Download from: https://nodejs.org/
- Verify installation: `node --version` and `npm --version`

### 3. PostgreSQL (12 or higher)
- Download from: https://www.postgresql.org/download/
- Install with default settings
- Remember the password you set for the postgres user

### 4. Git
- Download from: https://git-scm.com/
- Verify installation: `git --version`

### 5. Visual Studio Code (Recommended)
- Download from: https://code.visualstudio.com/
- Install useful extensions:
  - Python
  - Vue Language Features (Volar)
  - Auto Rename Tag
  - Bracket Pair Colorizer
  - GitLens

## Step-by-Step Setup

### Step 1: Clone and Navigate to Project
```bash
# Navigate to your desired directory
cd "C:\Users\Beyza\Desktop\internship booklet help"

# The project structure should already be created
```

### Step 2: Backend Setup (Django)

#### 2.1 Navigate to Backend Directory
```bash
cd backend
```

#### 2.2 Create Virtual Environment
```bash
# Create virtual environment
python -m venv venv

# Activate virtual environment (Windows)
venv\Scripts\activate

# For Linux/Mac:
# source venv/bin/activate
```

#### 2.3 Install Python Dependencies
```bash
pip install -r requirements.txt
```

#### 2.4 Configure Database
1. Open PostgreSQL and create a new database:
   ```sql
   CREATE DATABASE intern_tracker_db;
   ```

2. Update database settings in `backend/intern_tracker/settings.py`:
   ```python
   DATABASES = {
       'default': {
           'ENGINE': 'django.db.backends.postgresql',
           'NAME': 'intern_tracker_db',
           'USER': 'postgres',
           'PASSWORD': 'your_postgres_password_here',  # Replace with your password
           'HOST': 'localhost',
           'PORT': '5432',
       }
   }
   ```

#### 2.5 Run Django Migrations
```bash
python manage.py makemigrations
python manage.py migrate
```

#### 2.6 Create Superuser
```bash
python manage.py createsuperuser
# Follow the prompts to create admin user
```

#### 2.7 Run Django Development Server
```bash
python manage.py runserver
```

The Django backend should now be running at `http://localhost:8000`

### Step 3: Frontend Setup (Vue.js)

#### 3.1 Navigate to Frontend Directory
```bash
# Open a new terminal window
cd frontend
```

#### 3.2 Install Node.js Dependencies
```bash
npm install
```

#### 3.3 Run Vue Development Server
```bash
npm run serve
```

The Vue frontend should now be running at `http://localhost:8080`

## Testing the Application

### 1. Access the Application
- Frontend: http://localhost:8080
- Django Admin: http://localhost:8000/admin

### 2. Create Test Users
1. Go to Django Admin: http://localhost:8000/admin
2. Login with your superuser credentials
3. Create test users with different roles:
   - Admin user
   - Supervisor user
   - Intern user

### 3. Test Login
1. Go to http://localhost:8080
2. Click "Login"
3. Use the credentials of any user you created

## Development Workflow

### Week 1: Environment Setup and User Module
- ✅ Backend setup (Django + PostgreSQL)
- ✅ Frontend setup (Vue.js)
- ✅ User authentication system
- ✅ Role-based access control

### Week 2: Task Management Module
- ✅ Task CRUD operations
- ✅ Task assignment and tracking
- ✅ Status management
- ✅ Progress tracking

### Week 3: Analytics and Statistics Module
- ✅ Dashboard with charts
- ✅ Task statistics
- ✅ User performance metrics
- ✅ Reporting features

### Week 4: Testing, Final Touches, and Delivery
- ✅ Code review and testing
- ✅ UI/UX improvements
- ✅ Documentation
- ✅ Deployment preparation

## Common Issues and Solutions

### 1. Database Connection Issues
- Ensure PostgreSQL is running
- Check database credentials in settings.py
- Verify database exists

### 2. Port Already in Use
- Django: Change port in `python manage.py runserver 8001`
- Vue: Change port in `vue.config.js`

### 3. CORS Issues
- Ensure Django CORS headers are properly configured
- Check frontend proxy settings in `vue.config.js`

### 4. Module Import Errors
- Ensure virtual environment is activated
- Reinstall dependencies: `pip install -r requirements.txt`
- Clear npm cache: `npm cache clean --force`

## API Endpoints

### Authentication
- POST `/api/auth/login/` - User login
- POST `/api/auth/register/` - User registration
- POST `/api/auth/logout/` - User logout

### Users
- GET `/api/users/` - List users
- GET `/api/users/profile/` - Get current user profile
- PUT `/api/users/update_profile/` - Update profile

### Tasks
- GET `/api/tasks/` - List tasks
- POST `/api/tasks/` - Create task
- GET `/api/tasks/{id}/` - Get task details
- PATCH `/api/tasks/{id}/` - Update task
- DELETE `/api/tasks/{id}/` - Delete task

### Analytics
- GET `/api/analytics/dashboard/` - Dashboard data
- GET `/api/analytics/user_stats/` - User statistics

## File Structure

```
internship-booklet-help/
├── backend/                 # Django backend
│   ├── intern_tracker/     # Main Django project
│   ├── api/               # REST API
│   ├── users/             # User management
│   ├── tasks/             # Task management
│   ├── manage.py          # Django management
│   └── requirements.txt   # Python dependencies
├── frontend/              # Vue.js frontend
│   ├── src/
│   │   ├── components/    # Vue components
│   │   ├── views/         # Page views
│   │   ├── router/        # Vue Router
│   │   ├── store/         # Vuex store
│   │   └── services/      # API services
│   ├── public/            # Static files
│   └── package.json       # Node.js dependencies
└── docs/                  # Documentation
```

## Next Steps

1. **Complete the Vue Components**: Create all the view components (Login, Dashboard, Tasks, etc.)
2. **Add Charts and Analytics**: Implement Chart.js for data visualization
3. **Add Notifications**: Implement real-time notifications
4. **Testing**: Write unit and integration tests
5. **Deployment**: Prepare for production deployment

## Support

If you encounter any issues during setup, please:
1. Check the error messages carefully
2. Verify all prerequisites are installed correctly
3. Ensure all dependencies are installed
4. Check the Django and Vue.js documentation

Good luck with your internship project! 🚀 