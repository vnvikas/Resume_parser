from app import create_app, db
from app.models import Candidate, Skill, Education, Experience
from sqlalchemy import text
import os
import time

app = create_app()

@app.shell_context_processor
def make_shell_context():
    return {'db': db, 'Candidate': Candidate, 'Skill': Skill, 
            'Education': Education, 'Experience': Experience}

if __name__ == '__main__':
    with app.app_context():
        # Create uploads directory
        os.makedirs('uploads', exist_ok=True)
        
        # Try to connect to database with retry
        max_retries = 5
        retry_delay = 2
        
        for attempt in range(max_retries):
            try:
                print(f"Attempting to connect to MySQL on port 3037 (attempt {attempt + 1}/{max_retries})...")
                
                # Test connection
                db.session.execute(text("SELECT 1"))
                print("✅ Database connection successful!")
                
                # Create tables
                db.create_all()
                print("✅ Database tables created successfully!")
                
                # Set character set
                try:
                    db.session.execute(text("ALTER DATABASE resume_parser CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;"))
                    db.session.commit()
                    print("✅ Database character set configured!")
                except:
                    pass  # Database may already be configured
                
                break
                
            except Exception as e:
                print(f"❌ Connection attempt {attempt + 1} failed: {e}")
                if attempt < max_retries - 1:
                    print(f"Retrying in {retry_delay} seconds...")
                    time.sleep(retry_delay)
                else:
                    print("\n" + "="*50)
                    print("❌ Could not connect to MySQL after multiple attempts.")
                    print("Please check:")
                    print("1. MySQL is running in XAMPP on port 3037")
                    print("2. Database 'resume_parser' exists")
                    print("3. Username/password: root/123456")
                    print("="*50)
                    exit(1)
        
        print(f"\nConnected to: {app.config['SQLALCHEMY_DATABASE_URI']}")
    
    print("\n" + "="*50)
    print("🚀 Resume Parser is running!")
    print("📍 http://localhost:5000")
    print("="*50 + "\n")
    
    app.run(debug=True, host='0.0.0.0', port=5000)