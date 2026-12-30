SHOW DATABASES;
CREATE DATABASE routex;
USE routex;
SHOW TABLES;
CREATE TABLE users (
    id             INT AUTO_INCREMENT PRIMARY KEY,
    full_name      VARCHAR(100) NOT NULL,
    username       VARCHAR(50)  NOT NULL UNIQUE,
    password_hash  VARCHAR(255) NOT NULL,
    role           ENUM('Customer','Driver','Admin') NOT NULL,
    wallet_balance DECIMAL(10,2) NOT NULL DEFAULT 0,
    created_at     TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE vehicles (
    id           INT AUTO_INCREMENT PRIMARY KEY,
    plate        VARCHAR(20) NOT NULL UNIQUE,
    model        VARCHAR(50) NOT NULL,
    vehicle_type VARCHAR(20) NOT NULL DEFAULT 'Sedan'
);
CREATE TABLE drivers (
    user_id      INT PRIMARY KEY,
    vehicle_id   INT NULL,
    is_available TINYINT(1) NOT NULL DEFAULT 0,
    FOREIGN KEY (user_id)    REFERENCES users(id),
    FOREIGN KEY (vehicle_id) REFERENCES vehicles(id)
);
CREATE TABLE rides (
    id          INT AUTO_INCREMENT PRIMARY KEY,
    customer_id INT NOT NULL,
    driver_id   INT NULL,
    pickup      VARCHAR(150) NOT NULL,
    dropoff     VARCHAR(150) NOT NULL,
    km          DECIMAL(8,2) NOT NULL DEFAULT 0,
    minutes     INT NOT NULL DEFAULT 0,
    fare        DECIMAL(10,2) NOT NULL,
    status      ENUM('Requested','Accepted','Started','Completed','Cancelled')
                NOT NULL DEFAULT 'Requested',
    created_at  TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (customer_id) REFERENCES users(id),
    FOREIGN KEY (driver_id)   REFERENCES users(id)
);
CREATE TABLE payments (
    id         INT AUTO_INCREMENT PRIMARY KEY,
    ride_id    INT NOT NULL UNIQUE,
    method     ENUM('Wallet','Cash') NOT NULL,
    amount     DECIMAL(10,2) NOT NULL,
    status     ENUM('Pending','Paid') NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (ride_id) REFERENCES rides(id)
);
CREATE TABLE ratings (
    id      INT AUTO_INCREMENT PRIMARY KEY,
    ride_id INT NOT NULL UNIQUE,
    score   TINYINT NOT NULL,
    comment VARCHAR(255) DEFAULT '',
    FOREIGN KEY (ride_id) REFERENCES rides(id)
);
SELECT * FROM users;




