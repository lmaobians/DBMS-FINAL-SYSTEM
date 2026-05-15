USE inventory_db;

CREATE TABLE CATEGORY (
    category_id INT AUTO_INCREMENT PRIMARY KEY,
    category_name VARCHAR(100) NOT NULL UNIQUE,
    description VARCHAR(255)
);


CREATE TABLE SUPPLIER (
    supplier_id INT AUTO_INCREMENT PRIMARY KEY,
    supplier_name VARCHAR(100) NOT NULL,
    contact_email VARCHAR(100) UNIQUE,
    phone VARCHAR(20),
    address VARCHAR(255)
);


CREATE TABLE PRODUCT (
    product_id INT AUTO_INCREMENT PRIMARY KEY,
    product_name VARCHAR(100) NOT NULL,
    unit_price DECIMAL(10,2) NOT NULL CHECK (unit_price >= 0),
    category_id INT NOT NULL,
    supplier_id INT NOT NULL,
    reorder_level INT DEFAULT 0 CHECK (reorder_level >= 0),

    FOREIGN KEY (category_id)
        REFERENCES CATEGORY(category_id)
        ON DELETE RESTRICT
        ON UPDATE CASCADE,

    FOREIGN KEY (supplier_id)
        REFERENCES SUPPLIER(supplier_id)
        ON DELETE RESTRICT
        ON UPDATE CASCADE
);


CREATE TABLE INVENTORY (
    inventory_id INT AUTO_INCREMENT PRIMARY KEY,
    product_id INT NOT NULL,
    quantity_on_hand INT DEFAULT 0,
    last_updated DATETIME DEFAULT CURRENT_TIMESTAMP,
    warehouse_location VARCHAR(100),

    FOREIGN KEY (product_id)
        REFERENCES PRODUCT(product_id)
        ON DELETE CASCADE
        ON UPDATE CASCADE
);


CREATE TABLE CUSTOMER (
    customer_id INT AUTO_INCREMENT PRIMARY KEY,
    first_name VARCHAR(100),
    last_name VARCHAR(100),
    email VARCHAR(100) UNIQUE,
    phone VARCHAR(20),
    address VARCHAR(255)
);

CREATE TABLE SALES_ORDER (
    order_id INT AUTO_INCREMENT PRIMARY KEY,
    customer_id INT NOT NULL,
    order_date DATETIME DEFAULT CURRENT_TIMESTAMP,
    status VARCHAR(50) NOT NULL,
    total_amount DECIMAL(10,2) DEFAULT 0,

    FOREIGN KEY (customer_id)
        REFERENCES CUSTOMER(customer_id)
        ON DELETE CASCADE
        ON UPDATE CASCADE
);

CREATE TABLE ORDER_ITEM (
    order_item_id INT AUTO_INCREMENT PRIMARY KEY,
    order_id INT NOT NULL,
    product_id INT NOT NULL,
    quantity INT NOT NULL,
    unit_price DECIMAL(10,2) NOT NULL,

    FOREIGN KEY (order_id)
        REFERENCES SALES_ORDER(order_id)
        ON DELETE CASCADE
        ON UPDATE CASCADE,

    FOREIGN KEY (product_id)
        REFERENCES PRODUCT(product_id)
        ON DELETE RESTRICT
        ON UPDATE CASCADE
);

INSERT INTO CATEGORY (category_name, description) VALUES
('Electronics', 'Electronic devices and accessories'),
('Office Supplies', 'Stationery and office equipment'),
('Gym Essentials', 'Supplements and gym clothes'),
('Makeup', 'Cosmetics and makeup');

INSERT INTO SUPPLIER (supplier_name, contact_email, phone, address) VALUES
('ITech PH', 'itech@techsource.ph', '02-8888-1111', 'Dumaguete City'),
('National Bookstore', 'natlbook@store.ph', '02-8888-2222', 'Calindagan, Negros Oriental'),
('WiseChoice', 'wisechoice@gymrat.ph', '02-8888-3333', 'Sibulan, Negros Oriental'),
('Watsons', 'watsonsph@cosmet.ph', '02-8888-4444', 'Siaton');

INSERT INTO PRODUCT (product_name, unit_price, category_id, supplier_id, reorder_level) VALUES
('Wireless Keyboard', 1000.00, 1, 1, 15),
('SanDisk Flash Drive 1TB', 2000.00, 1, 1, 10),
('HBW Ballpen Box (12pcs)', 75.00, 2, 2, 5),
('A4 Bond Paper (500s)', 320.00, 2, 2, 20),
('Optimum Nutrition Gold Whey Protein', 4500.00, 3, 3, 5),
('San Nutrition Creatine', 1100.00, 3, 3, 3),
('Pressed Powder', 500.00, 4, 4, 30),
('Matte Bullet Lipstick', 350.00, 4, 4, 50);

INSERT INTO INVENTORY (product_id, quantity_on_hand, warehouse_location) VALUES
(1, 40, 'Rack A-1'),
(2, 8, 'Rack A-2'),
(3, 120, 'Rack B-1'),
(4, 18, 'Rack B-2'),
(5, 4, 'Floor C-1'),
(6, 2, 'Floor C-2'),
(7, 60, 'Rack D-1'),
(8, 7, 'Rack D-2');

INSERT INTO CUSTOMER (first_name, last_name, email, phone, address) VALUES
('Harvey', 'Masalihit', 'harvey.masalihit@gmail.com', '09676767676', 'Bais, Negros Oriental'),
('Richard', 'Timosa', 'richard.cornelius@yahoo.com', '09876543210', 'Dipolog City'),
('Ciara', 'Saycon', 'ciara.saycon@gmail.com', '09127387887', 'Pamplona'),
('Carl', 'Bencalo', 'carl.bencalo@outlook.com', '09678910221', 'Bayawan');

INSERT INTO SALES_ORDER (customer_id, status, total_amount) VALUES
(1, 'Delivered', 2000.00),
(2, 'Pending Payment', 4500.00),
(3, 'Processing', 1100.00),
(1, 'Cancelled', 350.00),
(4, 'Shipped', 2395.00);

INSERT INTO ORDER_ITEM (order_id, product_id, quantity, unit_price) VALUES
(1, 1, 2, 1000.00),
(2, 5, 1, 4500.00),
(3, 6, 1, 8900.00),
(4, 8, 1, 1100.00),
(5, 2, 1, 2000.00),
(5, 3, 1, 75.00),
(5, 4, 1, 320.00);
