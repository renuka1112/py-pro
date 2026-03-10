# CaptureMoments Photographer Booking Platform
## Project Documentation

---

## 📋 Project Overview

**CaptureMoments** is a cloud-based photographer booking platform that solves the challenge of efficiently managing client bookings and connecting customers with the right photographers.

### Business Problem Solved:
- ❌ Manual booking process (slow, error-prone)
- ❌ Scheduling conflicts
- ❌ Customer dissatisfaction
- ✅ Cloud-based automated solution

### Target Scenarios
1. **Efficient Booking System:** Clients register, log in, and book photographers online
2. **Centralized Management:** All bookings stored in single source of truth
3. **Easy Access:** Browse photographers by specialization and availability

---

## 🏗️ Architecture

### Technology Stack

| Component | Technology | Purpose |
|-----------|-----------|---------|
| **Backend** | Flask (Python) | Web framework for handling requests |
| **Database** | AWS DynamoDB | NoSQL database for scalable data storage |
| **Hosting** | AWS EC2 | Reliable infrastructure for server hosting |
| **Frontend** | HTML/CSS/JS + Bootstrap | Responsive user interface |

### System Architecture

```
┌─────────────────────────────────────┐
│     Client Web Browser              │
│  (HTML, CSS, JavaScript + Bootstrap)│
└────────────────┬────────────────────┘
                 │ HTTP/HTTPS
                 ▼
┌─────────────────────────────────────┐
│    AWS EC2 Instance                 │
│  ┌─────────────────────────────────┐│
│  │  Nginx (Reverse Proxy)          ││
│  └────────────┬────────────────────┘│
│               │                      │
│  ┌────────────▼────────────────────┐│
│  │  Gunicorn (WSGI Server)         ││
│  │  - Flask Application            ││
│  │  - User Authentication          ││
│  │  - Booking Engine               ││
│  │  - Photographer Directory       ││
│  └────────────┬────────────────────┘│
└────────────────┼──────────────────────┘
                 │ boto3 SDK
                 ▼
        ┌────────────────────┐
        │   AWS DynamoDB     │
        │ CaptureMoments_Data│
        │  ┌────────────────┐│
        │  │ User Records   ││
        │  ├────────────────┤│
        │  │ Photographer   ││
        │  │ Records        ││
        │  ├────────────────┤│
        │  │ Booking Records││
        │  └────────────────┘│
        └────────────────────┘
```

---

## 📁 Project Structure

```
CaptureMoments/
│
├── app.py                      # Main Flask application
├── db.py                       # DynamoDB connection & initialization
├── init_database.py            # Database initialization script
├── requirements.txt            # Python dependencies
├── .env.example               # Environment variables template
│
├── templates/                 # Jinja2 HTML templates
│   ├── base.html             # Base template with navigation
│   ├── index.html            # Home page
│   ├── register.html         # User registration
│   ├── login.html            # User login
│   ├── dashboard.html        # Photographer listing & filtering
│   ├── my_bookings.html      # User's bookings view
│   └── admin.html            # Admin dashboard
│
├── static/                    # Static files
│   ├── css/
│   │   └── style.css         # Custom CSS styling
│   └── js/
│       └── common.js         # Common JavaScript utilities
│
├── AWS_DEPLOYMENT_GUIDE.md   # AWS EC2 deployment instructions
├── README.md                 # This file
└── .gitignore               # Git ignore file
```

---

## 🚀 Quick Start

### Local Development

#### 1. Setup Environment
```bash
# Navigate to project directory
cd d:\py\ pro

# Create virtual environment
python -m venv venv
venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

#### 2. Configure Environment
```bash
# Copy example env file
copy .env.example .env

# Edit .env with your AWS credentials
```

#### 3. Initialize Database
```bash
# Run initialization script
python init_database.py
```

#### 4. Start Development Server
```bash
python app.py
```

Access at: `http://localhost:5000`

#### 5. Test Features
- **Register:** Create new account
- **Login:** Use demo / demo123
- **Browse:** View photographers
- **Book:** Reserve photographer
- **Admin:** Access /admin with admin / admin123

---

## 🔄 Detailed Phase Breakdown

### Phase 1: Environment & Backend Skeleton (Hours 1–3)
**Objective:** Establish Flask ↔ DynamoDB communication

✅ **Completed:**
- Flask application initialized with secure session management
- Boto3 SDK configured for DynamoDB access
- Database utility module (db.py) with helper functions
- Environment variables setup with .env support
- Docker-ready project structure

**Key Files:**
- `requirements.txt` - All Python dependencies
- `db.py` - DynamoDB initialization and table management
- `.env.example` - Configuration template

---

### Phase 2: Core Feature Development (Hours 4–8)
**Objective:** Implement booking and authentication features

#### 2.1 User Authentication (Scenario 1 & 3)
✅ **Features:**
- `/register` - New user registration with validation
- `/login` - Secure login with hashed passwords
- Session management for persistent login
- `/logout` - Secure session termination

**Data Storage:**
```
PK: USER#{username}
SK: PROFILE
- user_id (UUID)
- username, email, full_name
- password (SHA-256 hashed)
- role: 'client' | 'admin'
- status: 'active' | 'inactive'
- created_at timestamp
```

#### 2.2 Booking Engine (Scenario 1 & 2)
✅ **Features:**
- `/book` (POST) - Submit photographer booking requests
- Store in DynamoDB with centralized single source of truth
- Booking status tracking: Pending → Confirmed → Completed
- Client email and preferences captured

**Data Storage:**
```
PK: BOOKING#{booking_id}
SK: CLIENT#{client_id}
- booking_id (UUID)
- client_id, client_email
- photographer_id
- event_date, event_type (WEDDING, PORTRAIT, CORPORATE, EVENT, COMMERCIAL)
- notes
- status: 'Pending' | 'Confirmed' | 'Cancelled' | 'Completed'
- created_at, updated_at timestamps
```

#### 2.3 Photographer Directory (Scenario 3)
✅ **Features:**
- `/photographers` - Query photographers with filters
- Filter by event type in real-time
- Display photographer details: name, rating, hourly rate
- Quick "Book Now" functionality

**Data Storage:**
```
PK: PHOTOGRAPHER
SK: PHOTO#{photographer_id}
- id, name, bio
- specializations: ['WEDDING', 'PORTRAIT', ...]
- rating (0-5), hourRate
- availability: true|false
- email, phone
- created_at timestamp
```

---

### Phase 3: Frontend & UX (Hours 9–11)
**Objective:** Professional, responsive user interface

✅ **Implemented:**
- **Base Template:** Navigation, footer, Bootstrap integration
- **Home Page:** Feature showcase, technology stack display
- **Authentication Pages:** Register and login forms with validation
- **Dashboard:** Photographer listing with event type filters
- **Booking Modal:** Modal form for booking details
- **My Bookings:** View user's previous bookings
- **Admin Dashboard:** Statistics and centralized booking management

**Technology:**
- Bootstrap 5.3 for responsive design
- Vanilla JavaScript for interactivity
- Font Awesome icons for UI enhancement
- Custom CSS for professional styling

---

### Phase 4: AWS Deployment (Hours 12–14)
**Objective:** Production deployment on AWS EC2

✅ **Covered in AWS_DEPLOYMENT_GUIDE.md:**
- DynamoDB table creation and schema design
- EC2 instance launch (Amazon Linux 2023)
- Security group configuration
- IAM role setup for DynamoDB access
- Python and dependency installation
- Gunicorn WSGI server configuration
- Nginx reverse proxy setup (optional)
- Systemd service creation for auto-start
- HTTPS/SSL configuration
- Monitoring with CloudWatch

---

## 💻 API Endpoints

### Authentication Routes
| Method | Route | Authentication | Description |
|--------|-------|----------------|-------------|
| GET/POST | `/register` | None | User registration |
| GET/POST | `/login` | None | User login |
| GET | `/logout` | Required | Logout and clear session |

### Booking Routes
| Method | Route | Authentication | Description |
|--------|-------|----------------|-------------|
| GET | `/dashboard` | Required | Display photographer listing |
| GET | `/photographers` | Optional | Get photographers with filters |
| POST | `/book` | Required | Submit booking request |
| GET | `/my-bookings` | Required | View user's bookings |

### Admin Routes
| Method | Route | Authentication | Description |
|--------|-------|----------------|-------------|
| GET | `/admin` | Admin Required | Admin dashboard |
| GET | `/admin/bookings` | Admin Required | Get all bookings |
| PUT | `/admin/bookings/<id>` | Admin Required | Update booking status |

### System Routes
| Method | Route | Description |
|--------|-------|-------------|
| GET | `/` | Home page |
| GET | `/health` | Health check endpoint |

---

## 🔐 Security Features

### Authentication & Authorization
- ✅ Password hashing (SHA-256)
- ✅ Session-based authentication
- ✅ Login required decorators (@login_required)
- ✅ Admin role verification (@admin_required)

### AWS Security
- ✅ IAM role-based access (no hardcoded keys)
- ✅ DynamoDB encryption at rest
- ✅ EC2 security groups (SSH, HTTP, HTTPS)
- ✅ VPC isolation

### Best Practices
- ✅ Input validation on all routes
- ✅ HTTPS enforcement recommended
- ✅ Environment variables for secrets
- ✅ CSRF protection ready (add flask-wtf)

---

## 📊 Database Schema (Single Table Design)

### CaptureMoments_Data Table

**Partition Key (PK):** USER#username | PHOTOGRAPHER | BOOKING#id
**Sort Key (SK):** PROFILE | PHOTO#id | CLIENT#id

### Design Advantages
✅ Single table simplicity
✅ Fast queries and scans
✅ Cost-effective
✅ Easy to extend with new record types

### Sample Queries
```python
# Get user
table.get_item(Key={'PK': 'USER#john', 'SK': 'PROFILE'})

# Get all photographers
table.query(KeyConditionExpression='PK = :pk',
    ExpressionAttributeValues={':pk': 'PHOTOGRAPHER'})

# Get bookings for user
table.query(KeyConditionExpression='PK = :pk',
    ExpressionAttributeValues={':pk': 'BOOKING#...'},
    FilterExpression='client_id = :client_id')
```

---

## 🧪 Testing

### Manual Testing Credentials
```
Demo Client:
  Username: demo
  Password: demo123

Admin:
  Username: admin
  Password: admin123
```

### Test Scenarios
1. **User Registration:** Create new account
2. **User Login:** Authenticate with credentials
3. **Browse Photographers:** Filter by event type
4. **Make Booking:** Submit photographer request
5. **View Bookings:** Check personal booking history
6. **Admin Functions:** Update booking statuses

---

## 🐛 Troubleshooting

### Common Issues

**Port 5000 Already In Use**
```bash
# Windows: Change port in app.py or use:
python -m flask --app app run --port 8000
```

**DynamoDB Connection Error**
```bash
# Check AWS credentials in .env file
# Verify table name matches DYNAMODB_TABLE_NAME
# Ensure local dev has correct IAM permissions
```

**Import Errors**
```bash
# Reinstall dependencies
pip install --upgrade -r requirements.txt
```

**Session Not Persisting**
```python
# Ensure FLASK_SECRET_KEY is set in .env
# Check browser accepts cookies
```

---

## 📈 Performance Considerations

### Scalability
- **DynamoDB on-demand billing:** Auto-scales with load
- **EC2 auto-scaling:** Can add more instances during peak seasons
- **Gunicorn workers:** Tune based on CPU cores
- **Nginx caching:** Static assets cached

### Optimization
- Index critical queries for faster lookups
- Archive old bookings to optimize scan times
- Use CloudFront CDN for static files
- Implement database connection pooling

---

## 🔄 CI/CD Recommendations

### GitHub Actions Pipeline
```yaml
1. On push to main:
   - Run tests
   - Build Docker image
   - Deploy to EC2
   - Smoke test endpoints
   - Notify team
```

### Manual Deployment
```bash
ssh -i key.pem ec2-user@ip-address
cd ~/CaptureMoments
git pull origin main
pip install -r requirements.txt
sudo systemctl restart capturemoments
```

---

## 📝 Future Enhancements

### Phase 5 (Optional)
- [ ] Payment integration (Stripe/PayPal)
- [ ] Email notifications (SES)
- [ ] SMS alerts (SNS)
- [ ] Mobile app (React Native)
- [ ] Real-time chat (WebSockets)
- [ ] Review & rating system
- [ ] Calendar integration
- [ ] Advanced analytics
- [ ] Multi-language support
- [ ] Two-factor authentication

---

## 📚 Dependencies

### Python Packages
- **Flask 3.0.0** - Web framework
- **boto3 1.28.85** - AWS SDK
- **python-dotenv 1.0.0** - Environment management
- **Werkzeug 3.0.1** - WSGI utilities
- **Gunicorn 21.2.0** - Production server

### Frontend
- **Bootstrap 5.3** - CSS framework
- **Bootstrap Icons** - Icon library
- **Vanilla JavaScript** - No framework required

---

## 📞 Support

### Resources
- [Flask Documentation](https://flask.palletsprojects.com/)
- [AWS DynamoDB Guide](https://docs.aws.amazon.com/dynamodb/)
- [Boto3 Documentation](https://boto3.amazonaws.com/v1/documentation/api/latest/index.html)
- [Bootstrap Documentation](https://getbootstrap.com/docs/)

### Getting Help
1. Check AWS Deployment Guide for setup issues
2. Review logs: `sudo journalctl -u capturemoments.service -f`
3. Check DynamoDB table status in AWS Console
4. Verify IAM permissions and roles

---

## 📄 License

This project is built for CaptureMoments Photography. All rights reserved.

---

## ✨ Conclusion

The CaptureMoments Photographer Booking Platform demonstrates:
- ✅ Cloud-native architecture with AWS
- ✅ Scalable backend with Flask
- ✅ Efficient NoSQL database design
- ✅ Professional responsive frontend
- ✅ Production-ready deployment

**Status:** Ready for deployment and testing! 🎉

---

**Last Updated:** March 2024
**Version:** 1.0.0
