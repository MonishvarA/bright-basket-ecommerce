CREATE DATABASE ecommerce;

USE ecommerce;
CREATE TABLE users (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    mobile VARCHAR(15) UNIQUE NOT NULL,
    password VARCHAR(255) NOT NULL
);

CREATE TABLE products (
    pid INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NOT NULL,
    pname VARCHAR(150) NOT NULL,
    price DECIMAL(10,2) NOT NULL,
    offer_price DECIMAL(10,2) NOT NULL,
    image VARCHAR(255),
    FOREIGN KEY (user_id) REFERENCES users(id)
);

DROP TABLE products;
DROP TABLE users;

CREATE TABLE users (
    id INT PRIMARY KEY,
    name VARCHAR(100),
    mobile VARCHAR(15) UNIQUE,
    password VARCHAR(255)
);

CREATE TABLE products (
    pid INT PRIMARY KEY,
    user_id INT,
    pname VARCHAR(150),
    price DECIMAL(10,2),
    offer_price DECIMAL(10,2),
    image VARCHAR(255),
    FOREIGN KEY (user_id) REFERENCES users(id)
);

DELIMITER //

CREATE FUNCTION generate_user_id()
RETURNS INT
DETERMINISTIC
BEGIN
    DECLARE new_id INT;

    SELECT IFNULL(MAX(id), 0) + 1 INTO new_id FROM users;

    RETURN new_id;
END //

DELIMITER ;


DELIMITER //

CREATE FUNCTION generate_product_id()
RETURNS INT
DETERMINISTIC
BEGIN
    DECLARE new_id INT;

    SELECT IFNULL(MAX(pid), 0) + 1 INTO new_id FROM products;

    RETURN new_id;
END //

DELIMITER ;

SELECT generate_product_id();

DESC products;

SELECT * FROM products;

SELECT * FROM users;