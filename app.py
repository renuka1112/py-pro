"""
CaptureMoments Photographer Booking Platform
Flask Backend Application

Supports three key scenarios:
1. Efficient Booking System for Clients
2. Centralized Booking Management
3. Easy Access to Photography Services
"""

from flask import Flask, render_template, request, jsonify, session, redirect, url_for
import os
from dotenv import load_dotenv
import uuid
from datetime import datetime, timezone
import hashlib
from functools import wraps
import json
import stripe

# Load environment variables
load_dotenv()

# Initialize Flask app
app = Flask(__name__)
app.secret_key = os.getenv('FLASK_SECRET_KEY', 'dev-secret-key-change-in-production')

# Initialize email service
from mail_service import init_mail, send_registration_email, send_booking_confirmation, send_booking_status_update, send_review_notification
init_mail(app)
EMAIL_ENABLED = os.getenv('EMAIL_ENABLED', 'False').lower() == 'true'

# Initialize Stripe payment processing
stripe.api_key = os.getenv('STRIPE_SECRET_KEY', 'sk_test_demo')
STRIPE_ENABLED = os.getenv('STRIPE_ENABLED', 'False').lower() == 'true'
STRIPE_PUBLISHABLE_KEY = os.getenv('STRIPE_PUBLISHABLE_KEY', 'pk_test_demo')

# Demo mode for local development (no AWS needed)
DEMO_MODE = True  # Set to False when AWS DynamoDB is configured
demo_users = {}
demo_bookings = {}
demo_photographers = {}
demo_reviews = {}

# Initialize demo users
demo_users['demo'] = {
    'user_id': str(uuid.uuid4()),
    'username': 'demo',
    'email': 'demo@capturemoments.local',
    'password': hashlib.sha256('demo123'.encode()).hexdigest(),
    'full_name': 'Demo User',
    'role': 'client',
    'created_at': datetime.now(timezone.utc).isoformat()
}

demo_users['admin'] = {
    'user_id': str(uuid.uuid4()),
    'username': 'admin',
    'email': 'admin@capturemoments.local',
    'password': hashlib.sha256('admin123'.encode()).hexdigest(),
    'full_name': 'Admin User',
    'role': 'admin',
    'created_at': datetime.now(timezone.utc).isoformat()
}

# Initialize demo photographers
demo_photographers['PHOTO001'] = {
    'photographer_id': 'PHOTO001',
    'name': 'Sarah Johnson',
    'email': 'sarah@capturemoments.local',
    'bio': 'Award-winning photographer specializing in weddings and events with 10+ years experience',
    'hourly_rate': 150,
    'specializations': ['WEDDING', 'PORTRAIT', 'EVENT'],
    'rating': 0,
    'review_count': 0,
    'availability': True,
    'location': 'San Francisco, CA',
    'phone': '(555) 123-4567',
    'portfolio_images': [
        {'title': 'Elegant Wedding Ceremony', 'url': 'https://images.unsplash.com/photo-1519741497674-611481863552?w=500'},
        {'title': 'Bride Portrait', 'url': 'https://images.unsplash.com/photo-1544078751-58fee2d8a03b?w=500'},
        {'title': 'Event Coverage', 'url': 'https://images.unsplash.com/photo-1469341125552-c49003a59fbb?w=500'}
    ],
    'years_experience': 10,
    'awards': ['Best Wedding Photographer 2023', 'Excellence in Event Photography 2022'],
    'created_at': datetime.now(timezone.utc).isoformat()
}

demo_photographers['PHOTO002'] = {
    'photographer_id': 'PHOTO002',
    'name': 'Michael Chen',
    'email': 'michael@capturemoments.local',
    'bio': 'Professional corporate and commercial photographer. Specialized in product shots and corporate events.',
    'hourly_rate': 120,
    'specializations': ['CORPORATE', 'PRODUCT', 'EVENT'],
    'rating': 0,
    'review_count': 0,
    'availability': True,
    'location': 'New York, NY',
    'phone': '(555) 234-5678',
    'portfolio_images': [
        {'title': 'Corporate Event', 'url': 'https://images.unsplash.com/photo-1552664730-d307ca884978?w=500'},
        {'title': 'Product Photography', 'url': 'https://images.unsplash.com/photo-1491553895911-0055eca6402d?w=500'},
        {'title': 'Conference Coverage', 'url': 'https://images.unsplash.com/photo-1552664730-d307ca884978?w=500'}
    ],
    'years_experience': 12,
    'awards': ['Corporate Photographer of the Year 2023'],
    'created_at': datetime.now(timezone.utc).isoformat()
}

demo_photographers['PHOTO003'] = {
    'photographer_id': 'PHOTO003',
    'name': 'Emma Wilson',
    'email': 'emma@capturemoments.local',
    'bio': 'Creative portrait artist focusing on family sessions and graduation photos. 8 years in the industry.',
    'hourly_rate': 100,
    'specializations': ['PORTRAIT', 'FAMILY', 'GRADUATION'],
    'rating': 0,
    'review_count': 0,
    'availability': True,
    'location': 'Los Angeles, CA',
    'phone': '(555) 345-6789',
    'portfolio_images': [
        {'title': 'Family Portrait Session', 'url': 'https://images.unsplash.com/photo-1511895426328-dc8714191300?w=500'},
        {'title': 'Graduation Photos', 'url': 'https://images.unsplash.com/photo-1533461502717-83791675a48a?w=500'},
        {'title': 'Children Portrait', 'url': 'https://images.unsplash.com/photo-1503454537195-1dcabb73ffb9?w=500'}
    ],
    'years_experience': 8,
    'awards': ['Rising Star Photographer 2023', 'Best Family Portraits 2022'],
    'created_at': datetime.now(timezone.utc).isoformat()
}

demo_photographers['PHOTO004'] = {
    'photographer_id': 'PHOTO004',
    'name': 'David Martinez',
    'email': 'david@capturemoments.local',
    'bio': 'Sports and landscape photography expert. Captures dynamic moments in professional sports.',
    'hourly_rate': 130,
    'specializations': ['SPORTS', 'LANDSCAPE', 'WILDLIFE'],
    'rating': 0,
    'review_count': 0,
    'availability': True,
    'location': 'Denver, CO',
    'phone': '(555) 456-7890',
    'portfolio_images': [
        {'title': 'Mountain Landscape', 'url': 'https://images.unsplash.com/photo-1506905925346-21bda4d32df4?w=500'},
        {'title': 'Sports Action Shot', 'url': 'https://images.unsplash.com/photo-1461896836934-ffe607ba8211?w=500'},
        {'title': 'Wildlife Photography', 'url': 'https://images.unsplash.com/photo-1474511320723-9a56873867b5?w=500'}
    ],
    'years_experience': 15,
    'awards': ['Wildlife Photographer of the Year 2023', 'Best Sports Photography 2022'],
    'created_at': datetime.now(timezone.utc).isoformat()
}

# Initialize demo bookings with sample data
demo_user_id = demo_users['demo']['user_id']
demo_bookings[str(uuid.uuid4())] = {
    'booking_id': str(uuid.uuid4()),
    'client_id': demo_user_id,
    'client_email': demo_users['demo']['email'],
    'client_name': demo_users['demo']['full_name'],
    'photographer_id': 'PHOTO001',
    'event_date': '2026-06-15',
    'event_type': 'WEDDING',
    'notes': 'Beautiful outdoor wedding ceremony with golden hour shots',
    'status': 'Pending',
    'created_at': datetime.now(timezone.utc).isoformat(),
    'updated_at': datetime.now(timezone.utc).isoformat()
}

demo_bookings[str(uuid.uuid4())] = {
    'booking_id': str(uuid.uuid4()),
    'client_id': demo_user_id,
    'client_email': demo_users['demo']['email'],
    'client_name': demo_users['demo']['full_name'],
    'photographer_id': 'PHOTO002',
    'event_date': '2026-05-20',
    'event_type': 'CORPORATE',
    'notes': 'Annual conference and team building event photography',
    'status': 'Confirmed',
    'created_at': datetime.now(timezone.utc).isoformat(),
    'updated_at': datetime.now(timezone.utc).isoformat()
}

demo_bookings[str(uuid.uuid4())] = {
    'booking_id': str(uuid.uuid4()),
    'client_id': demo_user_id,
    'client_email': demo_users['demo']['email'],
    'client_name': demo_users['demo']['full_name'],
    'photographer_id': 'PHOTO003',
    'event_date': '2026-07-10',
    'event_type': 'PORTRAIT',
    'notes': 'Family portrait session with 4 people including children',
    'status': 'Pending',
    'created_at': datetime.now(timezone.utc).isoformat(),
    'updated_at': datetime.now(timezone.utc).isoformat()
}

demo_bookings[str(uuid.uuid4())] = {
    'booking_id': str(uuid.uuid4()),
    'client_id': demo_user_id,
    'client_email': demo_users['demo']['email'],
    'client_name': demo_users['demo']['full_name'],
    'photographer_id': 'PHOTO004',
    'event_date': '2026-08-05',
    'event_type': 'SPORTS',
    'notes': 'High school soccer tournament and finals coverage',
    'status': 'Confirmed',
    'created_at': datetime.now(timezone.utc).isoformat(),
    'updated_at': datetime.now(timezone.utc).isoformat()
}

demo_bookings[str(uuid.uuid4())] = {
    'booking_id': str(uuid.uuid4()),
    'client_id': demo_user_id,
    'client_email': demo_users['demo']['email'],
    'client_name': demo_users['demo']['full_name'],
    'photographer_id': 'PHOTO001',
    'event_date': '2026-09-12',
    'event_type': 'EVENT',
    'notes': 'Birthday party celebration with friends and family',
    'status': 'Pending',
    'created_at': datetime.now(timezone.utc).isoformat(),
    'updated_at': datetime.now(timezone.utc).isoformat()
}

# Try to import database utilities
try:
    from db import get_table
    HAS_DYNAMODB = True
except:
    HAS_DYNAMODB = False
    DEMO_MODE = True

# ==================== UTILITY FUNCTIONS ====================

def hash_password(password):
    """Hash password using SHA-256"""
    return hashlib.sha256(password.encode()).hexdigest()

def login_required(f):
    """Decorator to require login for routes"""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated_function

def admin_required(f):
    """Decorator to require admin access"""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session or session.get('role') != 'admin':
            return jsonify({'error': 'Unauthorized'}), 403
        return f(*args, **kwargs)
    return decorated_function

# ==================== PHASE 1: BASIC ROUTES ====================

@app.route('/')
def index():
    """Home page"""
    return render_template('index.html')

@app.route('/health')
def health():
    """Health check endpoint"""
    return jsonify({'status': 'healthy', 'service': 'CaptureMoments Booking System'})

# ==================== SCHEDULING & AVAILABILITY ====================

@app.route('/photographer/<photographer_id>/availability', methods=['GET'])
def photographer_availability(photographer_id):
    """Get photographer availability for a given month"""
    try:
        from datetime import timedelta
        year = request.args.get('year', type=int)
        month = request.args.get('month', type=int)
        
        if not year or not month:
            return jsonify({'error': 'Year and month parameters required'}), 400
        
        # Demo mode - return mock availability
        if DEMO_MODE:
            if photographer_id not in demo_photographers:
                return jsonify({'error': 'Photographer not found'}), 404
            
            # Generate mock availability (all weekdays available)
            availability = {}
            from calendar import monthrange, monthcalendar
            
            days_in_month = monthrange(year, month)[1]
            
            for day in range(1, days_in_month + 1):
                date_str = f"{year:04d}-{month:02d}-{day:02d}"
                # Weekends off (Saturday=5, Sunday=6)
                from datetime import date as date_obj
                weekday = date_obj(year, month, day).weekday()
                
                if weekday < 5:  # Monday to Friday
                    availability[date_str] = {
                        'available': True,
                        'slots': ['9:00 AM', '11:00 AM', '2:00 PM', '4:00 PM'],
                        'booked_slots': []
                    }
                else:
                    availability[date_str] = {
                        'available': False,
                        'slots': [],
                        'booked_slots': []
                    }
            
            # Mark booked dates
            for booking in demo_bookings.values():
                if booking.get('photographer_id') == photographer_id:
                    booked_date = booking.get('event_date', '').split(' ')[0]  # Get date part
                    if booked_date in availability:
                        availability[booked_date]['booked_slots'].append('BOOKED')
            
            return jsonify({
                'photographer_id': photographer_id,
                'year': year,
                'month': month,
                'availability': availability
            }), 200
        
        # DynamoDB mode would go here
        return jsonify({
            'photographer_id': photographer_id,
            'year': year,
            'month': month,
            'availability': {}
        }), 200
    except Exception as e:
        return jsonify({'error': f'Failed to fetch availability: {str(e)}'}), 500

@app.route('/photographer/<photographer_id>/schedule', methods=['GET', 'POST'])
def photographer_schedule(photographer_id):
    """Get or set photographer schedule"""
    if request.method == 'GET':
        try:
            # Demo mode
            if DEMO_MODE:
                if photographer_id not in demo_photographers:
                    return jsonify({'error': 'Photographer not found'}), 404
                
                # Return bookings for this photographer
                bookings = [
                    b for b in demo_bookings.values()
                    if b.get('photographer_id') == photographer_id
                ]
                
                return jsonify({
                    'photographer_id': photographer_id,
                    'bookings': bookings
                }), 200
            
            # DynamoDB mode would go here
            return jsonify({'bookings': []}), 200
        except Exception as e:
            return jsonify({'error': f'Failed to fetch schedule: {str(e)}'}), 500

# ==================== PHASE 2: AUTHENTICATION ====================

@app.route('/register', methods=['GET', 'POST'])
def register():
    """User registration route
    Scenario 1: Clients register to access booking platform
    """
    if request.method == 'GET':
        return render_template('register.html')
    
    if request.method == 'POST':
        # Handle both JSON and form data
        if request.is_json:
            data = request.get_json()
            username = data.get('username', '').strip()
            email = data.get('email', '').strip()
            password = data.get('password', '')
            full_name = data.get('full_name', '').strip()
        else:
            username = request.form.get('username', '').strip()
            email = request.form.get('email', '').strip()
            password = request.form.get('password', '')
            full_name = request.form.get('full_name', '').strip()
        
        # Validation
        if not all([username, email, password, full_name]):
            if request.is_json:
                return jsonify({'error': 'All fields are required'}), 400
            return redirect(url_for('register') + '?error=All%20fields%20are%20required')
        
        if len(password) < 6:
            if request.is_json:
                return jsonify({'error': 'Password must be at least 6 characters'}), 400
            return redirect(url_for('register') + '?error=Password%20must%20be%20at%20least%206%20characters')
        
        # Demo mode registration
        if DEMO_MODE:
            if username in demo_users:
                if request.is_json:
                    return jsonify({'error': 'Username already exists'}), 409
                return redirect(url_for('register') + '?error=Username%20already%20exists')
            
            demo_users[username] = {
                'user_id': str(uuid.uuid4()),
                'username': username,
                'email': email,
                'password': hashlib.sha256(password.encode()).hexdigest(),
                'full_name': full_name,
                'role': 'client',
                'created_at': datetime.now(timezone.utc).isoformat()
            }
            
            # Send welcome email
            if EMAIL_ENABLED:
                send_registration_email(email, full_name)
            
            if request.is_json:
                return jsonify({'success': True, 'message': 'Registration successful! Please log in.'}), 201
            return redirect(url_for('login'))
        
        # DynamoDB mode
        table = get_table()
        try:
            response = table.get_item(Key={'PK': f'USER#{username}', 'SK': 'PROFILE'})
            if 'Item' in response:
                if request.is_json:
                    return jsonify({'error': 'Username already exists'}), 409
                return redirect(url_for('register') + '?error=Username%20already%20exists')
        except Exception as e:
            if request.is_json:
                return jsonify({'error': f'Database error: {str(e)}'}), 500
            return redirect(url_for('register') + '?error=' + str(e).replace(' ', '%20'))
        
        try:
            user_id = str(uuid.uuid4())
            table.put_item(
                Item={
                    'PK': f'USER#{username}',
                    'SK': 'PROFILE',
                    'user_id': user_id,
                    'username': username,
                    'email': email,
                    'password': hashlib.sha256(password.encode()).hexdigest(),
                    'full_name': full_name,
                    'role': 'client',
                    'created_at': datetime.now(timezone.utc).isoformat(),
                    'status': 'active'
                }
            )
            
            # Send welcome email
            if EMAIL_ENABLED:
                send_registration_email(email, full_name)
            
            if request.is_json:
                return jsonify({'success': True, 'message': 'Registration successful! Please log in.'}), 201
            return redirect(url_for('login'))
        except Exception as e:
            if request.is_json:
                return jsonify({'error': f'Registration failed: {str(e)}'}), 500
            return redirect(url_for('register') + '?error=' + str(e).replace(' ', '%20'))

@app.route('/login', methods=['GET', 'POST'])
def login():
    """User login route
    Scenario 1: Clients log in to access booking system
    """
    if request.method == 'GET':
        return render_template('login.html')
    
    if request.method == 'POST':
        # Support both JSON and form-data submissions
        if request.is_json:
            username = request.get_json().get('username', '').strip()
            password = request.get_json().get('password', '')
        else:
            username = request.form.get('username', '').strip()
            password = request.form.get('password', '')
        
        if not username or not password:
            error_msg = 'Username and password are required'
            if request.is_json:
                return jsonify({'error': error_msg}), 400
            return redirect(url_for('login') + '?error=' + error_msg.replace(' ', '%20'))
        
        # Demo mode login
        if DEMO_MODE:
            if username not in demo_users:
                error_msg = 'Invalid username or password'
                if request.is_json:
                    return jsonify({'error': error_msg}), 401
                return redirect(url_for('login') + '?error=' + error_msg.replace(' ', '%20'))
            
            user = demo_users[username]
            if user['password'] != hashlib.sha256(password.encode()).hexdigest():
                error_msg = 'Invalid username or password'
                if request.is_json:
                    return jsonify({'error': error_msg}), 401
                return redirect(url_for('login') + '?error=' + error_msg.replace(' ', '%20'))
            
            # Set session
            session['user_id'] = user['user_id']
            session['username'] = username
            session['full_name'] = user['full_name']
            session['role'] = user.get('role', 'client')
            session['email'] = user.get('email', '')
            
            if request.is_json:
                return jsonify({'success': True, 'message': 'Login successful!', 'redirect': '/dashboard'}), 200
            return redirect(url_for('dashboard'))
        
        # DynamoDB mode
        table = get_table()
        
        try:
            response = table.get_item(
                Key={'PK': f'USER#{username}', 'SK': 'PROFILE'}
            )
            
            if 'Item' not in response:
                error_msg = 'Invalid username or password'
                if request.is_json:
                    return jsonify({'error': error_msg}), 401
                return redirect(url_for('login') + '?error=' + error_msg.replace(' ', '%20'))
            
            user = response['Item']
            if user['password'] != hashlib.sha256(password.encode()).hexdigest():
                error_msg = 'Invalid username or password'
                if request.is_json:
                    return jsonify({'error': error_msg}), 401
                return redirect(url_for('login') + '?error=' + error_msg.replace(' ', '%20'))
            
            # Set session
            session['user_id'] = user['user_id']
            session['username'] = username
            session['full_name'] = user['full_name']
            session['role'] = user.get('role', 'client')
            session['email'] = user.get('email', '')
            
            if request.is_json:
                return jsonify({'success': True, 'message': 'Login successful!', 'redirect': '/dashboard'}), 200
            return redirect(url_for('dashboard'))
        except Exception as e:
            error_msg = f'Login failed: {str(e)}'
            if request.is_json:
                return jsonify({'error': error_msg}), 500
            return redirect(url_for('login') + '?error=' + error_msg.replace(' ', '%20'))

@app.route('/logout')
def logout():
    """User logout"""
    session.clear()
    return redirect(url_for('index'))

# ==================== PHASE 2: BOOKING SYSTEM ====================

@app.route('/dashboard')
@login_required
def dashboard():
    """
    Scenario 3: Easy Access to Photography Services
    Client dashboard to view and filter photographers
    """
    return render_template('dashboard.html')

@app.route('/photographer-profile/<photographer_id>')
def view_photographer_profile(photographer_id):
    """
    Display photographer profile page with gallery
    Non-login required - photographers are publicly viewable
    """
    return render_template('photographer_profile.html')

@app.route('/photographers')
def photographers():
    """
    Scenario 3: Easy Access to Photography Services
    Fetch photographers by event type with real-time availability and advanced filters
    """
    event_type = request.args.get('event_type', '').upper()
    search_query = request.args.get('search', '').lower()
    min_rating = request.args.get('min_rating', type=float)
    min_price = request.args.get('min_price', type=float)
    max_price = request.args.get('max_price', type=float)
    availability_only = request.args.get('availability_only', 'false').lower() == 'true'
    sort_by = request.args.get('sort_by', 'rating')  # rating, price_asc, price_desc
    
    # Demo mode
    if DEMO_MODE:
        photographers_list = list(demo_photographers.values())
        
        # Filter by event type if specified
        if event_type:
            photographers_list = [
                p for p in photographers_list 
                if event_type in p.get('specializations', [])
            ]
        
        # Filter by search query
        if search_query:
            photographers_list = [
                p for p in photographers_list
                if search_query in p.get('name', '').lower() or 
                   search_query in p.get('bio', '').lower() or
                   search_query in p.get('location', '').lower()
            ]
        
        # Filter by minimum rating
        if min_rating is not None:
            photographers_list = [
                p for p in photographers_list
                if p.get('rating', 0) >= min_rating
            ]
        
        # Filter by price range
        if min_price is not None:
            photographers_list = [
                p for p in photographers_list
                if p.get('hourly_rate', 0) >= min_price
            ]
        
        if max_price is not None:
            photographers_list = [
                p for p in photographers_list
                if p.get('hourly_rate', 999999) <= max_price
            ]
        
        # Filter by availability
        if availability_only:
            photographers_list = [
                p for p in photographers_list
                if p.get('availability', False)
            ]
        
        # Sort results
        if sort_by == 'price_asc':
            photographers_list.sort(key=lambda p: p.get('hourly_rate', 0))
        elif sort_by == 'price_desc':
            photographers_list.sort(key=lambda p: p.get('hourly_rate', 0), reverse=True)
        else:  # sort_by == 'rating'
            photographers_list.sort(key=lambda p: p.get('rating', 0), reverse=True)
        
        return jsonify({'photographers': photographers_list}), 200
    
    # DynamoDB mode
    table = get_table()
    
    try:
        response = table.query(
            KeyConditionExpression='PK = :pk',
            ExpressionAttributeValues={
                ':pk': 'PHOTOGRAPHER'
            }
        )
        
        photographers_list = response.get('Items', [])
        
        # Filter by event type if specified
        if event_type:
            photographers_list = [
                p for p in photographers_list 
                if event_type in p.get('specializations', [])
            ]
        
        # Filter by search query
        if search_query:
            photographers_list = [
                p for p in photographers_list
                if search_query in p.get('name', '').lower() or 
                   search_query in p.get('bio', '').lower()
            ]
        
        # Filter by minimum rating
        if min_rating is not None:
            photographers_list = [
                p for p in photographers_list
                if p.get('rating', 0) >= min_rating
            ]
        
        # Filter by price range
        if min_price is not None:
            photographers_list = [
                p for p in photographers_list
                if p.get('hourly_rate', 0) >= min_price
            ]
        
        if max_price is not None:
            photographers_list = [
                p for p in photographers_list
                if p.get('hourly_rate', 999999) <= max_price
            ]
        
        # Filter by availability
        if availability_only:
            photographers_list = [
                p for p in photographers_list
                if p.get('availability', False)
            ]
        
        # Sort results
        if sort_by == 'price_asc':
            photographers_list.sort(key=lambda p: p.get('hourly_rate', 0))
        elif sort_by == 'price_desc':
            photographers_list.sort(key=lambda p: p.get('hourly_rate', 0), reverse=True)
        else:  # sort_by == 'rating'
            photographers_list.sort(key=lambda p: p.get('rating', 0), reverse=True)
        
        return jsonify({'photographers': photographers_list}), 200
    except Exception as e:
        return jsonify({'error': f'Failed to fetch photographers: {str(e)}'}), 500

@app.route('/photographer/<photographer_id>')
def photographer_detail(photographer_id):
    """Get detailed photographer profile"""
    # Demo mode
    if DEMO_MODE:
        if photographer_id not in demo_photographers:
            return jsonify({'error': 'Photographer not found'}), 404
        
        photographer = demo_photographers[photographer_id].copy()
        
        # Get reviews for this photographer
        reviews = [
            r for r in demo_reviews.values()
            if r.get('photographer_id') == photographer_id
        ]
        
        photographer['reviews'] = reviews
        return jsonify(photographer), 200
    
    # DynamoDB mode
    table = get_table()
    
    try:
        # Get photographer profile
        response = table.get_item(
            Key={'PK': f'PHOTOGRAPHER#{photographer_id}', 'SK': 'PROFILE'}
        )
        
        if 'Item' not in response:
            return jsonify({'error': 'Photographer not found'}), 404
        
        photographer = response['Item']
        
        # Get reviews
        reviews_response = table.query(
            KeyConditionExpression='PK = :pk',
            ExpressionAttributeValues={
                ':pk': f'PHOTOGRAPHER#{photographer_id}#REVIEWS'
            }
        )
        
        photographer['reviews'] = reviews_response.get('Items', [])
        return jsonify(photographer), 200
    except Exception as e:
        return jsonify({'error': f'Failed to fetch photographer: {str(e)}'}), 500

@app.route('/photographer/<photographer_id>/reviews', methods=['GET'])
def get_photographer_reviews(photographer_id):
    """Get all reviews for a photographer"""
    # Demo mode
    if DEMO_MODE:
        reviews = [
            r for r in demo_reviews.values()
            if r.get('photographer_id') == photographer_id
        ]
        
        # Calculate average rating
        if reviews:
            avg_rating = sum(r.get('rating', 0) for r in reviews) / len(reviews)
        else:
            avg_rating = 0
        
        return jsonify({
            'photographer_id': photographer_id,
            'reviews': reviews,
            'average_rating': round(avg_rating, 1),
            'review_count': len(reviews)
        }), 200
    
    # DynamoDB mode
    table = get_table()
    
    try:
        response = table.query(
            KeyConditionExpression='PK = :pk',
            ExpressionAttributeValues={
                ':pk': f'PHOTOGRAPHER#{photographer_id}#REVIEWS'
            }
        )
        
        reviews = response.get('Items', [])
        
        if reviews:
            avg_rating = sum(r.get('rating', 0) for r in reviews) / len(reviews)
        else:
            avg_rating = 0
        
        return jsonify({
            'photographer_id': photographer_id,
            'reviews': reviews,
            'average_rating': round(avg_rating, 1),
            'review_count': len(reviews)
        }), 200
    except Exception as e:
        return jsonify({'error': f'Failed to fetch reviews: {str(e)}'}), 500

@app.route('/photographer/<photographer_id>/review', methods=['POST'])
@login_required
def submit_review(photographer_id):
    """Submit a review for a photographer"""
    try:
        data = request.get_json()
        rating = data.get('rating')
        comment = data.get('comment', '').strip()
        
        # Validation
        if not rating or rating < 1 or rating > 5:
            return jsonify({'error': 'Rating must be between 1 and 5'}), 400
        
        if not comment or len(comment) < 10:
            return jsonify({'error': 'Review must be at least 10 characters'}), 400
        
        # Demo mode
        if DEMO_MODE:
            if photographer_id not in demo_photographers:
                return jsonify({'error': 'Photographer not found'}), 404
            
            review_id = str(uuid.uuid4())
            review = {
                'review_id': review_id,
                'photographer_id': photographer_id,
                'client_id': session['user_id'],
                'client_name': session.get('full_name', 'Anonymous'),
                'rating': rating,
                'comment': comment,
                'created_at': datetime.now(timezone.utc).isoformat()
            }
            
            demo_reviews[review_id] = review
            
            # Update photographer rating
            reviews = [r for r in demo_reviews.values() if r.get('photographer_id') == photographer_id]
            if reviews:
                avg_rating = sum(r.get('rating', 0) for r in reviews) / len(reviews)
                demo_photographers[photographer_id]['rating'] = round(avg_rating, 1)
                demo_photographers[photographer_id]['review_count'] = len(reviews)
            
            return jsonify({
                'success': True,
                'message': 'Review submitted successfully!',
                'review': review
            }), 201
        
        # DynamoDB mode
        table = get_table()
        
        # Verify photographer exists
        response = table.get_item(
            Key={'PK': f'PHOTOGRAPHER#{photographer_id}', 'SK': 'PROFILE'}
        )
        
        if 'Item' not in response:
            return jsonify({'error': 'Photographer not found'}), 404
        
        review_id = str(uuid.uuid4())
        
        table.put_item(
            Item={
                'PK': f'PHOTOGRAPHER#{photographer_id}#REVIEWS',
                'SK': f'REVIEW#{review_id}',
                'review_id': review_id,
                'photographer_id': photographer_id,
                'client_id': session['user_id'],
                'client_name': session.get('full_name', 'Anonymous'),
                'rating': rating,
                'comment': comment,
                'created_at': datetime.now(timezone.utc).isoformat()
            }
        )
        
        # Update photographer average rating
        reviews_response = table.query(
            KeyConditionExpression='PK = :pk',
            ExpressionAttributeValues={
                ':pk': f'PHOTOGRAPHER#{photographer_id}#REVIEWS'
            }
        )
        
        reviews = reviews_response.get('Items', [])
        if reviews:
            avg_rating = sum(r.get('rating', 0) for r in reviews) / len(reviews)
            table.update_item(
                Key={'PK': f'PHOTOGRAPHER#{photographer_id}', 'SK': 'PROFILE'},
                UpdateExpression='SET rating = :rating, review_count = :count',
                ExpressionAttributeValues={
                    ':rating': round(avg_rating, 1),
                    ':count': len(reviews)
                }
            )
        
        return jsonify({
            'success': True,
            'message': 'Review submitted successfully!',
            'review_id': review_id
        }), 201
    except Exception as e:
        return jsonify({'error': f'Failed to submit review: {str(e)}'}), 500

@app.route('/book', methods=['POST'])
@login_required
def book():
    """
    Scenario 1 & 2: Booking Engine
    Create booking request and store in centralized DynamoDB
    """
    try:
        data = request.get_json()
        if not data:
            return jsonify({'error': 'Invalid JSON data'}), 400
        
        photographer_id = data.get('photographer_id', '').strip()
        event_date = data.get('event_date', '').strip()
        event_type = data.get('event_type', '').strip()
        notes = data.get('notes', '')
        
        # Validation
        if not photographer_id:
            return jsonify({'error': 'Photographer ID is required'}), 400
        if not event_date:
            return jsonify({'error': 'Event date is required'}), 400
        if not event_type:
            return jsonify({'error': 'Event type is required'}), 400
        
        # Check session
        if 'user_id' not in session:
            return jsonify({'error': 'Session expired. Please log in again.'}), 401
        
        # Demo mode
        if DEMO_MODE:
            booking_id = str(uuid.uuid4())
            demo_bookings[booking_id] = {
                'PK': f'BOOKING#{booking_id}',
                'SK': f'CLIENT#{session["user_id"]}',
                'booking_id': booking_id,
                'client_id': session['user_id'],
                'client_email': session.get('email', ''),
                'client_name': session.get('full_name', ''),
                'photographer_id': photographer_id,
                'event_date': event_date,
                'event_type': event_type,
                'notes': notes,
                'status': 'Pending',
                'created_at': datetime.now(timezone.utc).isoformat(),
                'updated_at': datetime.now(timezone.utc).isoformat()
            }
            
            # Send booking confirmation email
            if EMAIL_ENABLED:
                photographer_name = demo_photographers.get(photographer_id, {}).get('name', 'Photographer')
                send_booking_confirmation(
                    session.get('email', ''),
                    session.get('full_name', ''),
                    photographer_name,
                    event_date,
                    booking_id,
                    event_type
                )
            
            return jsonify({
                'success': True,
                'message': 'Booking request submitted successfully!',
                'booking_id': booking_id
            }), 201
        
        # DynamoDB mode
        table = get_table()
        
        booking_id = f'BOOKING#{str(uuid.uuid4())}'
        
        table.put_item(
            Item={
                'PK': booking_id,
                'SK': f'CLIENT#{session["user_id"]}',
                'booking_id': booking_id,
                'client_id': session['user_id'],
                'client_email': session.get('email', ''),
                'photographer_id': photographer_id,
                'event_date': event_date,
                'event_type': event_type,
                'notes': notes,
                'status': 'Pending',
                'created_at': datetime.now(timezone.utc).isoformat(),
                'updated_at': datetime.now(timezone.utc).isoformat()
            }
        )
        
        # Send booking confirmation email
        if EMAIL_ENABLED:
            # Fetch photographer info
            photo_response = table.get_item(
                Key={'PK': f'PHOTOGRAPHER#{photographer_id}', 'SK': 'PROFILE'}
            )
            photographer_name = photo_response.get('Item', {}).get('name', 'Photographer') if 'Item' in photo_response else 'Photographer'
            
            send_booking_confirmation(
                session.get('email', ''),
                session.get('full_name', ''),
                photographer_name,
                event_date,
                booking_id,
                event_type
            )
        
        return jsonify({
            'success': True,
            'message': 'Booking request submitted successfully!',
            'booking_id': booking_id
        }), 201
        
    except Exception as e:
        return jsonify({'error': f'Booking failed: {str(e)}'}), 500

@app.route('/my-bookings')
@login_required
def my_bookings():
    """Display user's bookings page"""
    user_id = session['user_id']
    
    # Check if this is an AJAX request
    if request.headers.get('X-Requested-With') == 'XMLHttpRequest' or request.accept_mimetypes.accept_json:
        # Demo mode
        if DEMO_MODE:
            bookings = [b for b in demo_bookings.values() if b.get('client_id') == user_id]
            return jsonify({'bookings': bookings}), 200
        
        # DynamoDB mode
        table = get_table()
        try:
            response = table.query(
                IndexName='GSI1',
                KeyConditionExpression='client_id = :client_id',
                ExpressionAttributeValues={':client_id': user_id}
            )
            bookings = response.get('Items', [])
            return jsonify({'bookings': bookings}), 200
        except Exception as e:
            try:
                response = table.scan()
                bookings = [item for item in response.get('Items', []) if item.get('client_id') == user_id]
                return jsonify({'bookings': bookings}), 200
            except Exception as e2:
                return jsonify({'error': f'Failed to fetch bookings: {str(e2)}'}), 500
    
    # Regular page request - render template
    return render_template('my_bookings.html')

@app.route('/booking-confirmation/<booking_id>')
def booking_confirmation(booking_id):
    """Display booking confirmation page"""
    # Demo mode - get booking from demo storage
    if DEMO_MODE:
        booking = demo_bookings.get(booking_id)
        if not booking:
            return render_template('booking_confirmation.html', booking_id=booking_id, photographer_name='Photographer', event_date='TBD')
        photographer_name = demo_photographers.get(booking.get('photographer_id'), {}).get('name', 'Photographer')
        return render_template('booking_confirmation.html', 
                             booking_id=booking_id,
                             photographer_name=photographer_name,
                             event_date=booking.get('event_date'),
                             event_type=booking.get('event_type'),
                             notes=booking.get('notes'))
    
    # DynamoDB mode
    try:
        table = get_table()
        response = table.get_item(Key={'PK': f'BOOKING#{booking_id}', 'SK': f'METADATA'})
        booking = response.get('Item')
        if booking:
            photographer_id = booking.get('photographer_id')
            photographer_response = table.get_item(Key={'PK': f'PHOTOGRAPHER#{photographer_id}', 'SK': 'PROFILE'})
            photographer_name = photographer_response.get('Item', {}).get('name', 'Photographer') if 'Item' in photographer_response else 'Photographer'
            return render_template('booking_confirmation.html',
                                 booking_id=booking_id,
                                 photographer_name=photographer_name,
                                 event_date=booking.get('event_date'),
                                 event_type=booking.get('event_type'),
                                 notes=booking.get('notes'))
    except:
        pass
    
    return render_template('booking_confirmation.html', booking_id=booking_id, photographer_name='Photographer', event_date='TBD')

# ==================== PHASE 2B: PAYMENT PROCESSING ====================

@app.route('/api/payment-intent', methods=['POST'])
@login_required
def create_payment_intent():
    """Create a Stripe payment intent for booking"""
    try:
        data = request.get_json()
        booking_id = data.get('booking_id')
        amount = data.get('amount')  # Amount in dollars
        
        if not booking_id or not amount:
            return jsonify({'error': 'Missing required fields'}), 400
        
        # Convert dollars to cents for Stripe
        amount_cents = int(amount * 100)
        
        # Create payment intent
        intent = stripe.PaymentIntent.create(
            amount=amount_cents,
            currency='usd',
            metadata={
                'booking_id': booking_id,
                'user_id': session['user_id']
            },
            description=f'Booking payment for {session.get("full_name", "Client")}'
        )
        
        return jsonify({
            'clientSecret': intent['client_secret'],
            'paymentIntentId': intent['id']
        }), 200
    except stripe.error.CardError as e:
        return jsonify({'error': f'Payment error: {e.user_message}'}), 400
    except stripe.error.RateLimitError:
        return jsonify({'error': 'Rate limit error'}), 429
    except stripe.error.AuthenticationError:
        return jsonify({'error': 'Authentication error'}), 401
    except stripe.error.APIConnectionError:
        return jsonify({'error': 'Network error'}), 500
    except stripe.error.StripeError as e:
        return jsonify({'error': f'Stripe error: {str(e)}'}), 500
    except Exception as e:
        return jsonify({'error': f'Payment processing failed: {str(e)}'}), 500

@app.route('/api/payment-status/<payment_intent_id>', methods=['GET'])
@login_required
def get_payment_status(payment_intent_id):
    """Check payment status"""
    try:
        intent = stripe.PaymentIntent.retrieve(payment_intent_id)
        
        return jsonify({
            'status': intent['status'],
            'paymentIntentId': intent['id'],
            'metadata': intent.get('metadata', {})
        }), 200
    except stripe.error.InvalidRequestError:
        return jsonify({'error': 'Payment intent not found'}), 404
    except Exception as e:
        return jsonify({'error': f'Failed to retrieve payment status: {str(e)}'}), 500

@app.route('/api/calculate-booking-cost', methods=['POST'])
def calculate_booking_cost():
    """Calculate total cost for a booking based on photographer and duration"""
    try:
        data = request.get_json()
        photographer_id = data.get('photographer_id')
        hours = data.get('hours', 1)
        
        # Find photographer
        if DEMO_MODE:
            if photographer_id not in demo_photographers:
                return jsonify({'error': 'Photographer not found'}), 404
            photographer = demo_photographers[photographer_id]
        else:
            table = get_table()
            response = table.get_item(
                Key={'PK': f'PHOTOGRAPHER#{photographer_id}', 'SK': 'PROFILE'}
            )
            if 'Item' not in response:
                return jsonify({'error': 'Photographer not found'}), 404
            photographer = response['Item']
        
        hourly_rate = photographer.get('hourly_rate', 0)
        subtotal = hourly_rate * hours
        
        # Calculate taxes and service fee (example: 15% service fee, 10% tax)
        service_fee = subtotal * 0.15
        tax = (subtotal + service_fee) * 0.10
        total = subtotal + service_fee + tax
        
        return jsonify({
            'photographer_id': photographer_id,
            'photographer_name': photographer.get('name', ''),
            'hourly_rate': hourly_rate,
            'hours': hours,
            'subtotal': round(subtotal, 2),
            'service_fee': round(service_fee, 2),
            'tax': round(tax, 2),
            'total': round(total, 2)
        }), 200
    except Exception as e:
        return jsonify({'error': f'Failed to calculate cost: {str(e)}'}), 500

@app.route('/config-stripe', methods=['GET'])
def config_stripe():
    """Get Stripe public key for frontend"""
    return jsonify({
        'pk': STRIPE_PUBLISHABLE_KEY,
        'enabled': STRIPE_ENABLED
    }), 200

# ==================== PHASE 3: ADMIN MANAGEMENT ====================

@app.route('/admin')
@admin_required
def admin_dashboard():
    """
    Scenario 2: Centralized Booking Management
    Admin view to manage all bookings from single source of truth
    """
    return render_template('admin.html')

@app.route('/admin/bookings')
@admin_required
def admin_bookings():
    """Get all bookings for admin dashboard"""
    # Demo mode
    if DEMO_MODE:
        bookings = list(demo_bookings.values())
        return jsonify({'bookings': bookings}), 200
    
    # DynamoDB mode
    table = get_table()
    
    try:
        response = table.scan(
            FilterExpression='begins_with(PK, :prefix)',
            ExpressionAttributeValues={
                ':prefix': 'BOOKING#'
            }
        )
        
        bookings = response.get('Items', [])
        return jsonify({'bookings': bookings}), 200
    except Exception as e:
        return jsonify({'error': f'Failed to fetch bookings: {str(e)}'}), 500

@app.route('/admin/bookings/<booking_id>', methods=['PUT'])
@admin_required
def update_booking(booking_id):
    """Update booking status"""
    data = request.get_json()
    new_status = data.get('status')
    
    if new_status not in ['Pending', 'Confirmed', 'Cancelled', 'Completed']:
        return jsonify({'error': 'Invalid status'}), 400
    
    # Demo mode
    if DEMO_MODE:
        if booking_id in demo_bookings:
            booking = demo_bookings[booking_id]
            demo_bookings[booking_id]['status'] = new_status
            demo_bookings[booking_id]['updated_at'] = datetime.now(timezone.utc).isoformat()
            
            # Send status update email
            if EMAIL_ENABLED:
                photographer_name = demo_photographers.get(booking['photographer_id'], {}).get('name', 'Photographer')
                send_booking_status_update(
                    booking['client_email'],
                    booking['client_name'],
                    photographer_name,
                    new_status,
                    booking_id
                )
            
            return jsonify({'success': True, 'message': 'Booking updated'}), 200
        else:
            return jsonify({'error': 'Booking not found'}), 404
    
    # DynamoDB mode
    table = get_table()
    
    try:
        response = table.query(
            KeyConditionExpression='PK = :pk',
            ExpressionAttributeValues={
                ':pk': f'BOOKING#{booking_id}'
            }
        )
        
        if not response['Items']:
            return jsonify({'error': 'Booking not found'}), 404
        
        booking = response['Items'][0]
        
        table.update_item(
            Key={'PK': booking['PK'], 'SK': booking['SK']},
            UpdateExpression='SET #status = :status, updated_at = :updated_at',
            ExpressionAttributeNames={'#status': 'status'},
            ExpressionAttributeValues={
                ':status': new_status,
                ':updated_at': datetime.now(timezone.utc).isoformat()
            }
        )
        
        # Send status update email
        if EMAIL_ENABLED:
            photo_response = table.get_item(
                Key={'PK': f'PHOTOGRAPHER#{booking.get("photographer_id")}', 'SK': 'PROFILE'}
            )
            photographer_name = photo_response.get('Item', {}).get('name', 'Photographer') if 'Item' in photo_response else 'Photographer'
            
            send_booking_status_update(
                booking.get('client_email', ''),
                booking.get('client_name', ''),
                photographer_name,
                new_status,
                booking_id
            )
        
        return jsonify({'success': True, 'message': 'Booking updated'}), 200
    except Exception as e:
        return jsonify({'error': f'Update failed: {str(e)}'}), 500
# ==================== BOOKING CHECKOUT ====================

@app.route('/booking-checkout/<booking_id>', methods=['GET'])
def booking_checkout(booking_id):
    """Display booking checkout/payment page"""
    if 'user_id' not in session:
        return redirect(url_for('login'))
    
    try:
        if DEMO_MODE:
            # Find booking in demo_bookings
            booking = None
            for bid, b in demo_bookings.items():
                if bid.startswith(booking_id) or booking_id == bid:
                    booking = b
                    booking['booking_id'] = bid
                    break
            
            # Render checkout page (data loaded via JavaScript from session)
            return render_template('booking_checkout.html'), 200
        else:
            # Query DynamoDB for booking
            table = get_table()
            
            response = table.get_item(Key={'PK': f'BOOKING#{booking_id}', 'SK': f'BOOKING#{booking_id}'})
            
            # Render checkout page (data loaded via JavaScript from session)
            return render_template('booking_checkout.html'), 200
    except Exception as e:
        print(f"Checkout error: {str(e)}")
        return render_template('booking_checkout.html'), 200

# ==================== ERROR HANDLERS ====================

@app.errorhandler(404)
def not_found(error):
    """Handle 404 errors"""
    return jsonify({'error': 'Route not found'}), 404

@app.errorhandler(500)
def internal_error(error):
    """Handle 500 errors"""
    return jsonify({'error': 'Internal server error'}), 500

if __name__ == '__main__':
    # For development only
    app.run(
        host='0.0.0.0',
        port=5000,
        debug=os.getenv('FLASK_ENV') == 'development'
    )
