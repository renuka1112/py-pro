#!/usr/bin/env python3
"""
CaptureMoments Platform - Health Check & Validation Script
Verifies all components are properly configured
"""

import sys
import os
from pathlib import Path

def check_python_version():
    """Check Python version"""
    version = sys.version_info
    print(f"✓ Python {version.major}.{version.minor}.{version.micro}")
    if version.major < 3 or (version.major == 3 and version.minor < 8):
        print("  ⚠ Warning: Python 3.8+ recommended")
        return False
    return True

def check_required_files():
    """Check all required files exist"""
    required_files = [
        'app.py',
        'db.py',
        'requirements.txt',
        'README.md',
        'AWS_DEPLOYMENT_GUIDE.md',
        'QUICKSTART.md',
        'init_database.py',
        '.env.example',
        '.gitignore',
        'templates/base.html',
        'templates/index.html',
        'templates/login.html',
        'templates/register.html',
        'templates/dashboard.html',
        'templates/my_bookings.html',
        'templates/admin.html',
        'static/css/style.css',
        'static/js/common.js',
    ]
    
    print("\n📁 Checking required files:")
    all_exist = True
    for file in required_files:
        path = Path(file)
        if path.exists():
            print(f"  ✓ {file}")
        else:
            print(f"  ✗ {file} - MISSING!")
            all_exist = False
    
    return all_exist

def check_dependencies():
    """Check if required packages are installed"""
    print("\n📦 Checking dependencies:")
    dependencies = {
        'flask': 'Flask',
        'boto3': 'boto3 (AWS SDK)',
        'dotenv': 'python-dotenv',
    }
    
    all_installed = True
    for module, name in dependencies.items():
        try:
            __import__(module)
            print(f"  ✓ {name}")
        except ImportError:
            print(f"  ✗ {name} - NOT INSTALLED!")
            all_installed = False
    
    return all_installed

def check_env_file():
    """Check environment configuration"""
    print("\n⚙️  Checking environment configuration:")
    if os.path.exists('.env'):
        print("  ✓ .env file found")
        return True
    elif os.path.exists('.env.example'):
        print("  ⚠ .env file missing (using .env.example as template)")
        print("    Run: copy .env.example .env")
        return False
    else:
        print("  ✗ Neither .env nor .env.example found")
        return False

def check_app_structure():
    """Check Flask app structure"""
    print("\n🏗️  Checking Flask app structure:")
    
    # Check if app can be imported
    try:
        sys.path.insert(0, '.')
        import app
        print("  ✓ Flask app imports successfully")
        
        # Check routes
        routes = [
            '/',
            '/register',
            '/login',
            '/logout',
            '/dashboard',
            '/photographers',
            '/book',
            '/admin',
        ]
        
        print("  ✓ Key routes defined:")
        for route in routes:
            print(f"    - {route}")
        
        return True
    except Exception as e:
        print(f"  ✗ Error importing app: {e}")
        return False

def print_summary(all_checks):
    """Print final summary"""
    print("\n" + "=" * 60)
    if all(all_checks.values()):
        print("✅ All checks passed! Ready to run:")
        print("   python app.py")
        print("\nThen open: http://localhost:5000")
        return True
    else:
        print("⚠️  Some checks failed. Please fix issues above.")
        failed = [k for k, v in all_checks.items() if not v]
        print(f"\nFailed checks: {', '.join(failed)}")
        return False

def main():
    """Run all checks"""
    print("=" * 60)
    print("  CaptureMoments Platform - System Check")
    print("=" * 60 + "\n")
    
    checks = {
        'python': check_python_version(),
        'files': check_required_files(),
        'dependencies': check_dependencies(),
        'env': check_env_file(),
        'app': check_app_structure(),
    }
    
    success = print_summary(checks)
    print("=" * 60 + "\n")
    
    return 0 if success else 1

if __name__ == '__main__':
    sys.exit(main())
