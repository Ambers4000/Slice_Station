-- Slice Station Loyalty Database Schema (MySQL)

CREATE DATABASE IF NOT EXISTS slicestation_db;
USE slicestation_db;

-- 1. Customers Table
CREATE TABLE IF NOT EXISTS customers (
    customer_id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    mobile VARCHAR(15) NOT NULL UNIQUE,
    current_points INT NOT NULL DEFAULT 0,
    available_rewards INT NOT NULL DEFAULT 0,
    status VARCHAR(20) NOT NULL DEFAULT 'active',
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    INDEX idx_mobile (mobile)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- 2. Rewards Table
CREATE TABLE IF NOT EXISTS rewards (
    reward_id INT AUTO_INCREMENT PRIMARY KEY,
    reward_name VARCHAR(100) NOT NULL,
    points_required INT NOT NULL DEFAULT 500,
    reward_image VARCHAR(255) DEFAULT 'images/reward_pizza.png',
    status VARCHAR(20) DEFAULT 'active'
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- 3. Loyalty Rules Table
CREATE TABLE IF NOT EXISTS loyalty_rules (
    id INT AUTO_INCREMENT PRIMARY KEY,
    minimum_purchase DECIMAL(10,2) NOT NULL DEFAULT 300.00,
    points_per_purchase INT NOT NULL DEFAULT 100,
    reward_threshold INT NOT NULL DEFAULT 500,
    reward_name VARCHAR(100) NOT NULL DEFAULT 'Free Regular Pizza',
    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- 4. Admins Table
CREATE TABLE IF NOT EXISTS admins (
    admin_id INT AUTO_INCREMENT PRIMARY KEY,
    username VARCHAR(50) NOT NULL UNIQUE,
    password_hash VARCHAR(255) NOT NULL,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- Seed Initial Loyalty Rule (if table empty)
INSERT INTO loyalty_rules (minimum_purchase, points_per_purchase, reward_threshold, reward_name)
SELECT 300.00, 100, 500, 'Free Regular Pizza'
WHERE NOT EXISTS (SELECT 1 FROM loyalty_rules);

-- Seed Initial Default Admin (username: admin, password_hash generated for 'admin123')
INSERT INTO admins (username, password_hash)
SELECT 'admin', 'scrypt:32768:8:1$xN8MvP6k8X7$0d52b1b369fa033cae2ec470a1a09dca5c2e3dd74e8cfc2fdf46db1d0ffc40211d2bc0aa6df972dbbbfb1dfa5ea5efeb28532454b5dfd4f686c5fb1e98d96b99'
WHERE NOT EXISTS (SELECT 1 FROM admins WHERE username = 'admin');
