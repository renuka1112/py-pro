"""
Initialize DynamoDB with sample data for CaptureMoments platform
Run this script once to populate the database with photographers and demo user
"""

import boto3
from botocore.exceptions import ClientError
import os
from dotenv import load_dotenv
import hashlib
import uuid
from datetime import datetime, timezone

# Load environment variables
load_dotenv()

# Initialize DynamoDB
dynamodb = boto3.resource(
    'dynamodb',
    region_name=os.getenv('AWS_REGION', 'us-east-1')
)

table_name = os.getenv('DYNAMODB_TABLE_NAME', 'CaptureMoments_Data')
table = dynamodb.Table(table_name)

def hash_password(password):
    """Hash password using SHA-256"""
    return hashlib.sha256(password.encode()).hexdigest()

def init_photographers():
    """Initialize sample photographers in the database"""
    photographers = [
        {
            'PK': 'PHOTOGRAPHER',
            'SK': 'PHOTO#photographer-001',
            'id': 'PHOTO001',
            'name': 'Sarah Johnson',
            'bio': 'Award-winning wedding photographer with 10+ years experience',
            'specializations': ['WEDDING', 'PORTRAIT'],
            'hourRate': 150,
            'rating': 4.9,
            'email': 'sarah@capturemoments.local',
            'phone': '555-0101',
            'availability': True,
            'status': 'active',
            'created_at': datetime.now(timezone.utc).isoformat()
        },
        {
            'PK': 'PHOTOGRAPHER',
            'SK': 'PHOTO#photographer-002',
            'id': 'PHOTO002',
            'name': 'Michael Chen',
            'bio': 'Professional corporate event photographer specializing in business events',
            'specializations': ['CORPORATE', 'EVENT'],
            'hourRate': 120,
            'rating': 4.7,
            'email': 'michael@capturemoments.local',
            'phone': '555-0102',
            'availability': True,
            'status': 'active',
            'created_at': datetime.now(timezone.utc).isoformat()
        },
        {
            'PK': 'PHOTOGRAPHER',
            'SK': 'PHOTO#photographer-003',
            'id': 'PHOTO003',
            'name': 'Emma Williams',
            'bio': 'Creative portrait and commercial photographer with stunning visual style',
            'specializations': ['PORTRAIT', 'COMMERCIAL'],
            'hourRate': 130,
            'rating': 4.8,
            'email': 'emma@capturemoments.local',
            'phone': '555-0103',
            'availability': True,
            'status': 'active',
            'created_at': datetime.now(timezone.utc).isoformat()
        },
        {
            'PK': 'PHOTOGRAPHER',
            'SK': 'PHOTO#photographer-004',
            'id': 'PHOTO004',
            'name': 'David Rodriguez',
            'bio': 'Experienced wedding and event specialist with artistic approach',
            'specializations': ['WEDDING', 'EVENT'],
            'hourRate': 140,
            'rating': 4.6,
            'email': 'david@capturemoments.local',
            'phone': '555-0104',
            'availability': True,
            'status': 'active',
            'created_at': datetime.now(timezone.utc).isoformat()
        },
        {
            'PK': 'PHOTOGRAPHER',
            'SK': 'PHOTO#photographer-005',
            'id': 'PHOTO005',
            'name': 'Jessica Martinez',
            'bio': 'Specialized in commercial and product photography with technical expertise',
            'specializations': ['COMMERCIAL', 'CORPORATE'],
            'hourRate': 125,
            'rating': 4.8,
            'email': 'jessica@capturemoments.local',
            'phone': '555-0105',
            'availability': True,
            'status': 'active',
            'created_at': datetime.now(timezone.utc).isoformat()
        }
    ]
    
    print("📸 Initializing photographers...")
    with table.batch_writer(batch_size=25) as batch:
        for photographer in photographers:
            batch.put_item(Item=photographer)
            print(f"  ✓ Added: {photographer['name']}")
    
    print(f"✓ Successfully added {len(photographers)} photographers\n")

def init_demo_user():
    """Initialize demo user account for testing"""
    demo_user = {
        'PK': 'USER#demo',
        'SK': 'PROFILE',
        'user_id': str(uuid.uuid4()),
        'username': 'demo',
        'email': 'demo@capturemoments.local',
        'full_name': 'Demo User',
        'password': hash_password('demo123'),  # Password: demo123
        'role': 'client',
        'status': 'active',
        'created_at': datetime.now(timezone.utc).isoformat()
    }
    
    print("👤 Initializing demo user...")
    try:
        table.put_item(Item=demo_user)
        print(f"✓ Demo user created")
        print(f"  Username: demo")
        print(f"  Password: demo123\n")
    except ClientError as e:
        print(f"✗ Error creating demo user: {e}\n")

def init_admin_user():
    """Initialize admin user account"""
    admin_user = {
        'PK': 'USER#admin',
        'SK': 'PROFILE',
        'user_id': str(uuid.uuid4()),
        'username': 'admin',
        'email': 'admin@capturemoments.local',
        'full_name': 'Admin User',
        'password': hash_password('admin123'),  # Password: admin123
        'role': 'admin',
        'status': 'active',
        'created_at': datetime.now(timezone.utc).isoformat()
    }
    
    print("🔐 Initializing admin user...")
    try:
        table.put_item(Item=admin_user)
        print(f"✓ Admin user created")
        print(f"  Username: admin")
        print(f"  Password: admin123\n")
    except ClientError as e:
        print(f"✗ Error creating admin user: {e}\n")

def verify_table_exists():
    """Verify DynamoDB table exists"""
    try:
        response = table.table_status
        if response == 'ACTIVE':
            print(f"✓ Table '{table_name}' is ACTIVE\n")
            return True
        else:
            print(f"⚠ Table status: {response}")
            return False
    except ClientError as e:
        print(f"✗ Error accessing table: {e}")
        print(f"  Please create the table '{table_name}' first\n")
        return False

def main():
    """Main initialization function"""
    print("=" * 60)
    print("  CaptureMoments Platform - Database Initialization")
    print("=" * 60)
    print(f"\nTarget DynamoDB Table: {table_name}")
    print(f"AWS Region: {os.getenv('AWS_REGION', 'us-east-1')}\n")
    
    # Verify table exists
    if not verify_table_exists():
        print("❌ Initialization failed. Please create the DynamoDB table first.")
        return
    
    # Initialize data
    init_photographers()
    init_demo_user()
    init_admin_user()
    
    print("=" * 60)
    print("✓ Database initialization complete!")
    print("=" * 60)
    print("\nYou can now:")
    print("1. Log in with demo credentials: demo / demo123")
    print("2. Log in as admin: admin / admin123")
    print("3. Access /admin for admin dashboard")
    print("4. Start booking photographers!\n")

if __name__ == '__main__':
    main()
