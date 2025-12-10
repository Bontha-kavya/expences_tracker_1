# 🚀 Quick Start Guide - Expense Tracker

## ⚡ Fast Setup (5 minutes)

### Step 1: Open Terminal/Command Prompt
Navigate to the project folder:
```bash
cd c:\Users\KAVYA\OneDrive\Documents\expences_tracker_1
```

### Step 2: Activate Virtual Environment
```bash
myvenv\Scripts\activate
```

You should see `(myvenv)` at the beginning of your terminal line.

### Step 3: Start the Server
```bash
python manage.py runserver
```

You should see:
```
Starting development server at http://127.0.0.1:8000/
```

### Step 4: Open in Browser
Click or copy-paste this link to your browser:
```
http://localhost:8000
```

---

## 📋 First Time Setup

### Admin Credentials
- **Username**: admin
- **Email**: admin@expensetracker.com
- **Password**: (Set during creation)

Access admin panel: `http://localhost:8000/admin`

---

## 🎯 What You Can Do

### 1️⃣ Register as a New User
- Click "Register here" on the login page
- Create a new account with username and password
- Passwords must be at least 8 characters

### 2️⃣ Login to Your Account
- Use your credentials to access the app
- Password is securely encrypted

### 3️⃣ Add Expenses
- Click "Add New Expense" on the dashboard
- Enter: Title, Amount, Category, Date, Description (optional)
- Click "Add Expense"

### 4️⃣ View Dashboard
- See all your expenses in a table
- Filter by category
- View spending statistics
- See category breakdown

### 5️⃣ Update Profile
- Click "Profile" in the navigation
- Update your personal information
- Add phone number and bio

### 6️⃣ Edit or Delete Expenses
- Use the edit (✏️) button to modify
- Use the delete (🗑️) button to remove
- Confirm deletion when prompted

---

## 🖥️ Pages Overview

| Page | URL | Purpose |
|------|-----|---------|
| Login | `/login/` | Sign in to account |
| Register | `/register/` | Create new account |
| Home | `/home/` | Dashboard overview |
| Dashboard | `/dashboard/` | Manage expenses |
| Profile | `/profile/` | User settings |
| Admin | `/admin/` | Administration panel |

---

## 🎨 Features Included

✅ Beautiful responsive design  
✅ Easy expense tracking  
✅ Category organization  
✅ Monthly statistics  
✅ Quick add functionality  
✅ User authentication  
✅ Mobile friendly  
✅ Modern UI with animations  

---

## 🆘 Quick Fixes

### Server won't start?
```bash
# Kill the process and try again
python manage.py runserver 8001
```

### Page shows 404 Not Found?
- Make sure the server is running
- Check the URL spelling
- Try `http://localhost:8000` (with http://)

### Lost database?
```bash
python manage.py migrate
```

### Forgot admin password?
```bash
python manage.py changepassword admin
```

---

## 💡 Pro Tips

1. **Use Categories** - Stay organized by using the 8 expense categories
2. **Add Descriptions** - Remember why you spent money
3. **Regular Reviews** - Check dashboard weekly
4. **Set Budget** - Use data to plan better spending
5. **Keep Date Correct** - Record date of actual spending

---

## 📁 Project Files You Need to Know

```
expences_tracker_1/
├── manage.py              ← Run commands here
├── db.sqlite3            ← Your database (auto-created)
├── tracker/
│   ├── models.py         ← Data structure
│   ├── views.py          ← Page logic
│   ├── templates/        ← HTML pages
│   └── static/           ← CSS & JavaScript
└── README.md             ← Full documentation
```

---

## 🌐 Browser Support

- ✅ Google Chrome
- ✅ Mozilla Firefox
- ✅ Safari
- ✅ Microsoft Edge
- ✅ Mobile Browsers

---

## 🔒 Security Notes

- Passwords are encrypted
- Personal data is private
- Never share your login
- Log out when done

---

## 📞 Need Help?

Check the full README.md for:
- Detailed troubleshooting
- Feature explanations
- Technology stack info
- Future enhancements

---

**Enjoy tracking your expenses! 💰**
