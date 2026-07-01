import pymysql
import sys

def test_connection():
    print("="*50)
    print("Testing MySQL Connection on Port 3037")
    print("="*50)
    print()
    
    # Test connection with port 3037
    try:
        conn = pymysql.connect(
            host='localhost',
            user='root',
            password='123456',
            database='resume_parser',
            port=3037  # Changed from 3306 to 3037
        )
        print("✅ Successfully connected to database on port 3037!")
        
        # Check database tables
        cursor = conn.cursor()
        cursor.execute("SHOW TABLES;")
        tables = cursor.fetchall()
        
        if tables:
            print(f"✅ Database has {len(tables)} tables:")
            for table in tables:
                print(f"   - {table[0]}")
        else:
            print("ℹ️  Database exists but has no tables yet")
            print("   Tables will be created when you run the Flask app")
        
        cursor.close()
        conn.close()
        
        print()
        print("="*50)
        print("✅ Connection successful! MySQL is ready on port 3037.")
        print("="*50)
        return True
        
    except pymysql.err.OperationalError as e:
        print(f"❌ Connection failed: {e}")
        print()
        print("Possible solutions:")
        print("1. Make sure MySQL is running in XAMPP on port 3037")
        print("2. Check if database 'resume_parser' exists")
        print("3. Verify username/password: root/123456")
        return False
    except Exception as e:
        print(f"❌ Unexpected error: {e}")
        return False

if __name__ == "__main__":
    test_connection()