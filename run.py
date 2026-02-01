#!/usr/bin/env python3
"""
Cinema Metadata Pipeline - Production Runner
This script provides different ways to run the application
"""

import os
import sys
import argparse
from pathlib import Path

# Add the current directory to Python path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from app import app, db_manager


def run_development():
    """Run the application in development mode"""
    print("🚀 Starting Cinema Metadata Pipeline in development mode...")
    
    # Initialize database
    db_manager.init_database()
    
    # Set development environment
    os.environ['FLASK_ENV'] = 'development'
    os.environ['DEBUG'] = 'True'
    
    # Run with Flask development server
    app.run(host='0.0.0.0', port=5000, debug=True)


def run_production():
    """Run the application in production mode"""
    print("🚀 Starting Cinema Metadata Pipeline in production mode...")
    
    # Initialize database
    db_manager.init_database()
    
    # Set production environment
    os.environ['FLASK_ENV'] = 'production'
    os.environ['DEBUG'] = 'False'
    
    # Import gunicorn if available
    try:
        import gunicorn.app.wsgiapp as wsgi
        sys.argv = ['gunicorn', '--bind', '0.0.0.0:5000', '--workers', '4', 'app:app']
        wsgi.run()
    except ImportError:
        print("⚠️  Gunicorn not found. Install with: pip install gunicorn")
        print("   Falling back to Flask development server...")
        app.run(host='0.0.0.0', port=5000, debug=False)


def run_test():
    """Run the application in test mode"""
    print("🧪 Starting Cinema Metadata Pipeline in test mode...")
    
    # Set test environment
    os.environ['FLASK_ENV'] = 'testing'
    os.environ['DEBUG'] = 'True'
    os.environ['DATABASE_PATH'] = 'test_metadata.db'
    os.environ['UPLOAD_FOLDER'] = 'test_uploads'
    os.environ['SIDECAR_FOLDER'] = 'test_sidecars'
    os.environ['TEMP_FOLDER'] = 'test_temp'
    
    # Initialize database
    db_manager.init_database()
    
    # Run with Flask development server
    app.run(host='0.0.0.0', port=5001, debug=True)


def init_database():
    """Initialize the database"""
    print("🗄️  Initializing database...")
    
    if db_manager.init_database():
        print("✅ Database initialized successfully")
    else:
        print("❌ Failed to initialize database")
        sys.exit(1)


def check_health():
    """Check application health"""
    print("🏥 Checking application health...")
    
    # Check database connection
    if db_manager.test_connection():
        print("✅ Database connection: OK")
    else:
        print("❌ Database connection: FAILED")
        return False
    
    # Check required directories
    required_dirs = ['uploads', 'sidecars', 'temp', 'logs']
    for dir_name in required_dirs:
        dir_path = Path(dir_name)
        if dir_path.exists():
            print(f"✅ Directory {dir_name}: OK")
        else:
            print(f"❌ Directory {dir_name}: MISSING")
            try:
                dir_path.mkdir(parents=True, exist_ok=True)
                print(f"✅ Directory {dir_name}: CREATED")
            except Exception as e:
                print(f"❌ Directory {dir_name}: FAILED TO CREATE - {e}")
                return False
    
    print("✅ Application health check passed")
    return True


def main():
    """Main entry point"""
    parser = argparse.ArgumentParser(description='Cinema Metadata Pipeline')
    parser.add_argument('command', choices=['dev', 'prod', 'test', 'init-db', 'health'],
                       help='Command to run')
    parser.add_argument('--port', type=int, default=5000,
                       help='Port to run on (default: 5000)')
    parser.add_argument('--host', default='0.0.0.0',
                       help='Host to bind to (default: 0.0.0.0)')
    
    args = parser.parse_args()
    
    # Set port and host from command line
    if args.port != 5000:
        os.environ['PORT'] = str(args.port)
    if args.host != '0.0.0.0':
        os.environ['HOST'] = args.host
    
    if args.command == 'dev':
        run_development()
    elif args.command == 'prod':
        run_production()
    elif args.command == 'test':
        run_test()
    elif args.command == 'init-db':
        init_database()
    elif args.command == 'health':
        if check_health():
            sys.exit(0)
        else:
            sys.exit(1)


if __name__ == '__main__':
    main()
