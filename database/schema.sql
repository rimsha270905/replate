-- RePlate Database Schema
-- Run this file to set up the database manually (alternative to auto-init)

CREATE DATABASE IF NOT EXISTS replate_db;
USE replate_db;

-- Users: both customers and restaurants
CREATE TABLE IF NOT EXISTS users (
    id            INT AUTO_INCREMENT PRIMARY KEY,
    name          VARCHAR(120)  NOT NULL,
    email         VARCHAR(120)  UNIQUE NOT NULL,
    phone         VARCHAR(20),
    password_hash VARCHAR(255)  NOT NULL,
    role          ENUM('customer', 'restaurant') NOT NULL DEFAULT 'customer',
    created_at    TIMESTAMP     DEFAULT CURRENT_TIMESTAMP
);

-- Food listings posted by restaurants
CREATE TABLE IF NOT EXISTS food_listings (
    id             INT AUTO_INCREMENT PRIMARY KEY,
    restaurant_id  INT            NOT NULL,
    food_name      VARCHAR(150)   NOT NULL,
    original_price DECIMAL(10,2),
    discount_price DECIMAL(10,2)  DEFAULT 0,
    quantity       INT            NOT NULL DEFAULT 1,
    pickup_time    VARCHAR(20)    NOT NULL,
    location       VARCHAR(200)   NOT NULL,
    description    TEXT,
    created_at     TIMESTAMP      DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (restaurant_id) REFERENCES users(id) ON DELETE CASCADE
);

-- Reservations by customers
CREATE TABLE IF NOT EXISTS reservations (
    id               INT AUTO_INCREMENT PRIMARY KEY,
    user_id          INT       NOT NULL,
    food_id          INT       NOT NULL,
    reservation_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
    FOREIGN KEY (food_id) REFERENCES food_listings(id) ON DELETE CASCADE
);

-- Sample data (optional - uncomment to add demo data)
/*
INSERT INTO users (name, email, phone, password_hash, role) VALUES
('Spice Garden', 'spicegarden@demo.com', '9876543210',
 SHA2('password123', 256), 'restaurant'),
('Priya Sharma', 'priya@demo.com', '9123456789',
 SHA2('password123', 256), 'customer');

INSERT INTO food_listings (restaurant_id, food_name, original_price, discount_price, quantity, pickup_time, location, description) VALUES
(1, 'Chicken Biryani (Half Portion)', 220.00, 110.00, 3, '22:00', 'Indiranagar, Bangalore',
 'Aromatic basmati rice with tender chicken, freshly made today.'),
(1, 'Paneer Tikka', 180.00, 80.00, 5, '21:45', 'Indiranagar, Bangalore',
 'Chargrilled paneer with capsicum and spices.'),
(1, 'Veg Wrap', 120.00, 0.00, 2, '22:00', 'Indiranagar, Bangalore',
 'Healthy tortilla wrap with veggies — available for free today!');
*/
