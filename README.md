# 💰 Expense Tracker - Django Application

A beautiful and user-friendly expense tracking web application built with Django and Bootstrap 5.

## 🎯 Features

### ✨ User Authentication
- **User Registration** - Create a new account with email verification
- **User Login** - Secure login with session management
- **User Logout** - Safely logout from your account
- **Password Security** - Passwords are securely hashed and stored

### 📊 Dashboard
- **Expense Overview** - View all your expenses in a clean, organized table
- **Category Filtering** - Filter expenses by category
- **Statistics** - See total expenses, expense count, top category, and average expense
- **Category Breakdown** - Visual breakdown of spending by category

### 💳 Expense Management
- **Add Expenses** - Quickly add new expenses with title, amount, category, and date
- **Edit Expenses** - Modify existing expense records
- **Delete Expenses** - Remove expense records with confirmation
- **Description** - Add optional descriptions to expenses

### 👤 User Profile
- **Profile Management** - Update your personal information
- **Contact Information** - Store phone number and bio
- **Account Statistics** - View your expense statistics

### 🏠 Home Page
- **Quick Overview** - See recent expenses at a glance
- **Quick Add** - Rapidly add new expenses from the home page
- **Statistics Cards** - Total spending, monthly spending, and expense count
- **Category Breakdown** - Visual representation of spending by category

### 🎨 Beautiful UI/UX
- **Responsive Design** - Works perfectly on desktop, tablet, and mobile
- **Modern Styling** - Beautiful gradient backgrounds and smooth animations
- **Easy Navigation** - Intuitive navigation bar and user-friendly interface
- **Dark Mode Ready** - Elegant color scheme with good contrast

## 🛠️ Technology Stack

- **Backend**: Django 6.0
- **Database**: SQLite3
- **Frontend**: HTML5, CSS3, JavaScript
- **UI Framework**: Bootstrap 5.3
- **Icons**: Font Awesome 6.4
- **Python**: 3.x

## 📋 Categories

- 🍔 Food & Dining
- 🚗 Transportation
- 🛍️ Shopping
- 💡 Utilities
- 🎬 Entertainment
- 🏥 Health & Fitness
- 📚 Education
- 📌 Other

## 🚀 Getting Started

### Prerequisites
- Python 3.8 or higher
- pip (Python package manager)
- Virtual Environment (recommended)

### Installation

1. **Navigate to the project directory**
   ```bash
   cd expences_tracker_1
   ```

2. **Activate the virtual environment**
   ```bash
   # On Windows
   myvenv\Scripts\activate
   
   # On macOS/Linux
   source myvenv/bin/activate
   ```

3. **Install dependencies**
   ```bash
   pip install django sqlparse tzdata asgiref
   ```

4. **Create migrations**
   ```bash
   python manage.py makemigrations
   ```

5. **Apply migrations**
   ```bash
   python manage.py migrate
   ```

6. **Create a superuser (admin account)**
   ```bash
   python manage.py createsuperuser
   ```
   Follow the prompts to create your admin account.

7. **Run the development server**
   ```bash
   python manage.py runserver
   ```

8. **Access the application**
   - Open your browser and go to: `http://localhost:8000`
   - Admin panel: `http://localhost:8000/admin`

## 📝 Usage Guide

### First Time Users

1. **Register**
   - Click "Register here" on the login page
   - Fill in your username, email, and password (minimum 8 characters)
   - Confirm your password and create your account

2. **Login**
   - Use your credentials to login
   - Check "Remember me" to stay logged in

3. **Complete Your Profile**
   - Click on "Profile" in the navigation bar
   - Add your first name, last name, phone number, and bio
   - Save your changes

### Managing Expenses

1. **Add an Expense**
   - Click "Add New Expense" button on the dashboard
   - Fill in:
     - Title (what did you spend on?)
     - Amount (how much?)
     - Category (what type?)
     - Date (when?)
     - Description (optional notes)
   - Click "Add Expense"

2. **Edit an Expense**
   - On the dashboard, click the edit icon (pencil) next to the expense
   - Update the information
   - Click "Update Expense"

3. **Delete an Expense**
   - Click the delete icon (trash) next to the expense
   - Confirm the deletion

4. **Filter Expenses**
   - Use the category dropdown on the dashboard to filter by category
   - Or view all expenses by selecting "All Categories"

### Viewing Statistics

- **Dashboard**: See comprehensive statistics and category breakdown
- **Home Page**: Quick overview with recent expenses
- **Profile**: View your total expenses and expense count

## 📂 Project Structure

```
expences_tracker_1/
├── manage.py
├── db.sqlite3
├── expences_project/
│   ├── settings.py          # Django settings
│   ├── urls.py              # Main URL configuration
│   ├── wsgi.py
│   └── asgi.py
├── tracker/
│   ├── models.py            # UserProfile and Expense models
│   ├── views.py             # All application views
│   ├── admin.py             # Admin configuration
│   ├── urls.py              # App URL patterns
│   ├── migrations/
│   ├── static/
│   │   ├── css/
│   │   │   └── style.css    # Main stylesheet
│   │   └── js/
│   │       └── script.js    # JavaScript functionality
│   └── templates/
│       ├── base.html        # Base template
│       ├── register.html    # Registration page
│       ├── login.html       # Login page
│       ├── home.html        # Home/dashboard page
│       ├── profile.html     # User profile page
│       └── dashboard.html   # Expense dashboard
└── myvenv/                  # Virtual environment
```

## 🔐 Admin Panel

Access the admin panel at `/admin` with your superuser credentials:

- Manage users and their profiles
- View and manage all expenses
- Create custom expense categories (if needed)
- Monitor user activity

## ⚙️ Settings & Configuration

The application is configured in `expences_project/settings.py`:

- **DEBUG = True** - Development mode (change to False in production)
- **ALLOWED_HOSTS = []** - Add your domain in production
- **DATABASES** - SQLite3 configuration
- **LOGIN_URL = 'login'** - Default login redirect
- **LOGIN_REDIRECT_URL = 'home'** - Where to go after login

## 🐛 Troubleshooting

### Port 8000 already in use
```bash
python manage.py runserver 8001
```

### Database errors
```bash
# Delete old database and migrations
rm db.sqlite3
rm tracker/migrations/0*.py

# Create fresh migrations
python manage.py makemigrations
python manage.py migrate
```

### Static files not loading
```bash
python manage.py collectstatic
```

### Lost superuser password
```bash
python manage.py changepassword admin
```

## 🌟 Future Enhancements

- Budget planning and alerts
- Expense reports and PDF export
- Data visualization with charts
- Multi-user support with sharing
- Mobile app
- Cloud backup
- API endpoints for third-party integration
- Email notifications

## 📱 Mobile Responsive

The application is fully responsive and works great on:
- Desktop browsers
- Tablets
- Mobile phones
- All modern browsers (Chrome, Firefox, Safari, Edge)

## 🔄 Keyboard Shortcuts (Future)

- `Ctrl + K` - Quick add expense
- `Ctrl + F` - Search expenses
- `Ctrl + P` - Go to profile

## 💡 Tips & Best Practices

1. **Use consistent categories** - This helps with better analytics
2. **Add descriptions** - Makes it easier to remember what you spent on
3. **Regular reviews** - Check your dashboard weekly to track spending
4. **Set a budget** - Use the data to plan better spending
5. **Backup your data** - Regularly export or backup your expenses

## 📞 Support

If you encounter any issues:
1. Check the troubleshooting section
2. Review the Django documentation: https://docs.djangoproject.com/
3. Check the Bootstrap documentation: https://getbootstrap.com/docs/

## 📄 License

This project is open source and available for personal and educational use.

## 🎓 Learning Resources

- Django Official Documentation: https://www.djangoproject.com/
- Bootstrap Documentation: https://getbootstrap.com/
- Python Documentation: https://docs.python.org/3/
- Font Awesome Icons: https://fontawesome.com/

---

**Happy Expense Tracking! 🎉**

For more features and updates, keep checking back!
