# Inventory Management System - Technical Documentation

## Table of Contents
1. [Database Schema](#database-schema)
2. [Entity-Relationship Model](#entity-relationship-model)
3. [Relational Schema](#relational-schema)
4. [SQL Queries Reference](#sql-queries-reference)
5. [Relational Algebra](#relational-algebra)
6. [Query Optimization](#query-optimization)
7. [Data Dictionary](#data-dictionary)

---

## Database Schema

### Database Overview
- **Database Name**: `inventory_db`
- **DBMS**: MySQL 5.7+
- **Total Tables**: 7
- **Primary Storage Engine**: InnoDB (supports transactions and foreign keys)

### Core Tables

#### 1. CATEGORY
Stores product categories for organization and classification.

```sql
CREATE TABLE CATEGORY (
    category_id INT AUTO_INCREMENT PRIMARY KEY,
    category_name VARCHAR(100) NOT NULL UNIQUE,
    description VARCHAR(255)
);
```

**Fields:**
| Field | Type | Constraint | Purpose |
|-------|------|-----------|---------|
| category_id | INT | PRIMARY KEY, AUTO_INCREMENT | Unique category identifier |
| category_name | VARCHAR(100) | NOT NULL, UNIQUE | Category name (Electronics, etc.) |
| description | VARCHAR(255) | - | Category description |

**Sample Data:**
```
1  | Electronics      | Electronic devices and accessories
2  | Office Supplies  | Stationery and office equipment
3  | Gym Essentials   | Supplements and gym clothes
4  | Makeup           | Cosmetics and makeup products
```

---

#### 2. SUPPLIER
Stores supplier/vendor information.

```sql
CREATE TABLE SUPPLIER (
    supplier_id INT AUTO_INCREMENT PRIMARY KEY,
    supplier_name VARCHAR(100) NOT NULL,
    contact_email VARCHAR(100) UNIQUE,
    phone VARCHAR(20),
    address VARCHAR(255)
);
```

**Fields:**
| Field | Type | Constraint | Purpose |
|-------|------|-----------|---------|
| supplier_id | INT | PRIMARY KEY, AUTO_INCREMENT | Unique supplier identifier |
| supplier_name | VARCHAR(100) | NOT NULL | Company name |
| contact_email | VARCHAR(100) | UNIQUE | Email for communication |
| phone | VARCHAR(20) | - | Contact phone number |
| address | VARCHAR(255) | - | Physical location |

**Sample Data:**
```
1 | ITech PH          | itech@techsource.ph    | 02-8888-1111
2 | National Bookstore| natlbook@store.ph      | 02-8888-2222
3 | WiseChoice        | wisechoice@gymrat.ph   | 02-8888-3333
4 | Watsons           | watsonsph@cosmet.ph    | 02-8888-4444
```

---

#### 3. PRODUCT
Main product catalog with pricing and categorization.

```sql
CREATE TABLE PRODUCT (
    product_id INT AUTO_INCREMENT PRIMARY KEY,
    product_name VARCHAR(100) NOT NULL,
    unit_price DECIMAL(10,2) NOT NULL CHECK (unit_price >= 0),
    category_id INT NOT NULL,
    supplier_id INT NOT NULL,
    reorder_level INT DEFAULT 0 CHECK (reorder_level >= 0),
    
    FOREIGN KEY (category_id) REFERENCES CATEGORY(category_id)
        ON DELETE RESTRICT ON UPDATE CASCADE,
    FOREIGN KEY (supplier_id) REFERENCES SUPPLIER(supplier_id)
        ON DELETE RESTRICT ON UPDATE CASCADE
);
```

**Fields:**
| Field | Type | Constraint | Purpose |
|-------|------|-----------|---------|
| product_id | INT | PRIMARY KEY, AUTO_INCREMENT | Unique product identifier |
| product_name | VARCHAR(100) | NOT NULL | Product name |
| unit_price | DECIMAL(10,2) | NOT NULL, CHECK ≥ 0 | Selling price (₱) |
| category_id | INT | FK to CATEGORY | Product classification |
| supplier_id | INT | FK to SUPPLIER | Source supplier |
| reorder_level | INT | DEFAULT 0, CHECK ≥ 0 | Minimum stock threshold |

**Relationships:**
- `category_id` → CATEGORY.category_id (DELETE RESTRICT)
- `supplier_id` → SUPPLIER.supplier_id (DELETE RESTRICT)

**Sample Data:**
```
1 | Wireless Keyboard              | 1000.00 | 1 | 1 | 15
2 | SanDisk Flash Drive 1TB        | 2000.00 | 1 | 1 | 10
3 | HBW Ballpen Box (12pcs)        | 75.00   | 2 | 2 | 5
4 | A4 Bond Paper (500s)           | 320.00  | 2 | 2 | 20
5 | Optimum Nutrition Gold Whey    | 4500.00 | 3 | 3 | 5
6 | San Nutrition Creatine         | 1100.00 | 3 | 3 | 3
7 | Pressed Powder                 | 500.00  | 4 | 4 | 30
8 | Matte Bullet Lipstick          | 350.00  | 4 | 4 | 50
```

---

#### 4. INVENTORY
Stock levels and warehouse locations.

```sql
CREATE TABLE INVENTORY (
    inventory_id INT AUTO_INCREMENT PRIMARY KEY,
    product_id INT NOT NULL,
    quantity_on_hand INT DEFAULT 0,
    last_updated DATETIME DEFAULT CURRENT_TIMESTAMP,
    warehouse_location VARCHAR(100),
    
    FOREIGN KEY (product_id) REFERENCES PRODUCT(product_id)
        ON DELETE CASCADE ON UPDATE CASCADE
);
```

**Fields:**
| Field | Type | Constraint | Purpose |
|-------|------|-----------|---------|
| inventory_id | INT | PRIMARY KEY, AUTO_INCREMENT | Unique inventory record ID |
| product_id | INT | FK to PRODUCT | Product being tracked |
| quantity_on_hand | INT | DEFAULT 0 | Current stock level |
| last_updated | DATETIME | DEFAULT CURRENT_TIMESTAMP | When stock was last updated |
| warehouse_location | VARCHAR(100) | - | Physical storage location |

**Relationships:**
- `product_id` → PRODUCT.product_id (DELETE CASCADE)

**Sample Data:**
```
1 | 1 | 40  | 2026-05-13 10:30:00 | Rack A-1
2 | 2 | 8   | 2026-05-13 10:30:00 | Rack A-2
3 | 3 | 120 | 2026-05-13 10:30:00 | Rack B-1
4 | 4 | 18  | 2026-05-13 10:30:00 | Rack B-2
5 | 5 | 4   | 2026-05-13 10:30:00 | Floor C-1
6 | 6 | 2   | 2026-05-13 10:30:00 | Floor C-2
7 | 7 | 60  | 2026-05-13 10:30:00 | Rack D-1
8 | 8 | 7   | 2026-05-13 10:30:00 | Rack D-2
```

---

#### 5. CUSTOMER
Customer information for order management.

```sql
CREATE TABLE CUSTOMER (
    customer_id INT AUTO_INCREMENT PRIMARY KEY,
    first_name VARCHAR(100),
    last_name VARCHAR(100),
    email VARCHAR(100) UNIQUE,
    phone VARCHAR(20),
    address VARCHAR(255)
);
```

**Fields:**
| Field | Type | Constraint | Purpose |
|-------|------|-----------|---------|
| customer_id | INT | PRIMARY KEY, AUTO_INCREMENT | Unique customer identifier |
| first_name | VARCHAR(100) | - | Customer first name |
| last_name | VARCHAR(100) | - | Customer last name |
| email | VARCHAR(100) | UNIQUE | Email address |
| phone | VARCHAR(20) | - | Contact number |
| address | VARCHAR(255) | - | Delivery address |

**Sample Data:**
```
1 | Harvey   | Masalihit | harvey.masalihit@gmail.com    | 09676767676
2 | Richard  | Timosa    | richard.cornelius@yahoo.com   | 09876543210
3 | Ciara    | Saycon    | ciara.saycon@gmail.com        | 09127387887
4 | Carl     | Bencalo   | carl.bencalo@outlook.com      | 09678910221
```

---

#### 6. SALES_ORDER
Customer orders and transaction records.

```sql
CREATE TABLE SALES_ORDER (
    order_id INT AUTO_INCREMENT PRIMARY KEY,
    customer_id INT NOT NULL,
    order_date DATETIME DEFAULT CURRENT_TIMESTAMP,
    status VARCHAR(50) NOT NULL,
    total_amount DECIMAL(10,2) DEFAULT 0,
    
    FOREIGN KEY (customer_id) REFERENCES CUSTOMER(customer_id)
        ON DELETE CASCADE ON UPDATE CASCADE
);
```

**Fields:**
| Field | Type | Constraint | Purpose |
|-------|------|-----------|---------|
| order_id | INT | PRIMARY KEY, AUTO_INCREMENT | Unique order identifier |
| customer_id | INT | FK to CUSTOMER | Customer placing order |
| order_date | DATETIME | DEFAULT CURRENT_TIMESTAMP | Order creation date/time |
| status | VARCHAR(50) | NOT NULL | Order status (see below) |
| total_amount | DECIMAL(10,2) | DEFAULT 0 | Order total (₱) |

**Valid Status Values:**
- `Pending Payment` - Awaiting payment
- `Processing` - Being prepared
- `Shipped` - In transit
- `Delivered` - Successfully delivered
- `Cancelled` - Order cancelled

**Relationships:**
- `customer_id` → CUSTOMER.customer_id (DELETE CASCADE)

**Sample Data:**
```
1 | 1 | 2026-05-01 | Delivered | 2000.00
2 | 2 | 2026-05-02 | Pending Payment | 4500.00
3 | 3 | 2026-05-03 | Processing | 8900.00
4 | 1 | 2026-05-04 | Cancelled | 350.00
5 | 4 | 2026-05-05 | Shipped | 1550.00
```

---

#### 7. ORDER_ITEM
Individual items within orders (line items).

```sql
CREATE TABLE ORDER_ITEM (
    order_item_id INT AUTO_INCREMENT PRIMARY KEY,
    order_id INT NOT NULL,
    product_id INT NOT NULL,
    quantity INT NOT NULL,
    unit_price DECIMAL(10,2) NOT NULL,
    
    FOREIGN KEY (order_id) REFERENCES SALES_ORDER(order_id)
        ON DELETE CASCADE ON UPDATE CASCADE,
    FOREIGN KEY (product_id) REFERENCES PRODUCT(product_id)
        ON DELETE RESTRICT ON UPDATE CASCADE
);
```

**Fields:**
| Field | Type | Constraint | Purpose |
|-------|------|-----------|---------|
| order_item_id | INT | PRIMARY KEY, AUTO_INCREMENT | Unique line item ID |
| order_id | INT | FK to SALES_ORDER | Parent order |
| product_id | INT | FK to PRODUCT | Product ordered |
| quantity | INT | NOT NULL | Units ordered |
| unit_price | DECIMAL(10,2) | NOT NULL | Price per unit at time of order |

**Relationships:**
- `order_id` → SALES_ORDER.order_id (DELETE CASCADE)
- `product_id` → PRODUCT.product_id (DELETE RESTRICT)

**Sample Data:**
```
1 | 1 | 1 | 2 | 1000.00
2 | 2 | 5 | 1 | 4500.00
3 | 3 | 6 | 1 | 8900.00
4 | 4 | 8 | 1 | 1100.00
5 | 5 | 2 | 1 | 2000.00
6 | 5 | 3 | 1 | 75.00
7 | 5 | 4 | 1 | 320.00
```

---

## Entity-Relationship Model

### ER Diagram Description

```
┌─────────────┐
│  CATEGORY   │
├─────────────┤
│ category_id │ ◄─────┐
│ cat. name   │       │
│ description │       │
└─────────────┘       │ 1:N
                      │
                      │
             ┌────────┴──────────┐
             │                   │
             ▼ 1:N               ▼ 1:N
         ┌───────────┐      ┌─────────────┐
         │ PRODUCT   │      │  SUPPLIER   │
         ├───────────┤      ├─────────────┤
         │product_id │      │supplier_id  │
         │prod. name │      │supp. name   │
         │unit_price │      │email        │
         │reorder_lv │      │phone        │
         │cat_id(FK) │      │address      │
         │supp_id(FK)│      └─────────────┘
         └────┬──────┘
              │ 1:1
              │
              ▼
         ┌────────────┐
         │ INVENTORY  │
         ├────────────┤
         │inv_id      │
         │prod_id(FK) │
         │qty_on_hand │
         │location    │
         └────────────┘


        ┌─────────────┐              ┌──────────────┐
        │  CUSTOMER   │              │ SALES_ORDER  │
        ├─────────────┤              ├──────────────┤
        │customer_id  │ ◄────1:N─┐   │order_id      │
        │first_name   │          │   │cust_id(FK)   │
        │last_name    │          └───┤order_date    │
        │email        │              │status        │
        │phone        │              │total_amount  │
        │address      │              └──┬───────────┘
        └─────────────┘                 │ 1:N
                                        │
                                        ▼
                                  ┌──────────────┐
                                  │ ORDER_ITEM   │
                                  ├──────────────┤
                                  │order_item_id │
                                  │order_id(FK)  │
                                  │prod_id(FK)───┐
                                  │quantity      │
                                  │unit_price    │
                                  └──────────────┘
                                        │
                                        └────────────────► PRODUCT (1:N)
```

### Relationships Summary

| Parent | Child | Cardinality | Delete Action | Notes |
|--------|-------|-------------|---------------|-------|
| CATEGORY | PRODUCT | 1:N | RESTRICT | Prevent category deletion if products exist |
| SUPPLIER | PRODUCT | 1:N | RESTRICT | Prevent supplier deletion if products exist |
| PRODUCT | INVENTORY | 1:1 | CASCADE | Delete inventory when product deleted |
| CUSTOMER | SALES_ORDER | 1:N | CASCADE | Delete orders when customer deleted |
| SALES_ORDER | ORDER_ITEM | 1:N | CASCADE | Delete items when order deleted |
| PRODUCT | ORDER_ITEM | 1:N | RESTRICT | Prevent product deletion if in orders |

---

## Relational Schema

### Formal Notation

```
CATEGORY(category_id, category_name, description)
  PK: category_id
  UK: category_name

SUPPLIER(supplier_id, supplier_name, contact_email, phone, address)
  PK: supplier_id
  UK: contact_email

PRODUCT(product_id, product_name, unit_price, category_id, supplier_id, reorder_level)
  PK: product_id
  FK: category_id → CATEGORY(category_id)
  FK: supplier_id → SUPPLIER(supplier_id)
  CK: unit_price ≥ 0, reorder_level ≥ 0

INVENTORY(inventory_id, product_id, quantity_on_hand, last_updated, warehouse_location)
  PK: inventory_id
  FK: product_id → PRODUCT(product_id)

CUSTOMER(customer_id, first_name, last_name, email, phone, address)
  PK: customer_id
  UK: email

SALES_ORDER(order_id, customer_id, order_date, status, total_amount)
  PK: order_id
  FK: customer_id → CUSTOMER(customer_id)

ORDER_ITEM(order_item_id, order_id, product_id, quantity, unit_price)
  PK: order_item_id
  FK: order_id → SALES_ORDER(order_id)
  FK: product_id → PRODUCT(product_id)
```

### Normalization Analysis

**Normal Form: 3NF (Third Normal Form)**

✓ **1NF**: All attributes contain atomic values (no repeating groups)
✓ **2NF**: All non-key attributes are fully functionally dependent on primary key
✓ **3NF**: No transitive dependencies between non-key attributes

Example: 
- PRODUCT.unit_price depends only on product_id (not on category_id)
- SALES_ORDER.status depends only on order_id

---

## SQL Queries Reference

### Query 1: AND Condition - Products Below Reorder Level

```sql
SELECT 
    p.product_id,
    p.product_name,
    p.reorder_level,
    i.quantity_on_hand,
    c.category_name,
    s.supplier_name
FROM PRODUCT p
JOIN INVENTORY i ON p.product_id = i.product_id
JOIN CATEGORY c ON p.category_id = c.category_id
JOIN SUPPLIER s ON p.supplier_id = s.supplier_id
WHERE i.quantity_on_hand < p.reorder_level
AND p.category_id IN (1, 3)
ORDER BY i.quantity_on_hand ASC;
```

**Purpose**: Find products below reorder level in Electronics and Gym categories
**Demonstrates**: AND operator, multiple JOINs, filtering
**Indexes**: Add index on (quantity_on_hand, category_id)

---

### Query 2: OR Condition - Pending or Processing Orders

```sql
SELECT 
    o.order_id,
    CONCAT(c.first_name, ' ', c.last_name) as customer_name,
    c.email,
    o.order_date,
    o.status,
    o.total_amount,
    COUNT(oi.order_item_id) as item_count
FROM SALES_ORDER o
JOIN CUSTOMER c ON o.customer_id = c.customer_id
LEFT JOIN ORDER_ITEM oi ON o.order_id = oi.order_id
WHERE o.status = 'Pending Payment'
OR o.status = 'Processing'
GROUP BY o.order_id
ORDER BY o.order_date DESC;
```

**Purpose**: Find orders awaiting action
**Demonstrates**: OR operator, string concatenation, LEFT JOIN, GROUP BY
**Indexes**: Add index on status

---

### Query 3: UNION - Electronics OR Gym Products

```sql
SELECT 
    p.product_id,
    p.product_name,
    c.category_name,
    p.unit_price,
    s.supplier_name
FROM PRODUCT p
JOIN CATEGORY c ON p.category_id = c.category_id
JOIN SUPPLIER s ON p.supplier_id = s.supplier_id
WHERE c.category_id = 1

UNION

SELECT 
    p.product_id,
    p.product_name,
    c.category_name,
    p.unit_price,
    s.supplier_name
FROM PRODUCT p
JOIN CATEGORY c ON p.category_id = c.category_id
JOIN SUPPLIER s ON p.supplier_id = s.supplier_id
WHERE c.category_id = 3

ORDER BY product_name;
```

**Purpose**: Combine products from Electronics and Gym categories
**Demonstrates**: UNION operator (removes duplicates), identical column structures
**Result Set Size**: Row count ≤ sum of both queries (duplicates removed)

---

### Query 4: DIFFERENCE - Products Never Ordered

```sql
SELECT 
    p.product_id,
    p.product_name,
    c.category_name,
    p.unit_price,
    i.quantity_on_hand,
    s.supplier_name
FROM PRODUCT p
JOIN CATEGORY c ON p.category_id = c.category_id
JOIN INVENTORY i ON p.product_id = i.product_id
JOIN SUPPLIER s ON p.supplier_id = s.supplier_id
WHERE p.product_id NOT IN (
    SELECT DISTINCT product_id 
    FROM ORDER_ITEM
)
ORDER BY p.product_name;
```

**Purpose**: Find products in inventory but never sold
**Demonstrates**: DIFFERENCE operation using NOT IN, subquery
**Performance Note**: NOT IN may be slower; alternative: LEFT JOIN with IS NULL

---

### Query 5: Complex - Low Stock Alert with Status

```sql
SELECT 
    p.product_id,
    p.product_name,
    c.category_name,
    p.reorder_level,
    i.quantity_on_hand,
    i.warehouse_location,
    CASE 
        WHEN i.quantity_on_hand < p.reorder_level THEN 'CRITICAL'
        WHEN i.quantity_on_hand <= p.reorder_level * 1.5 THEN 'WARNING'
        ELSE 'OK'
    END as stock_status,
    (p.reorder_level - i.quantity_on_hand) as units_short
FROM PRODUCT p
JOIN CATEGORY c ON p.category_id = c.category_id
JOIN INVENTORY i ON p.product_id = i.product_id
WHERE i.quantity_on_hand <= p.reorder_level * 1.5
ORDER BY i.quantity_on_hand ASC;
```

**Purpose**: Alert for low stock with status classification
**Demonstrates**: CASE statement, calculated columns, multiple conditions
**Alerts**: 
- CRITICAL: qty < reorder_level
- WARNING: qty ≤ reorder_level × 1.5

---

### Query 6: Complex - Sales Performance by Category

```sql
SELECT 
    c.category_name,
    COUNT(oi.order_item_id) as total_items_sold,
    SUM(oi.quantity) as total_units_sold,
    SUM(oi.quantity * oi.unit_price) as total_revenue,
    AVG(oi.unit_price) as avg_item_price,
    COUNT(DISTINCT p.product_id) as product_count,
    ROUND(SUM(oi.quantity * oi.unit_price) / COUNT(oi.order_item_id), 2) as revenue_per_item
FROM CATEGORY c
LEFT JOIN PRODUCT p ON c.category_id = p.category_id
LEFT JOIN ORDER_ITEM oi ON p.product_id = oi.product_id
GROUP BY c.category_id, c.category_name
HAVING COUNT(oi.order_item_id) > 0
ORDER BY total_revenue DESC;
```

**Purpose**: Revenue analysis by category
**Demonstrates**: Multiple JOINs, GROUP BY, HAVING, aggregate functions, LEFT JOIN
**Aggregates**: COUNT, SUM, AVG, ROUND
**Filter**: HAVING clause for categories with sales only

---

### Query 7: Complex - Customer Spending Analysis

```sql
SELECT 
    c.customer_id,
    CONCAT(c.first_name, ' ', c.last_name) as customer_name,
    c.email,
    COUNT(o.order_id) as total_orders,
    SUM(o.total_amount) as total_spent,
    AVG(o.total_amount) as avg_order_value,
    MAX(o.order_date) as last_order_date,
    MIN(o.order_date) as first_order_date,
    DATEDIFF(MAX(o.order_date), MIN(o.order_date)) as customer_tenure_days
FROM CUSTOMER c
LEFT JOIN SALES_ORDER o ON c.customer_id = o.customer_id
WHERE o.order_id IS NOT NULL
GROUP BY c.customer_id
ORDER BY total_spent DESC;
```

**Purpose**: Customer lifetime value and purchase patterns
**Demonstrates**: LEFT JOIN with WHERE clause, date functions, complex aggregations
**Business Use**: Identify top customers and retention metrics

---

### Query 8: Complex - Inventory Value by Category

```sql
SELECT 
    c.category_name,
    COUNT(p.product_id) as product_count,
    SUM(i.quantity_on_hand) as total_stock_units,
    SUM(p.unit_price) as category_value_at_unit_price,
    SUM(i.quantity_on_hand * p.unit_price) as total_inventory_value,
    AVG(p.unit_price) as avg_product_price,
    MIN(p.unit_price) as min_product_price,
    MAX(p.unit_price) as max_product_price
FROM CATEGORY c
LEFT JOIN PRODUCT p ON c.category_id = p.category_id
LEFT JOIN INVENTORY i ON p.product_id = i.product_id
GROUP BY c.category_id, c.category_name
ORDER BY total_inventory_value DESC;
```

**Purpose**: Calculate total inventory value by category
**Demonstrates**: Multi-level aggregation, computed columns, MIN/MAX
**Business Use**: Asset valuation, capital allocation analysis

---

## Relational Algebra

### Notation Legend
- **σ** (sigma): Selection (WHERE clause)
- **π** (pi): Projection (SELECT columns)
- **⋈** (join): Natural/Inner Join
- **⟕** (left join): Left Outer Join
- **∪** (union): UNION operator
- **−** (minus): DIFFERENCE (NOT IN)
- **ρ** (rho): Rename

### Query 1: Products Below Reorder Level

```
Result = π(product_id, product_name, reorder_level, quantity_on_hand)
         σ(quantity_on_hand < reorder_level AND category_id IN (1, 3))
         (PRODUCT ⋈ INVENTORY ⋈ CATEGORY)
```

**Steps:**
1. Join PRODUCT with INVENTORY on product_id
2. Join result with CATEGORY on category_id
3. Filter where quantity < reorder_level AND category in (1,3)
4. Project required columns

---

### Query 3: UNION of Electronics and Gym Products

```
Result = π(product_id, product_name, category_name, unit_price)
         σ(category_id = 1)
         (PRODUCT ⋈ CATEGORY)
         
         ∪
         
         π(product_id, product_name, category_name, unit_price)
         σ(category_id = 3)
         (PRODUCT ⋈ CATEGORY)
```

**Algebraic Expression:**
```
(σ(category_id=1) (PRODUCT ⋈ CATEGORY)) 
∪ 
(σ(category_id=3) (PRODUCT ⋈ CATEGORY))
```

---

### Query 4: DIFFERENCE - Products Never Ordered

```
All_Products = π(product_id, product_name, category_name, unit_price)
               (PRODUCT ⋈ CATEGORY ⋈ INVENTORY)

Ordered_Products = π(product_id) (ORDER_ITEM)

Result = All_Products − Ordered_Products
```

**Algebraic Expression:**
```
Result = π(P.product_id, P.product_name, C.category_name, P.unit_price)
         (PRODUCT P ⋈ CATEGORY C ⋈ INVENTORY I)
         −
         π(product_id) (ORDER_ITEM)
```

**Alternative (using LEFT JOIN):**
```
Result = σ(order_item_id IS NULL)
         (PRODUCT ⋈ CATEGORY ⋈ INVENTORY ⟕ ORDER_ITEM)
```

---

### Query 6: Sales Performance Aggregation

```
Result = π_agg(category_name, 
               COUNT(order_item_id) as total_items,
               SUM(quantity) as total_units,
               SUM(quantity * unit_price) as revenue,
               AVG(unit_price) as avg_price)
         GROUP BY(category_id, category_name)
         σ(COUNT(order_item_id) > 0)
         (CATEGORY ⟕ PRODUCT ⟕ ORDER_ITEM)
```

**Breakdown:**
1. Left join CATEGORY with PRODUCT (includes categories with no products)
2. Left join with ORDER_ITEM (includes products with no orders)
3. Group by category
4. Apply aggregate functions
5. Filter groups with HAVING clause

---

### Query 4 (Alternative): DIFFERENCE using LEFT JOIN

```
Result = π(P.product_id, P.product_name)
         σ(oi.order_item_id IS NULL)
         (PRODUCT P ⟕ ORDER_ITEM oi ON P.product_id = oi.product_id)
```

**Advantage over NOT IN:**
- Better performance on large datasets
- Handles NULL values correctly
- More efficient query optimization

---

## Query Optimization

### Indexes

```sql
-- Frequently used lookup indexes
CREATE INDEX idx_product_category ON PRODUCT(category_id);
CREATE INDEX idx_product_supplier ON PRODUCT(supplier_id);
CREATE INDEX idx_inventory_product ON INVENTORY(product_id);
CREATE INDEX idx_order_customer ON SALES_ORDER(customer_id);
CREATE INDEX idx_order_status ON SALES_ORDER(status);
CREATE INDEX idx_orderitem_order ON ORDER_ITEM(order_id);
CREATE INDEX idx_orderitem_product ON ORDER_ITEM(product_id);

-- Composite indexes for common filtering
CREATE INDEX idx_inventory_status ON INVENTORY(product_id, quantity_on_hand);
CREATE INDEX idx_order_date_status ON SALES_ORDER(order_date, status);

-- For sorting operations
CREATE INDEX idx_product_price ON PRODUCT(unit_price DESC);
```

### Query Performance Tips

1. **Use INNER JOIN instead of WHERE conditions when possible**
   ```sql
   -- Better performance
   SELECT * FROM PRODUCT p
   INNER JOIN CATEGORY c ON p.category_id = c.category_id
   
   -- Slower
   SELECT * FROM PRODUCT p, CATEGORY c
   WHERE p.category_id = c.category_id
   ```

2. **Filter early in WHERE clause**
   ```sql
   -- Good: Filter before grouping
   WHERE quantity > 0
   GROUP BY category_id
   
   -- Less efficient: Filter after grouping
   HAVING COUNT(*) > 0
   ```

3. **Use NOT IN only with small sets; prefer LEFT JOIN for large subqueries**
   ```sql
   -- Good for large datasets
   SELECT * FROM PRODUCT p
   LEFT JOIN ORDER_ITEM oi ON p.product_id = oi.product_id
   WHERE oi.product_id IS NULL
   
   -- Avoid for large ORDER_ITEM table
   WHERE p.product_id NOT IN (SELECT product_id FROM ORDER_ITEM)
   ```

4. **Limit result sets**
   ```sql
   LIMIT 100  -- Return only needed rows
   ```

---

## Data Dictionary

### Complete Field Reference

| Table | Field | Type | Nullable | Unique | FK | Default | Check | Notes |
|-------|-------|------|----------|--------|----|---------|----- |-------|
| CATEGORY | category_id | INT | No | Yes | - | AUTO_INCREMENT | - | PK |
| CATEGORY | category_name | VARCHAR(100) | No | Yes | - | - | - | Unique product classifications |
| CATEGORY | description | VARCHAR(255) | Yes | - | - | - | - | Category details |
| SUPPLIER | supplier_id | INT | No | Yes | - | AUTO_INCREMENT | - | PK |
| SUPPLIER | supplier_name | VARCHAR(100) | No | - | - | - | - | Company name |
| SUPPLIER | contact_email | VARCHAR(100) | Yes | Yes | - | - | - | Valid email format |
| SUPPLIER | phone | VARCHAR(20) | Yes | - | - | - | - | Contact number |
| SUPPLIER | address | VARCHAR(255) | Yes | - | - | - | - | Physical location |
| PRODUCT | product_id | INT | No | Yes | - | AUTO_INCREMENT | - | PK |
| PRODUCT | product_name | VARCHAR(100) | No | - | - | - | - | Item name |
| PRODUCT | unit_price | DECIMAL(10,2) | No | - | - | - | ≥ 0 | Selling price (₱) |
| PRODUCT | category_id | INT | No | - | CATEGORY | - | - | FK to category |
| PRODUCT | supplier_id | INT | No | - | SUPPLIER | - | - | FK to supplier |
| PRODUCT | reorder_level | INT | No | - | - | 0 | ≥ 0 | Minimum stock |
| INVENTORY | inventory_id | INT | No | Yes | - | AUTO_INCREMENT | - | PK |
| INVENTORY | product_id | INT | No | - | PRODUCT | - | - | FK to product |
| INVENTORY | quantity_on_hand | INT | Yes | - | - | 0 | - | Current stock |
| INVENTORY | last_updated | DATETIME | No | - | - | CURRENT_TIMESTAMP | - | Timestamp |
| INVENTORY | warehouse_location | VARCHAR(100) | Yes | - | - | - | - | Storage location |
| CUSTOMER | customer_id | INT | No | Yes | - | AUTO_INCREMENT | - | PK |
| CUSTOMER | first_name | VARCHAR(100) | Yes | - | - | - | - | First name |
| CUSTOMER | last_name | VARCHAR(100) | Yes | - | - | - | - | Last name |
| CUSTOMER | email | VARCHAR(100) | Yes | Yes | - | - | - | Unique email |
| CUSTOMER | phone | VARCHAR(20) | Yes | - | - | - | - | Contact number |
| CUSTOMER | address | VARCHAR(255) | Yes | - | - | - | - | Physical address |
| SALES_ORDER | order_id | INT | No | Yes | - | AUTO_INCREMENT | - | PK |
| SALES_ORDER | customer_id | INT | No | - | CUSTOMER | - | - | FK to customer |
| SALES_ORDER | order_date | DATETIME | No | - | - | CURRENT_TIMESTAMP | - | Order creation time |
| SALES_ORDER | status | VARCHAR(50) | No | - | - | - | - | Order state |
| SALES_ORDER | total_amount | DECIMAL(10,2) | Yes | - | - | 0 | - | Order total (₱) |
| ORDER_ITEM | order_item_id | INT | No | Yes | - | AUTO_INCREMENT | - | PK |
| ORDER_ITEM | order_id | INT | No | - | SALES_ORDER | - | - | FK to order |
| ORDER_ITEM | product_id | INT | No | - | PRODUCT | - | - | FK to product |
| ORDER_ITEM | quantity | INT | No | - | - | - | - | Units ordered |
| ORDER_ITEM | unit_price | DECIMAL(10,2) | No | - | - | - | - | Price at order time |

---

## Data Validation Rules

### Application-Level Validation

```
PRODUCT:
  - unit_price: Must be > 0
  - reorder_level: Must be ≥ 0
  - category_id: Must exist in CATEGORY table
  - supplier_id: Must exist in SUPPLIER table

INVENTORY:
  - quantity_on_hand: Should be ≥ 0
  - last_updated: Auto-set to CURRENT_TIMESTAMP

CUSTOMER:
  - email: Must match pattern user@domain.com (validated in Flask)
  - phone: Must be format 09XXXXXXXXX (11 digits, starts with 09)

SALES_ORDER:
  - status: Must be one of (Pending Payment, Processing, Shipped, Delivered, Cancelled)
  - customer_id: Must exist in CUSTOMER table
  - total_amount: Should be ≥ 0

ORDER_ITEM:
  - quantity: Must be > 0
  - unit_price: Must match or be consistent with product price at order time
  - order_id: Must exist in SALES_ORDER table
  - product_id: Must exist in PRODUCT table
```

---

## Backup & Recovery

```sql
-- Backup command (from terminal)
mysqldump -u root -p inventory_db > inventory_backup.sql

-- Restore command
mysql -u root -p inventory_db < inventory_backup.sql

-- Export specific table
mysqldump -u root -p inventory_db PRODUCT > product_backup.sql
```

---

**Last Updated**: May 2026
**Version**: 1.0
**Compatibility**: MySQL 5.7+, InnoDB
