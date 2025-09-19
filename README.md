<<<<<<< HEAD
# Intern Tracking Application

A comprehensive intern tracking system built with Vue.js, Django, and PostgreSQL.

## Features

- **User Management**: Role-based authentication (Admin, Supervisor, Intern)
- **Task Management**: Create, assign, and track tasks with status updates
- **Analytics**: Visual charts and statistics for task progress
- **Notifications**: Deadline alerts and status updates
- **Modern UI**: Responsive design with Bootstrap/Tailwind
- **PDF Export**: Generate reports and task summaries

## Technology Stack

- **Frontend**: Vue.js 3 (Composition API), Vue Router, Axios, Bootstrap
- **Backend**: Django 4, Django REST Framework, Simple JWT
- **Database**: PostgreSQL
- **Additional**: Django CORS Headers, jsPDF, vue-datepicker

## Project Structure

```
internship-booklet-help/
├── backend/                 # Django backend
│   ├── intern_tracker/     # Main Django project
│   ├── api/               # Django REST API
│   ├── users/             # Custom user management
│   └── tasks/             # Task management
├── frontend/              # Vue.js frontend
│   ├── src/
│   │   ├── components/    # Vue components
│   │   ├── views/         # Page views
│   │   ├── router/        # Vue Router
│   │   └── services/      # API services
│   └── public/
└── docs/                  # Documentation and user manual
```

## Setup Instructions

### Prerequisites
- Python 3.8+
- Node.js 16+
- PostgreSQL 12+
- Git

### Backend Setup
1. Navigate to backend directory
2. Create virtual environment: `python -m venv venv`
3. Activate virtual environment:
   - Windows: `venv\Scripts\activate`
   - Linux/Mac: `source venv/bin/activate`
4. Install dependencies: `pip install -r requirements.txt`
5. Set up database: `python manage.py migrate`
6. Create superuser: `python manage.py createsuperuser`
7. Run server: `python manage.py runserver`

### Frontend Setup
1. Navigate to frontend directory
2. Install dependencies: `npm install`
3. Run development server: `npm run serve`

## Development Timeline

- **Week 1**: Environment Setup and User Module
- **Week 2**: Task Management Module  
- **Week 3**: Analytics and Statistics Module
- **Week 4**: Testing, Final Touches, and Delivery

## API Endpoints

- Authentication: `/api/auth/`
- Users: `/api/users/`
- Tasks: `/api/tasks/`
- Analytics: `/api/analytics/`

## Contributing

This project is developed as part of an internship tracking system for educational institutions. 
=======
# internship-
>>>>>>> cecce9ee780db142609e9e748db4879246cac970
