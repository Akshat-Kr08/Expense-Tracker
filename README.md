# Expense Tracker

A comprehensive Django web application for tracking personal income and expenses with data visualization, Excel export functionality, and user account management.

## Features

- 🔐 **User Authentication**: Sign up, login, logout, and secure password management
- 💰 **Income Management**: Add, view, and delete income records with multiple source types
- 💸 **Expense Tracking**: Categorize and track expenses across different categories
- 📊 **Dashboard Analytics**: Visual charts and statistics for income, expenses, and balance
- 📈 **Data Visualization**: Interactive pie charts and graphs using matplotlib
- 📄 **Excel Export**: Export income and expense data to Excel files
- 👤 **User Profile**: Manage profile settings, update information, and change password
- 🗑️ **Account Management**: Delete account with cascade deletion of all related data

## Prerequisites

Before you begin, ensure you have the following installed:

- Python 3.8 or higher
- pip (Python package installer)
- Git (optional, for cloning the repository)

## Installation Steps

### 1. Navigate to the Project Directory

```bash
cd expense_config
```

### 2. Create a Virtual Environment (Recommended)

**On Windows:**
```bash
python -m venv venv
venv\Scripts\activate
```

**On macOS/Linux:**
```bash
python3 -m venv venv
source venv/bin/activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

This will install all required packages:
- Django 5.2.8
- django-crispy-forms
- crispy-bootstrap5
- matplotlib
- pandas
- openpyxl
- Pillow

### 4. Run Database Migrations

```bash
python manage.py migrate
```

This creates the necessary database tables in SQLite.

### 5. Create a Superuser (Optional)

To access the Django admin panel:

```bash
python manage.py createsuperuser
```

Follow the prompts to create an admin account.

### 6. Collect Static Files (Optional)

```bash
python manage.py collectstatic
```

## Running the Project

### Start the Development Server

```bash
python manage.py runserver
```

The application will be available at: **http://127.0.0.1:8000/**

### Access the Application

1. Open your web browser
2. Navigate to `http://127.0.0.1:8000/`
3. You'll be redirected to the login page
4. Click "Sign Up" to create a new account
5. After registration, you'll be redirected to the dashboard

## Running Tests

### Run All Tests

```bash
python manage.py test
```

### Run Tests with Verbose Output

```bash
python manage.py test --verbosity=2
```

### Run Tests for Specific Apps

```bash
# Run tracker app tests
python manage.py test tracker

# Run accounts app tests
python manage.py test accounts
```

### Run Specific Test Classes

```bash
python manage.py test tracker.tests.AccountDeletionTests
python manage.py test tracker.tests.AuthenticationTests
python manage.py test tracker.tests.DashboardTests
```

### Generate Test Report

To generate a detailed test report:

```bash
python generate_test_report.py
```

This creates a `test_report.txt` file with:
- Summary statistics
- Individual test descriptions
- Pass/fail status for each test
- Error details for failed tests

## Project Structure

```
expense_config/
├── accounts/              # User authentication and account management
│   ├── forms.py          # User forms (signup, login, settings)
│   ├── views.py          # Authentication views
│   ├── templates/        # Account-related templates
│   └── tests.py          # Account tests
├── tracker/              # Main expense tracking app
│   ├── models.py         # Database models (Income, Expense, UserProfile)
│   ├── views.py          # Dashboard and CRUD views
│   ├── forms.py         # Income and expense forms
│   ├── templates/        # Tracker templates
│   └── tests.py          # Tracker tests
├── expense_config/       # Django project settings
│   ├── settings.py       # Project configuration
│   ├── urls.py          # Main URL routing
│   └── wsgi.py          # WSGI configuration
├── templates/            # Base templates
├── media/                # User-uploaded files
├── manage.py             # Django management script
├── requirements.txt      # Python dependencies
├── generate_test_report.py  # Test report generator
└── README.md             # This file
```

## Usage Guide

### 1. Creating an Account

1. Click "Sign Up" on the login page
2. Fill in:
   - Email address
   - Username
   - Password (must meet security requirements)
   - Confirm password
3. Click "Sign Up"
4. You'll be redirected to login

### 2. Adding Income

1. Navigate to "Add Income" from the menu
2. Select income source (Salary, Freelance, Investment, Bonus, Other)
3. Enter amount, date, and optional description
4. Click "Add Income"

### 3. Adding Expenses

1. Navigate to "Add Expense" from the menu
2. Select category (Food & Dining, Transportation, Shopping, Utilities, Entertainment)
3. Enter amount, date, and optional description
4. Click "Add Expense"

### 4. Viewing Data

- **Dashboard**: Overview with charts and statistics
- **Income**: List of all income records
- **Expenses**: List of all expense records

### 5. Exporting Data

- Click "Export Income" or "Export Expense" buttons
- Excel files will be downloaded with all your data

### 6. Managing Account

- **Settings**: Update profile information and change password
- **Delete Account**: Permanently delete your account and all data

## Test Coverage

The project includes comprehensive test coverage with **47 test cases** covering:

- ✅ Authentication (signup, login, logout)
- ✅ Income and expense CRUD operations
- ✅ Dashboard functionality
- ✅ Form validation
- ✅ Account deletion with cascade
- ✅ Excel export functionality
- ✅ User settings and password management

## Troubleshooting

### Issue: Module not found errors

**Solution:** Ensure you've activated the virtual environment and installed all dependencies:
```bash
pip install -r requirements.txt
```

### Issue: Database errors

**Solution:** Run migrations:
```bash
python manage.py migrate
```

### Issue: Static files not loading

**Solution:** Collect static files:
```bash
python manage.py collectstatic
```

### Issue: Port already in use

**Solution:** Use a different port:
```bash
python manage.py runserver 8001
```

## Development

### Making Changes

1. Make your code changes
2. Run tests to ensure nothing breaks:
   ```bash
   python manage.py test
   ```
3. Create migrations if you changed models:
   ```bash
   python manage.py makemigrations
   python manage.py migrate
   ```

### Code Style

- Follow PEP 8 Python style guide
- Use meaningful variable and function names
- Add docstrings to classes and functions
- Write tests for new features

## Technologies Used

- **Backend**: Django 5.2.8
- **Database**: SQLite (default, can be changed to PostgreSQL/MySQL)
- **Frontend**: Bootstrap 5, HTML, CSS, JavaScript
- **Charts**: Matplotlib
- **Data Processing**: Pandas
- **Forms**: Django Crispy Forms
- **Excel Export**: openpyxl

## License

This project is open source and available for educational purposes.

## Support

For issues or questions, please check the test files for examples of expected behavior or create an issue in the repository.

---

**Happy Expense Tracking! 💰📊**

