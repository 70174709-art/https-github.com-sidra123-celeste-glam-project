SET SQL_SAFE_UPDATES = 0;

DROP DATABASE IF EXISTS celeste_glam_db;
CREATE DATABASE celeste_glam_db;
USE celeste_glam_db;

-- ==========================================
-- 1. NORMALIZED TABLES (3NF)
-- ==========================================

CREATE TABLE Categories (
    category_id INT AUTO_INCREMENT PRIMARY KEY,
    category_name VARCHAR(50) UNIQUE NOT NULL
) ENGINE=InnoDB;

INSERT INTO Categories (category_name) VALUES ('Skincare'), ('Makeup');

CREATE TABLE Products (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(150) NOT NULL,
    category VARCHAR(50) NOT NULL,
    sub_category VARCHAR(80) NOT NULL,
    price DECIMAL(10, 2) NOT NULL CHECK (price > 0),
    skin_type VARCHAR(80) DEFAULT 'All Skin Types',
    description TEXT,
    image TEXT,
    stock_qty INT DEFAULT 50 CHECK (stock_qty >= 0),
    status VARCHAR(20) DEFAULT 'In Stock',
    CONSTRAINT fk_product_category FOREIGN KEY (category) 
        REFERENCES Categories(category_name) ON UPDATE CASCADE
) ENGINE=InnoDB;

CREATE TABLE Customers (
    customer_id INT AUTO_INCREMENT PRIMARY KEY,
    full_name VARCHAR(100) NOT NULL,
    phone VARCHAR(25) UNIQUE NOT NULL,
    city VARCHAR(50) DEFAULT 'Lahore',
    total_spent DECIMAL(12, 2) DEFAULT 0.00,
    loyalty_tier VARCHAR(20) DEFAULT 'Regular'
) ENGINE=InnoDB;

CREATE TABLE Orders (
    order_id INT AUTO_INCREMENT PRIMARY KEY,
    customer_id INT,
    total_amount DECIMAL(10, 2) NOT NULL,
    order_status VARCHAR(30) DEFAULT 'Confirmed',
    order_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT fk_order_customer FOREIGN KEY (customer_id) 
        REFERENCES Customers(customer_id) ON DELETE SET NULL
) ENGINE=InnoDB;

CREATE TABLE Order_Items (
    item_id INT AUTO_INCREMENT PRIMARY KEY,
    order_id INT NOT NULL,
    product_id INT NOT NULL,
    quantity INT NOT NULL CHECK (quantity > 0),
    price_at_purchase DECIMAL(10, 2) NOT NULL,
    CONSTRAINT fk_item_order FOREIGN KEY (order_id) 
        REFERENCES Orders(order_id) ON DELETE CASCADE,
    CONSTRAINT fk_item_product FOREIGN KEY (product_id) 
        REFERENCES Products(id) ON DELETE CASCADE
) ENGINE=InnoDB;

CREATE TABLE Audit_Logs (
    log_id INT AUTO_INCREMENT PRIMARY KEY,
    table_name VARCHAR(50),
    record_id INT,
    action_type VARCHAR(20),
    details VARCHAR(255),
    changed_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB;

-- ==========================================
-- 2. AUTOMATED TRIGGERS
-- ==========================================

DELIMITER //

CREATE TRIGGER trg_deduct_stock_after_order
AFTER INSERT ON Order_Items
FOR EACH ROW
BEGIN
    UPDATE Products
    SET 
        status = IF((stock_qty - NEW.quantity) <= 0, 'Out of Stock', 'In Stock'),
        stock_qty = GREATEST(0, stock_qty - NEW.quantity)
    WHERE id = NEW.product_id;
END//

CREATE TRIGGER trg_update_customer_loyalty
AFTER INSERT ON Orders
FOR EACH ROW
BEGIN
    IF NEW.customer_id IS NOT NULL THEN
        UPDATE Customers
        SET 
            loyalty_tier = IF((total_spent + NEW.total_amount) >= 10000, 'VIP Glam', 'Regular'),
            total_spent = total_spent + NEW.total_amount
        WHERE customer_id = NEW.customer_id;
    END IF;
END//

CREATE TRIGGER trg_audit_product_delete
AFTER DELETE ON Products
FOR EACH ROW
BEGIN
    INSERT INTO Audit_Logs (table_name, record_id, action_type, details)
    VALUES ('Products', OLD.id, 'DELETE', CONCAT('Deleted: ', OLD.name, ' (Rs. ', OLD.price, ')'));
END//

CREATE TRIGGER trg_audit_product_insert
AFTER INSERT ON Products
FOR EACH ROW
BEGIN
    INSERT INTO Audit_Logs (table_name, record_id, action_type, details)
    VALUES ('Products', NEW.id, 'INSERT', CONCAT('Added: ', NEW.name, ' (Rs. ', NEW.price, ')'));
END//

DELIMITER ;

-- ==========================================
-- 3. REPORTING VIEW (4-TABLE JOIN)
-- ==========================================

CREATE VIEW Sales_Summary_View AS
SELECT 
    o.order_id,
    COALESCE(c.full_name, 'Guest') AS customer_name,
    COALESCE(c.phone, 'N/A') AS phone,
    COALESCE(c.loyalty_tier, 'Regular') AS loyalty_tier,
    p.name AS product_name,
    p.category,
    oi.quantity,
    oi.price_at_purchase,
    (oi.quantity * oi.price_at_purchase) AS line_total,
    o.order_date
FROM Orders o
LEFT JOIN Customers c ON o.customer_id = c.customer_id
JOIN Order_Items oi ON o.order_id = oi.order_id
JOIN Products p ON oi.product_id = p.id;
USE celeste_glam_db;

-- 1. Check Sales View (Orders + Customers + Order_Items + Products Join)
SELECT * FROM Sales_Summary_View;

-- 2. Check Auto Stock Deduction Trigger (50 se kam hua stock)
SELECT id, name, stock_qty, status FROM Products WHERE stock_qty < 50;

-- 3. Check Auto VIP Loyalty Trigger (Rs. 10,000+ par 'VIP Glam')
SELECT * FROM Customers;

-- 4. Check Audit Logs Trigger (34 INSERT records)
SELECT * FROM Audit_Logs;
USE celeste_glam_db;

INSERT INTO Products (name, category, sub_category, price, skin_type, description, image)
VALUES ('Celeste Velvet Rose Lip Oil', 'Makeup', 'Lip Makeup', 1950, 'All Skin Types', 
'Hydrating rose-infused glossy lip oil.', '/static/images/p19.jpg');
USE celeste_glam_db;
SET SQL_SAFE_UPDATES = 0;

UPDATE Products 
SET price = 2200, name = 'Celeste Velvet Rose Lip Oil (Limited Edition)'
WHERE name = 'Celeste Velvet Rose Lip Oil';
USE celeste_glam_db;
SET SQL_SAFE_UPDATES = 0;

DELETE FROM Products 
WHERE name = 'Celeste Velvet Rose Lip Oil (Limited Edition)';

SELECT * FROM Audit_Logs ORDER BY log_id DESC LIMIT 5;