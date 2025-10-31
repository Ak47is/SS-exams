"""
Set up PostgreSQL database and user for IELTS Platform
"""
import subprocess
import sys
import time

def run_psql_command(command, dbname="postgres", username="postgres", password=None):
    """Run a PostgreSQL command using psql"""
    args = ["psql", "-X", "-q", "-d", dbname, "-U", username, "-c", command]
    
    # Set PGPASSWORD environment variable if password is provided
    env = None
    if password:
        import os
        env = os.environ.copy()
        env["PGPASSWORD"] = password
    
    try:
        result = subprocess.run(
            args,
            capture_output=True,
            text=True,
            env=env
        )
        if result.returncode == 0:
            return True, result.stdout
        else:
            return False, result.stderr
    except Exception as e:
        return False, str(e)

def main():
    """Set up database and user"""
    print("Setting up PostgreSQL database for IELTS Platform")
    print("===============================================")
    
    # Configuration
    DB_NAME = "ielts_db"
    DB_USER = "ielts_user"
    DB_PASSWORD = "ielts_password_123"
    POSTGRES_PASSWORD = input("Enter PostgreSQL superuser (postgres) password: ")
    
    print("\n1. Creating database user...")
    success, output = run_psql_command(
        f"CREATE USER {DB_USER} WITH PASSWORD '{DB_PASSWORD}';",
        password=POSTGRES_PASSWORD
    )
    if not success and "already exists" not in output:
        print(f"✕ Failed to create user: {output}")
        return False
    print("✓ User created or already exists")
    
    print("\n2. Creating database...")
    success, output = run_psql_command(
        f"CREATE DATABASE {DB_NAME} OWNER {DB_USER};",
        password=POSTGRES_PASSWORD
    )
    if not success and "already exists" not in output:
        print(f"✕ Failed to create database: {output}")
        return False
    print("✓ Database created or already exists")
    
    print("\n3. Granting privileges...")
    success, output = run_psql_command(
        f"GRANT ALL PRIVILEGES ON DATABASE {DB_NAME} TO {DB_USER};",
        password=POSTGRES_PASSWORD
    )
    if not success:
        print(f"✕ Failed to grant privileges: {output}")
        return False
    print("✓ Privileges granted")
    
    print("\n4. Testing connection...")
    success, output = run_psql_command(
        "SELECT version();",
        dbname=DB_NAME,
        username=DB_USER,
        password=DB_PASSWORD
    )
    if not success:
        print(f"✕ Connection test failed: {output}")
        return False
    print("✓ Connection test successful")
    print(f"✓ Connected to: {output.strip()}")
    
    print("\nSetup completed successfully!")
    return True

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)