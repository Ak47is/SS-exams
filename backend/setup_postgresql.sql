-- PostgreSQL Setup Script for IELTS Platform
-- This script creates the database user and database for IELTS

-- Create the IELTS user
CREATE USER ielts_user WITH PASSWORD 'ielts_password_123';

-- Grant create database privilege
ALTER USER ielts_user CREATEDB;

-- Create the IELTS database
CREATE DATABASE ielts_db OWNER ielts_user;

-- Grant all privileges on the database
GRANT ALL PRIVILEGES ON DATABASE ielts_db TO ielts_user;

-- Connect to the database and grant schema privileges
\c ielts_db

-- Grant schema privileges
GRANT ALL PRIVILEGES ON SCHEMA public TO ielts_user;

-- Set default privileges for future tables
ALTER DEFAULT PRIVILEGES IN SCHEMA public GRANT ALL ON TABLES TO ielts_user;
ALTER DEFAULT PRIVILEGES IN SCHEMA public GRANT ALL ON SEQUENCES TO ielts_user;

-- Verify setup
SELECT 'Database setup complete!' as status;

