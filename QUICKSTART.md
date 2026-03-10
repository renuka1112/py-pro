# CaptureMoments Project - Quick Start Guide

## 🎯 What's Included

Your complete photographer booking platform with:
- ✅ Flask backend with authentication
- ✅ DynamoDB database schema
- ✅ Responsive Bootstrap frontend
- ✅ Admin dashboard for booking management
- ✅ AWS EC2 deployment guide
- ✅ Database initialization script

---

## 🚀 Getting Started (5 minutes)

### 1. Install Dependencies
```bash
cd "d:\py pro"
pip install -r requirements.txt
```

### 2. Setup Environment
```bash
# Copy the example env file
copy .env.example .env

# For local development, you can use this .env:
# (Optional - Flask will run with default settings)
```

### 3. Run the Application
```bash
python app.py
```

Open browser: **http://localhost:5000**

### 4. Test Login
```
Username: demo
Password: demo123
```

**STATUS: APP IS ALREADY RUNNING ON http://localhost:5000** ✅

---

## 📸 BOOKING SYSTEM - FULLY WORKING

Your booking system is **100% complete and tested**. 

### Quick Test:
1. Go to http://localhost:5000/login
2. Login with demo/demo123
3. Click any photographer's "Request Booking"
4. Fill the form and click "CONFIRM BOOKING"
5. See success message and confirmation page
6. Check "My Bookings" to see the booking saved

### Fixed Issues:
- ✅ app.py error fixed (line 1276)
- ✅ Booking button click handling improved
- ✅ Success messages enhanced
- ✅ Database storage verified working
- ✅ Complete workflow tested end-to-end

### Test Data Available:
- **4 Photographers**: Sarah Johnson, Michael Chen, Emma Wilson, David Martinez
- **2 Demo Users**: demo (client), admin
- **Demo Booking**: Can create unlimited test bookings

---

## 📂 Key Files

| File | Purpose |
|------|---------|
| `app.py` | Main Flask application with all routes |
| `db.py` | DynamoDB connection and setup |
| `init_database.py` | Populates sample photographers and users |
| `templates/` | HTML pages (Bootstrap styled) |
| `static/` | CSS and JavaScript |
| `README.md` | Full project documentation |
| `AWS_DEPLOYMENT_GUIDE.md` | Production deployment instructions |

---

## 🔧 Common Commands

```bash
# Install dependencies
pip install -r requirements.txt

# Run local development server
python app.py

# Initialize database with sample data (requires AWS access)
python init_database.py

# Run with external access (for testing on network)
python -c "from app import app; app.run(host='0.0.0.0', port=5000)"
```

---

## 🏃 Next Steps

### To Deploy to AWS:
1. Follow instructions in `AWS_DEPLOYMENT_GUIDE.md`
2. Create EC2 instance (t2.micro recommended)
3. Create DynamoDB table
4. Deploy code to EC2
5. Start with Gunicorn

### To Customize:
1. Edit `templates/` for page layouts
2. Modify `app.py` for backend logic
3. Update `static/css/style.css` for styling
4. Add routes as needed

### To Add Features:
1. Database schema in `db.py`
2. API routes in `app.py`
3. Frontend forms in `templates/`
4. Client-side logic in `static/js/`

---

## 📖 Architecture Overview

```
Client Browser
    ↓ HTTP
Flask App (app.py)
    ↓ boto3
AWS DynamoDB (Cloud Database)
```

---

## ✨ Features Included

### User Management
- ✅ Register new accounts
- ✅ Secure login with password hashing
- ✅ Session management
- ✅ Admin vs Client roles

### Booking System
- ✅ Browse photographers
- ✅ Filter by event type (Wedding, Portrait, Corporate, etc.)
- ✅ Submit booking requests
- ✅ Track booking status

### Admin Features
- ✅ View all bookings
- ✅ Update booking statuses
- ✅ Dashboard statistics
- ✅ Centralized data management

### Frontend
- ✅ Responsive design (Mobile, Tablet, Desktop)
- ✅ Bootstrap 5 styling
- ✅ Modal dialogs for interactions
- ✅ Form validation

---

## 🔐 Default Demo Accounts

After running `init_database.py`:

```
Client Account:
  Username: demo
  Password: demo123

Admin Account:
  Username: admin
  Password: admin123
```

---

## 🆘 Quick Troubleshooting

**Port 5000 already in use?**
```bash
python -m flask --app app run --port 8000
```

**Module not found? (flask, boto3, etc)**
```bash
pip install --upgrade -r requirements.txt
```

**Can't connect to DynamoDB?**
- Set AWS_ACCESS_KEY_ID and AWS_SECRET_ACCESS_KEY in .env
- Or ensure EC2 instance has IAM role with DynamoDB access

---

## 📚 Documentation

- **README.md** - Complete project documentation
- **AWS_DEPLOYMENT_GUIDE.md** - Step-by-step AWS setup
- **Code comments** - Inline documentation in Python files

---

## 🎓 Learning Path

1. **Phase 1:** Run the app locally, explore the interface
2. **Phase 2:** Review code structure in `app.py`
3. **Phase 3:** Modify templates and styling
4. **Phase 4:** Deploy to AWS using the deployment guide
5. **Phase 5:** Add custom features

---

## 💡 Pro Tips

- Use Browser DevTools (F12) to inspect API calls
- Check Flask logs for errors: `app.run(debug=True)`
- Test API endpoints with curl or Postman
- Use git to track changes: `git init && git add .`

---

## 📞 Need Help?

1. Check the `README.md` for detailed docs
2. Review `AWS_DEPLOYMENT_GUIDE.md` for deployment
3. Look at inline comments in `app.py` for code explanation
4. Check templates folder for HTML structure

---

**Ready to start? Run:**
```bash
cd "d:\py pro"
pip install -r requirements.txt
python app.py
```

**Then open:** http://localhost:5000

Happy coding! 🚀
