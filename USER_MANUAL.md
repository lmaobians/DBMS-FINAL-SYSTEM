# Inventory Management System - User Manual

## Table of Contents
1. [Getting Started](#getting-started)
2. [Dashboard Overview](#dashboard-overview)
3. [Managing Products](#managing-products)
4. [Managing Categories](#managing-categories)
5. [Managing Suppliers](#managing-suppliers)
6. [Managing Customers](#managing-customers)
7. [Managing Inventory](#managing-inventory)
8. [Managing Orders](#managing-orders)
9. [Reports Module](#reports-module)
10. [SQL Query Demo](#sql-query-demo)

---

## Getting Started

### System Access
1. Ensure Python and MySQL are installed on your system
2. Install required dependencies:
   ```bash
   pip install -r requirements.txt
   ```
3. Start the application:
   ```bash
   python app.py
   ```
4. Open your web browser and navigate to:
   ```
   http://localhost:5000
   ```

### Accessing from Other Devices
To use the system on other devices connected to the same network:

1. Ensure the application is running on the host computer as described above.
2. On the other device, open a web browser.
3. Find the IP address of the host computer (e.g., run `ipconfig` in Command Prompt on Windows and note the IPv4 address).
4. Navigate to `http://<host_ip>:5000` (replace `<host_ip>` with the actual IP address).
5. Note: Ensure both devices are on the same network, and the host's firewall allows connections on port 5000.

### System Navigation
- **Left Sidebar**: Contains main navigation menu
- **Active Page Indicator**: Current page is highlighted in blue with a left border
- **Back Button**: Click on "INVENTORY SYSTEM" header to return to Dashboard
- **Breadcrumb Navigation**: Links available in sidebar for quick access

---

## Dashboard Overview

### Dashboard Components

The **Dashboard** (home page) displays key business metrics:

#### Top Statistics Cards
| Metric | Description |
|--------|-------------|
| **Total Products** | Count of all products in inventory |
| **Total Customers** | Number of registered customers |
| **Sales Orders** | Total number of orders processed |
| **Active Suppliers** | Count of active suppliers |

**How to Use:**
- Click on any card to navigate to that section
- Cards provide quick insights into system data
- Use these metrics to monitor business activity

#### Low Stock Alerts
- **Purpose**: Highlights products running low on inventory
- **Status Levels**:
  - **Critical**: Quantity ≤ 3 units (RED)
  - **Warning**: Quantity ≤ 7 units (YELLOW)
  - **Low**: Quantity > 7 units (BLUE)
- **Action**: Check inventory levels and reorder as needed

#### Quick Analytics
- **Highest Product Price**: Shows the most expensive item
- **Total Inventory Stocks**: Sum of all inventory units
- **Order Completion Rate**: Percentage of delivered orders
- **Customer Satisfaction**: System health indicator

#### Recent System Activity
- **Purpose**: Shows last 5 orders processed
- **Information**: Order ID, Status, Amount, Date
- **Status Badges**:
  - 🟢 **Delivered** - Order completed
  - 🟡 **Pending** - Awaiting payment/processing
  - 🔴 **Cancelled** - Order cancelled
  - 🔵 **Processing** - In progress

---

## Managing Products

### View Products
1. Click **Products** in the sidebar
2. All active products display in a table with:
   - Product ID
   - Product Name
   - Unit Price
   - Category
   - Supplier
   - Reorder Level

### Add Product
1. Click **Products** → Click **+ Add Product** button
2. Fill in the modal form:
   ```
   Product Name: [Enter product name]
   Unit Price: [Enter price in ₱]
   Category: [Select from dropdown]
   Supplier: [Select from dropdown]
   Reorder Level: [Enter minimum stock level]
   ```
3. Click **Add** to save

### Edit Product
1. Click **Products**
2. Click the **✎ (edit icon)** next to the product
3. Modal opens with current data pre-filled
4. Modify the fields as needed
5. Click **Update** to save changes

### Delete Product
1. Click **Products**
2. Click **✕ (delete icon)** next to the product
3. Confirm the deletion when prompted
4. Product is removed from system

### Search Products
1. Click **Products**
2. Use the **Search** box at the top right
3. Type product name to filter in real-time

---

## Managing Categories

### View Categories
1. Click **Categories** in the sidebar
2. All categories display with:
   - Category ID
   - Category Name
   - Description

### Add Category
1. Click **Categories** → Click **+ Add Category**
2. Enter category details:
   ```
   Category Name: [e.g., Electronics]
   Description: [e.g., Electronic devices and accessories]
   ```
3. Click **Add** to save

### Edit Category
1. Click **Categories**
2. Click **✎ (edit icon)** for the category
3. Update the fields
4. Click **Update** to save

### Delete Category
1. Click **Categories**
2. Click **✕ (delete icon)**
3. Confirm deletion

### Available Categories
- **Electronics** - Electronic devices and accessories
- **Office Supplies** - Stationery and office equipment
- **Gym Essentials** - Supplements and gym clothes
- **Makeup** - Cosmetics and makeup products

---

## Managing Suppliers

### View Suppliers
1. Click **Suppliers** in the sidebar
2. Table shows all suppliers with:
   - Supplier ID
   - Supplier Name
   - Contact Email
   - Phone
   - Address

### Add Supplier
1. Click **Suppliers** → Click **+ Add Supplier**
2. Enter supplier information:
   ```
   Supplier Name: [Company name]
   Contact Email: [Email address]
   Phone: [Contact number]
   Address: [Location]
   ```
3. Click **Add**

### Edit Supplier
1. Click **Suppliers**
2. Click **✎ (edit icon)** next to supplier
3. Update information
4. Click **Update**

### Delete Supplier
1. Click **Suppliers**
2. Click **✕ (delete icon)**
3. Confirm deletion

### Sample Suppliers
- **ITech PH** - Electronics supplier
- **National Bookstore** - Office supplies
- **WiseChoice** - Gym essentials
- **Watsons** - Makeup and cosmetics

---

## Managing Customers

### View Customers
1. Click **Customers** in the sidebar
2. Table displays all customers with:
   - Customer ID
   - Full Name (First & Last)
   - Email
   - Phone
   - Address

### Add Customer
1. Click **Customers** → Click **+ Add Customer**
2. Fill in customer form:
   ```
   First Name: [Customer's first name]
   Last Name: [Customer's last name]
   Email: [Valid email address]
   Phone: [09XXXXXXXXX format]
   Address: [Customer location]
   ```
3. Validation Rules:
   - Email must be valid format
   - Phone must start with 09 and have 11 digits total
4. Click **Add**

### Edit Customer
1. Click **Customers**
2. Click **✎ (edit icon)** next to customer
3. Update customer details
4. Click **Update**

### Delete Customer
1. Click **Customers**
2. Click **✕ (delete icon)**
3. Confirm deletion

---

## Managing Inventory

### View Inventory
1. Click **Inventory** in the sidebar
2. Table shows:
   - Inventory ID
   - Product Name
   - Quantity on Hand (current stock)
   - Last Updated Date
   - Warehouse Location

### Add Inventory Record
1. Click **Inventory** → Click **+ Add Inventory**
2. Fill in inventory form:
   ```
   Product ID: [Select product]
   Quantity on Hand: [Number of units]
   Warehouse Location: [Storage location, e.g., "Rack A-1"]
   ```
3. Click **Add**

### Update Inventory
1. Click **Inventory**
2. Click **✎ (edit icon)** next to inventory record
3. Modify quantity and location
4. Automatically updates last_updated timestamp
5. Click **Update**

### Delete Inventory Record
1. Click **Inventory**
2. Click **✕ (delete icon)**
3. Confirm deletion

### Warehouse Locations
Standard location format: `[Section][Rack/Floor]-[Position]`
Examples:
- `Rack A-1` - Section A, Rack 1
- `Rack B-2` - Section B, Rack 2
- `Floor C-1` - Section C, Floor position 1

---

## Managing Orders

### View Orders
1. Click **Orders** in the sidebar
2. Table displays:
   - Order ID
   - Customer Name
   - Order Date
   - Order Status
   - Total Amount (₱)

### Add Order
1. Click **Orders** → Click **+ Add Order**
2. Fill in order form:
   ```
   Customer: [Select from dropdown]
   Status: [Pending Payment / Processing / Shipped / Delivered / Cancelled]
   Total Amount: [Order total in ₱]
   ```
3. Click **Add**

### Edit Order
1. Click **Orders**
2. Click **✎ (edit icon)** next to order
3. Update order details:
   - Change customer
   - Update status
   - Modify total amount
4. Click **Update**

### Delete Order
1. Click **Orders**
2. Click **✕ (delete icon)**
3. Confirm deletion

### Order Status Flow
```
Pending Payment → Processing → Shipped → Delivered
                ↘            ↙
                  Cancelled
```

---

## Reports Module

### Accessing Reports
Click **Reports** in the sidebar to view advanced business analytics.

### Report 1: Expensive Products
**Purpose**: Shows products priced above ₱1000
**Data Displayed**:
- Product Name
- Unit Price

**Use Case**: Identify high-value inventory items

### Report 2: UNION Report (Electronics OR Gym)
**Purpose**: Combines products from two categories using UNION operation
**Data Displayed**:
- Product ID
- Product Name
- Category
- Unit Price

**Use Case**: Compare products across multiple categories

**SQL Concept**: Demonstrates UNION combining two result sets

### Report 3: DIFFERENCE Report (Electronics Not Ordered)
**Purpose**: Shows electronics products never ordered
**Data Displayed**:
- Product ID
- Product Name
- Category
- Unit Price
- Current Stock

**Use Case**: Identify slow-moving inventory

**SQL Concept**: Uses NOT IN for set difference operation

### Report 4: Low Stock Alert
**Purpose**: Products approaching reorder level
**Data Displayed**:
- Product ID
- Product Name
- Category
- Reorder Level
- Current Stock
- Status (CRITICAL/WARNING)

**Status Indicators**:
- 🔴 **CRITICAL**: Below reorder level
- 🟡 **WARNING**: At 1.5x reorder level

**Use Case**: Proactive inventory management

### Report 5: Sales Performance by Category
**Purpose**: Revenue and sales metrics by category
**Data Displayed**:
- Category Name
- Total Items Sold
- Total Quantity
- Total Revenue (₱)
- Average Item Price

**Use Case**: Identify best-selling categories

### Report 6: Customer Spending Analysis
**Purpose**: Top customers by purchase amount
**Data Displayed**:
- Customer Name
- Email
- Total Orders Count
- Total Spent (₱)
- Average Order Value (₱)

**Use Case**: Customer relationship management and retention

---

## SQL Query Demo

### Accessing Query Demo
Click **SQL Demo** in the sidebar to execute predefined SQL queries.

### How to Use Query Demo
1. **Select Query**: Choose from dropdown menu
2. **Execute**: Click "Execute Query" button
3. **View Results**: Results display in formatted table below
4. **Check Row Count**: Shows number of records returned

### Available Queries

#### 1. Products Below Reorder Level (AND)
- **Purpose**: Find products needing reorder
- **Demonstrates**: AND condition in WHERE clause
- **Results**: Product ID, Name, Reorder Level, Current Stock

#### 2. Pending Orders (OR)
- **Purpose**: Find orders awaiting action
- **Demonstrates**: OR condition in WHERE clause
- **Results**: Order ID, Customer Name, Date, Status, Amount

#### 3. Electronics OR Gym Products (UNION)
- **Purpose**: Combine products from multiple categories
- **Demonstrates**: UNION operator
- **Results**: Product ID, Name, Category, Price

#### 4. Products Never Ordered (DIFFERENCE)
- **Purpose**: Identify items with no sales
- **Demonstrates**: NOT IN (DIFFERENCE set operation)
- **Results**: Product ID, Name, Category, Price

#### 5. Expensive Unordered Products (Complex)
- **Purpose**: High-value items not yet sold
- **Demonstrates**: Complex AND/NOT IN/GROUP BY
- **Results**: Product ID, Name, Category, Price, Times Ordered

#### 6. Sales Summary (Complex)
- **Purpose**: Revenue analysis by category
- **Demonstrates**: Multiple JOINs, GROUP BY, aggregates
- **Results**: Category, Items Sold, Quantity, Revenue, Avg Price

#### 7. Customer Spending (Complex)
- **Purpose**: Customer lifetime value analysis
- **Demonstrates**: Aggregation across orders
- **Results**: Customer Name, Orders, Total Spent, Avg Order Value

#### 8. Inventory Value (Complex)
- **Purpose**: Calculate inventory worth by category
- **Demonstrates**: Multi-level aggregation
- **Results**: Category, Product Count, Stock, Inventory Value

### Query Reference Section
Each query has an expandable accordion showing:
- Full SQL statement
- Query purpose
- Data fields returned

**Click accordion headers** to expand and view SQL code.

---

## Tips & Best Practices

### General
- ✅ Use **Dashboard** first to understand system status
- ✅ Check **Low Stock Alerts** regularly to avoid stockouts
- ✅ Use **Reports** for business intelligence and decision-making

### Data Entry
- ✅ Maintain consistent naming conventions
- ✅ Keep email and phone information updated
- ✅ Use proper warehouse location codes
- ✅ Set realistic reorder levels for products

### Inventory Management
- ✅ Update stock levels immediately after receiving goods
- ✅ Check inventory regularly for low stock warnings
- ✅ Use query demo to identify slow-moving items

### Order Processing
- ✅ Update order status as it progresses
- ✅ Keep customer information current
- ✅ Monitor order completion rate

### Reporting
- ✅ Run sales reports weekly to track performance
- ✅ Analyze customer spending to identify high-value clients
- ✅ Monitor inventory value to assess capital allocation

---

## Troubleshooting

### Issue: "Cannot connect to database"
**Solution**: 
- Verify MySQL is running
- Check credentials in `config.py`
- Ensure database is created: `mysql -u root -p inventory_db < database.sql`

### Issue: Form not submitting
**Solution**:
- Ensure all required fields are filled
- Check email format (user@domain.com)
- Check phone format (09XXXXXXXXX)

### Issue: Dashboard showing no data
**Solution**:
- Add products first
- Add customers and orders
- Run sample database setup

### Issue: Query Demo showing no results
**Solution**:
- Select a query from dropdown
- Ensure sample data is loaded
- Check query syntax in accordion reference

---

## Contact & Support

For technical issues or system problems:
1. Check TECHNICAL_DOCUMENTATION.md for database details
2. Review app.py for route definitions
3. Contact system administrator

---

**Last Updated**: May 2026
**Version**: 1.0
**System**: Inventory Management System (IMS)
