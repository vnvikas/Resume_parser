-- Create database for resume parser in XAMPP
-- Run this in phpMyAdmin or MySQL command line

-- Drop database if exists (optional - be careful!)
-- DROP DATABASE IF EXISTS resume_parser;

-- Create database with proper character set
CREATE DATABASE IF NOT EXISTS resume_parser 
CHARACTER SET utf8mb4 
COLLATE utf8mb4_unicode_ci;

-- Use the database
USE resume_parser;

-- Show confirmation
SELECT 'Database created successfully!' AS Message;
SELECT 'Database: resume_parser' AS Info;
SELECT 'Character Set: utf8mb4' AS Info;
SELECT 'Collation: utf8mb4_unicode_ci' AS Info;

-- Show all databases to confirm
SHOW DATABASES;