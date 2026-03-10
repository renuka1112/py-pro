# CaptureMoments API Endpoints Reference

**Base URL:** http://127.0.0.1:5000

---

## 📍 Core Endpoints (12 Routes)

### 1. Home & Health
```
GET / - Home page (public)
GET /health - Health check endpoint (public)
```

---

### 2. Authentication Routes (3 endpoints)

#### Registration
```
GET  /register - Registration form page
POST /register - Create new user account
     JSON Body: {
       "full_name": "John Doe",
       "username": "johndoe",
       "email": "john@example.com",
       "password": "password123"
     }
     Response: {
       "success": true,
       "message": "Registration successful! Please log in."
     }
     Status: 201 Created | 400 Bad Request | 409 Conflict
```

#### Login
```
GET  /login - Login form page
POST /login - Authenticate user and create session
     JSON Body: {
       "username": "johndoe",
       "password": "password123"
     }
     Response: {
       "success": true,
       "message": "Login successful!",
       "redirect": "/dashboard",
       "user": { ... }
     }
     Status: 200 OK | 401 Unauthorized
```

#### Logout
```
GET /logout - Clear session and redirect to home
     Redirects to: /
```

---

### 3. User Features (3 endpoints)

#### Dashboard
```
GET /dashboard - Photographer listing page (requires login)
     Status: 200 OK | 302 Redirect to login
```

#### Photographers Directory
```
GET /photographers?event_type=WEDDING - Get photographers list
     Query Parameters:
       - event_type (optional): WEDDING, PORTRAIT, CORPORATE, EVENT, COMMERCIAL
     
     Response: {
       "photographers": [
         {
           "id": "PHOTO001",
           "name": "Sarah Johnson",
           "specializations": ["WEDDING", "PORTRAIT"],
           "rating": 4.9,
           "hourRate": 150,
           "bio": "..."
         }
       ]
     }
     Status: 200 OK
```

#### My Bookings
```
GET /my-bookings - Get current user's bookings (requires login)
    
    Response: {
      "bookings": [
        {
          "booking_id": "BOOKING#abc123",
          "photographer_id": "PHOTO001",
          "event_type": "WEDDING",
          "event_date": "2024-06-15",
          "notes": "...",
          "status": "Pending",
          "created_at": "2024-03-09T19:30:00+00:00"
        }
      ]
    }
    Status: 200 OK | 302 Redirect to login
```

---

### 4. Booking Management (2 endpoints)

#### Create Booking
```
POST /book - Submit new booking request (requires login)
     JSON Body: {
       "photographer_id": "PHOTO001",
       "event_date": "2024-06-15",
       "event_type": "WEDDING",
       "notes": "Please bring assistants"
     }
     
     Response: {
       "success": true,
       "message": "Booking request submitted successfully!",
       "booking_id": "BOOKING#550e8400..."
     }
     Status: 201 Created | 400 Bad Request | 403 Unauthorized
```

---

### 5. Admin Features (3 endpoints)

#### Admin Dashboard Page
```
GET /admin - Admin dashboard page (requires admin role)
     Status: 200 OK | 403 Forbidden
```

#### Get All Bookings
```
GET /admin/bookings - Fetch all bookings (admin only)
     
     Response: {
       "bookings": [
         {
           "PK": "BOOKING#...",
           "SK": "CLIENT#...",
           "booking_id": "BOOKING#...",
           "client_id": "...",
           "client_email": "john@example.com",
           "photographer_id": "PHOTO001",
           "event_type": "WEDDING",
           "event_date": "2024-06-15",
           "status": "Pending",
           "created_at": "2024-03-09T...",
           "updated_at": "2024-03-09T..."
         }
       ]
     }
     Status: 200 OK | 403 Forbidden
```

#### Update Booking Status
```
PUT /admin/bookings/<booking_id> - Update booking status (admin only)
    
    JSON Body: {
      "status": "Confirmed"
    }
    
    Valid Statuses: "Pending", "Confirmed", "Cancelled", "Completed"
    
    Response: {
      "success": true,
      "message": "Booking updated"
    }
    Status: 200 OK | 400 Bad Request | 403 Forbidden | 404 Not Found
```

---

## 🔐 Authentication & Authorization

### Login Requirements
- **Public Routes:** `/`, `/health`, `/register`, `/login`
- **Authenticated Routes:** `/dashboard`, `/photographers`, `/book`, `/my-bookings`
- **Admin Routes:** `/admin`, `/admin/bookings`, `/admin/bookings/<id>`

### Session Variables (Set on Login)
```python
session['user_id']       # UUID of logged-in user
session['username']      # Username
session['full_name']     # User's full name
session['email']         # User's email
session['role']          # 'client' or 'admin'
```

---

## 📊 Status Codes

| Code | Meaning | When Used |
|------|---------|-----------|
| 200 | OK | Successful GET/PUT request |
| 201 | Created | Successful POST (resource created) |
| 302 | Redirect | Redirect to login/dashboard |
| 400 | Bad Request | Invalid input data |
| 401 | Unauthorized | Invalid login credentials |
| 403 | Forbidden | Admin-only route accessed by non-admin |
| 404 | Not Found | Resource not found |
| 409 | Conflict | Username already exists |
| 500 | Server Error | Database/unexpected error |

---

## 🧪 Quick Test Commands (Browser Console)

### Test Login API
```javascript
fetch('/login', {
  method: 'POST',
  headers: {'Content-Type': 'application/json'},
  body: JSON.stringify({username: 'demo', password: 'demo123'})
})
.then(r => r.json())
.then(d => console.log(d))
```

### Test Get Bookings
```javascript
fetch('/my-bookings')
.then(r => r.json())
.then(d => console.log(d.bookings))
```

### Test Get Photographers
```javascript
fetch('/photographers?event_type=WEDDING')
.then(r => r.json())
.then(d => console.log(d.photographers))
```

### Test Create Booking
```javascript
fetch('/book', {
  method: 'POST',
  headers: {'Content-Type': 'application/json'},
  body: JSON.stringify({
    photographer_id: 'PHOTO001',
    event_date: '2024-06-15',
    event_type: 'WEDDING',
    notes: 'Test booking'
  })
})
.then(r => r.json())
.then(d => console.log(d))
```

### Test Admin - Get All Bookings
```javascript
fetch('/admin/bookings')
.then(r => r.json())
.then(d => console.log(d.bookings))
```

### Test Admin - Update Booking Status
```javascript
fetch('/admin/bookings/BOOKING_ID_HERE', {
  method: 'PUT',
  headers: {'Content-Type': 'application/json'},
  body: JSON.stringify({status: 'Confirmed'})
})
.then(r => r.json())
.then(d => console.log(d))
```

---

## 📋 API Validation Rules

### Registration
- ✓ Username must be unique
- ✓ Password must be ≥6 characters
- ✓ Email format validated
- ✓ All fields required

### Booking
- ✓ Photographer ID required
- ✓ Event date required
- ✓ Event type required
- ✓ Must be logged in
- ✓ Notes optional

### Admin Update
- ✓ Valid status values required
- ✓ Booking must exist
- ✓ Admin role required

---

## 🗄️ Data Models

### User Model
```python
{
  'user_id': 'UUID',
  'username': 'unique_string',
  'email': 'valid_email',
  'full_name': 'string',
  'password': 'sha256_hash',  # Never transmitted
  'role': 'client|admin',
  'created_at': 'ISO_8601_timestamp'
}
```

### Photographer Model
```python
{
  'id': 'PHOTO###',
  'name': 'string',
  'bio': 'string',
  'specializations': ['WEDDING', 'PORTRAIT', ...],
  'hourRate': 'number',
  'rating': '4.9',
  'email': 'string',
  'availability': 'boolean'
}
```

### Booking Model
```python
{
  'booking_id': 'UUID',
  'client_id': 'UUID',
  'client_email': 'string',
  'photographer_id': 'PHOTO###',
  'event_type': 'WEDDING|PORTRAIT|CORPORATE|EVENT|COMMERCIAL',
  'event_date': 'YYYY-MM-DD',
  'notes': 'string',
  'status': 'Pending|Confirmed|Cancelled|Completed',
  'created_at': 'ISO_8601_timestamp',
  'updated_at': 'ISO_8601_timestamp'
}
```

---

## 🔄 Request/Response Flow

### Typical Booking Flow
```
1. User visits /register
   ↓
2. Submits registration form (AJAX)
   POST /register
   ↓
3. Account created, redirected to /login
   ↓
4. User logs in
   POST /login
   ↓
5. Session created, user at /dashboard
   ↓
6. Views photographers
   GET /photographers?event_type=WEDDING
   ↓
7. Clicks "Book Now"
   POST /book
   ↓
8. Views bookings
   GET /my-bookings
   ↓
9. Admin reviews
   GET /admin/bookings
   ↓
10. Admin updates status
    PUT /admin/bookings/<id>
```

---

## 🚀 Deployment Note

When deploying to AWS with real DynamoDB:
- Change `DEMO_MODE = False` in app.py
- Configure AWS credentials (IAM role on EC2)
- Update `.env` with DynamoDB table name and region
- Run `init_database.py` to populate photographers

