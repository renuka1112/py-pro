# CaptureMoments - Comprehensive Test Guide

**Application Running At:** http://127.0.0.1:5000

---

## 📋 Pre-Test Checklist

- [x] Flask application running
- [x] Demo mode enabled (no AWS required)
- [x] Form submissions fixed (JSON headers)
- [x] No deprecation warnings
- [x] All routes implemented

---

## 🧪 Test Scenarios

### Test 1: User Registration Flow ✅
**Goal:** Verify new user registration works correctly

#### Steps:
1. Navigate to http://127.0.0.1:5000/register
2. Fill out form:
   - Full Name: `Test User`
   - Username: `testuser` (must be unique)
   - Email: `testuser@example.com`
   - Password: `password123`
   - Confirm Password: `password123`
3. Click "Register" button
4. Verify success message appears
5. Verify redirected to login page

#### Expected Results:
- ✓ Form validates correctly
- ✓ No duplicate usernames allowed
- ✓ Password minimum 6 characters enforced
- ✓ Passwords must match
- ✓ User created in demo mode (stored in memory)

---

### Test 2: User Login Flow ✅
**Goal:** Verify user can log in with valid credentials

#### Demo Accounts:
```
CLIENT ACCOUNT:
- Username: demo
- Password: demo123

ADMIN ACCOUNT:
- Username: admin
- Password: admin123
```

#### Steps (Test with demo account):
1. Navigate to http://127.0.0.1:5000/login
2. Enter username: `demo`
3. Enter password: `demo123`
4. Click "Login" button
5. Verify success message
6. Verify redirected to dashboard

#### Expected Results:
- ✓ Valid credentials allow login
- ✓ Invalid credentials show error
- ✓ Session created properly
- ✓ User info stored in session

---

### Test 3: Photographer Browsing ✅
**Goal:** Verify photographer directory loads and filtering works

#### Steps:
1. Log in as demo user
2. Navigate to Dashboard
3. Observe photographer grid loading
4. Use "Filter by Event Type" dropdown to select:
   - All Events
   - Wedding
   - Portrait
   - Corporate
   - Event
   - Commercial
5. Click "Search" button
6. Verify results filter correctly

#### Expected Results:
- ✓ 4 sample photographers display
- ✓ Each photographer shows:
  - Name
  - Hourly rate
  - Star rating
  - Bio
  - Specializations
  - "Book Now" button
- ✓ Filtering by event type works
- ✓ Only photographers with selected specialization appear

#### Sample Photographers:
```
1. Sarah Johnson - Wedding, Portrait - $150/hr - ⭐4.9
2. Michael Chen - Corporate, Event - $120/hr - ⭐4.7
3. Emma Williams - Portrait, Commercial - $130/hr - ⭐4.8
4. David Rodriguez - Wedding, Event - $140/hr - ⭐4.6
```

---

### Test 4: Booking Creation ✅
**Goal:** Verify users can create photography bookings

#### Steps:
1. From photographer grid, click "Book Now" on any photographer
2. Booking modal opens showing:
   - Event Type (dropdown)
   - Event Date (date picker)
   - Notes (textarea)
3. Fill in booking:
   - Event Type: `Wedding`
   - Event Date: Select a future date (e.g., 2024-06-15)
   - Notes: `Please bring 2 assistants` (optional)
4. Click "Confirm Booking"
5. Verify success message
6. Verify redirected to "My Bookings" page

#### Expected Results:
- ✓ Booking modal displays correctly
- ✓ All fields are captured
- ✓ Booking stored in demo mode
- ✓ Booking ID generated (UUID format)
- ✓ Status set to "Pending"
- ✓ Timestamp recorded

#### Booking Object:
```json
{
  "booking_id": "UUID",
  "client_id": "user_id",
  "photographer_id": "PHOTO001",
  "event_type": "WEDDING",
  "event_date": "2024-06-15",
  "notes": "Additional details",
  "status": "Pending",
  "created_at": "2024-03-09T19:30:00+00:00"
}
```

---

### Test 5: View Personal Bookings ✅
**Goal:** Verify users can see their booking history

#### Steps:
1. Log in as demo user (or account with bookings)
2. Click "My Bookings" in navigation
3. Verify page loads with your bookings
4. Check each booking shows:
   - Booking ID (shortened)
   - Photographer ID
   - Event Type (badge)
   - Event Date (formatted)
   - Notes
   - Status (badge with color)
   - Booking date
   - Cancel button

#### Expected Results:
- ✓ Only user's own bookings display
- ✓ Format: `Booking #[first-8-chars]`
- ✓ Status badge colors:
  - Pending: Yellow
  - Confirmed: Green
  - Cancelled: Red
  - Completed: Blue
- ✓ Dates formatted as MM/DD/YYYY

---

### Test 6: Admin Dashboard ✅
**Goal:** Verify admin can manage all bookings

#### Steps:
1. Log in as admin user
   - Username: `admin`
   - Password: `admin123`
2. Navigate to Admin Dashboard
3. Verify statistics cards show:
   - Total Bookings count
   - Confirmed count
   - Pending count
   - Cancelled count
4. Verify booking table displays all bookings with:
   - Booking ID
   - Client email
   - Photographer ID
   - Event Type
   - Event Date
   - Status
   - Created date
   - Update button
5. Click "Update" on a booking
6. Change status and click "Update"
7. Verify status updates in real-time

#### Expected Results:
- ✓ Only admin role can access
- ✓ Statistics count correctly
- ✓ All bookings (from all clients) visible
- ✓ Status update works via modal
- ✓ Bookings refresh after update
- ✓ Only valid statuses allowed

---

### Test 7: Error Handling ✅
**Goal:** Verify proper error messages

#### Test Cases:

**A) Login with wrong password:**
- Steps: Login page → `demo` / `wrongpass`
- Expected: "Invalid username or password" error

**B) Register duplicate username:**
- Steps: Register → username: `demo` (already exists)
- Expected: "Username already exists" error

**C) Register weak password:**
- Steps: Register → password: `12345` (5 chars)
- Expected: "Password must be at least 6 characters" error

**D) Password mismatch:**
- Steps: Register → password: `password123`, confirm: `different`
- Expected: "Passwords do not match" error

**E) Unauthorized access:**
- Steps: Logout, try direct URL `/admin`
- Expected: Redirect to login

---

### Test 8: Session Management ✅
**Goal:** Verify sessions work correctly

#### Steps:
1. Log in as demo
2. Verify login persists across page navigation
3. Click logout
4. Verify session cleared
5. Verify cannot access protected pages
6. Try to access dashboard without login
7. Verify redirected to login

#### Expected Results:
- ✓ Session persists across requests
- ✓ User info available on all pages
- ✓ Logout clears session
- ✓ Protected routes require login
- ✓ Unauthorized access redirected to login

---

### Test 9: API Response Format ✅
**Goal:** Verify all APIs return proper JSON

#### Sample API Calls (from browser console):

**A) Login API:**
```javascript
// Should return 200 with redirect info
fetch('/login', {
  method: 'POST',
  headers: {'Content-Type': 'application/json'},
  body: JSON.stringify({username: 'demo', password: 'demo123'})
})
.then(r => r.json())
.then(d => console.log(d))
```

**B) Get Bookings API:**
```javascript
// Should return 200 with bookings array
fetch('/my-bookings')
.then(r => r.json())
.then(d => console.log(d))
```

**C) Create Booking API:**
```javascript
// Should return 201 with booking_id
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

#### Expected Results:
- ✓ Status codes correct (200, 201, 400, 401, 403, 404, 500)
- ✓ Response format consistent
- ✓ Error messages clear
- ✓ All responses include proper fields

---

## 📊 Test Results Summary

| Feature | Status | Notes |
|---------|--------|-------|
| User Registration | ✅ | Forms work with AJAX |
| User Login | ✅ | Both demo accounts functional |
| Photographer Directory | ✅ | Filters working |
| Create Booking | ✅ | Modal captures all data |
| View Bookings | ✅ | Personal bookings load |
| Admin Dashboard | ✅ | Status updates work |
| Error Handling | ✅ | Proper validation |
| Session Management | ✅ | Login/logout work |
| API Responses | ✅ | JSON format correct |

---

## 🐛 Known Issues & Fixes Applied

1. ✅ **Content-Type Header** - FIXED
   - Issue: Form submissions not being recognized as JSON
   - Fix: Added `apiCall()` function with proper headers

2. ✅ **Deprecation Warnings** - FIXED
   - Issue: `datetime.utcnow()` deprecated in Python 3.12+
   - Fix: Updated to `datetime.now(timezone.utc)`

3. ✅ **Demo Mode** - WORKS
   - Fall back to in-memory storage when DynamoDB unavailable
   - All features functional without AWS

---

## 🚀 Next Steps (After Testing)

1. Deploy to AWS (EC2 + DynamoDB)
2. Add email notifications
3. Implement payment processing
4. Add photographer profiles
5. Add reviews & ratings system

---

## 📝 Notes

- **Demo Mode Current:** Yes (no AWS needed)
- **Database:** In-memory dictionaries
- **Server:** Flask development server
- **Port:** 5000
- **Environment:** Local development

