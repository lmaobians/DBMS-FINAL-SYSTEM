from flask import Flask, render_template, request, redirect, jsonify, url_for
from flask_mysqldb import MySQL
import config
import json
from datetime import datetime

app = Flask(__name__)

# =========================
# DATABASE CONFIG
# =========================
app.config['MYSQL_HOST'] = config.MYSQL_HOST
app.config['MYSQL_USER'] = config.MYSQL_USER
app.config['MYSQL_PASSWORD'] = config.MYSQL_PASSWORD
app.config['MYSQL_DB'] = config.MYSQL_DB

mysql = MySQL(app)

deleted_cache = {}

TABLE_TRUNCATE_FLOW = {
    'products': ['ORDER_ITEM', 'INVENTORY', 'PRODUCT'],
    'categories': ['ORDER_ITEM', 'INVENTORY', 'PRODUCT', 'CATEGORY'],
    'customers': ['ORDER_ITEM', 'SALES_ORDER', 'CUSTOMER'],
    'suppliers': ['ORDER_ITEM', 'INVENTORY', 'PRODUCT', 'SUPPLIER'],
    'inventory': ['INVENTORY'],
    'orders': ['ORDER_ITEM', 'SALES_ORDER']
}

SQL_TABLE_NAMES = {
    'products': 'PRODUCT',
    'categories': 'CATEGORY',
    'customers': 'CUSTOMER',
    'suppliers': 'SUPPLIER',
    'inventory': 'INVENTORY',
    'orders': 'SALES_ORDER'
}


def fetch_rows(cursor, query, params=None):
    cursor.execute(query, params or ())
    rows = cursor.fetchall()
    columns = [desc[0] for desc in cursor.description]
    return rows, columns


def store_snapshot(key, snapshots):
    deleted_cache[key] = snapshots


def restore_snapshot(key):
    return deleted_cache.pop(key, None)


def truncate_tables(tables):
    cur = mysql.connection.cursor()
    cur.execute("SET FOREIGN_KEY_CHECKS=0")
    for table in tables:
        cur.execute(f"TRUNCATE TABLE {table}")
    cur.execute("SET FOREIGN_KEY_CHECKS=1")
    mysql.connection.commit()
    cur.close()


def restore_rows(table, rows, columns):
    if not rows:
        return
    cur = mysql.connection.cursor()
    column_list = ', '.join(columns)
    placeholders = ', '.join(['%s'] * len(columns))
    insert_sql = f"INSERT INTO {table} ({column_list}) VALUES ({placeholders})"
    for row in rows:
        cur.execute(insert_sql, row)
    cur.execute("SET FOREIGN_KEY_CHECKS=1")
    mysql.connection.commit()
    cur.close()


def capture_truncate_snapshot(section):
    sequence = TABLE_TRUNCATE_FLOW.get(section, [])
    snapshots = {}
    cur = mysql.connection.cursor()

    for table in sequence:
        rows, columns = fetch_rows(cur, f"SELECT * FROM {table}")
        snapshots[table] = {'rows': rows, 'columns': columns}

    cur.close()
    return snapshots


def restore_truncate_snapshot(section):
    snapshots = restore_snapshot(section)
    if not snapshots:
        return False

    # restore parents first, then children
    sequence = TABLE_TRUNCATE_FLOW.get(section, [])
    restore_order = list(reversed(sequence))

    for table in restore_order:
        snapshot = snapshots.get(table)
        if snapshot:
            restore_rows(table, snapshot['rows'], snapshot['columns'])

    return True


def sync_order_totals():
    cur = mysql.connection.cursor()
    cur.execute("""
        UPDATE SALES_ORDER so
        LEFT JOIN (
            SELECT order_id, SUM(quantity * unit_price) AS total_amount
            FROM ORDER_ITEM
            GROUP BY order_id
        ) oi ON so.order_id = oi.order_id
        SET so.total_amount = COALESCE(oi.total_amount, 0)
    """)
    mysql.connection.commit()
    cur.close()


def calculate_order_total(order_id, cur=None):
    own_cursor = cur is None
    if own_cursor:
        cur = mysql.connection.cursor()

    cur.execute(
        "SELECT COALESCE(SUM(quantity * unit_price), 0) FROM ORDER_ITEM WHERE order_id = %s",
        (order_id,)
    )
    total = float(cur.fetchone()[0] or 0)

    if own_cursor:
        cur.close()

    return total


@app.route('/truncate/<string:section>')
def truncate_section(section):
    if section not in TABLE_TRUNCATE_FLOW:
        return redirect('/')

    snapshots = capture_truncate_snapshot(section)
    store_snapshot(section, snapshots)
    truncate_tables(TABLE_TRUNCATE_FLOW[section])

    undo_url = url_for('undo_delete', section=section)
    return redirect(f"{url_for(section)}?success=Records deleted successfully.&undo_url={undo_url}")


@app.route('/undo_delete/<string:section>')
def undo_delete(section):
    if section not in TABLE_TRUNCATE_FLOW:
        return redirect('/')

    restored = restore_truncate_snapshot(section)
    if restored:
        return redirect(f"{url_for(section)}?success=Restore completed successfully.")

    return redirect(f"{url_for(section)}?error=Nothing to restore.")


# =========================
# HOME / DASHBOARD
# =========================
@app.route('/')
def index():

    cur = mysql.connection.cursor()

    # TOTAL PRODUCTS
    cur.execute("SELECT COUNT(*) FROM PRODUCT")
    total_products = cur.fetchone()[0]

    # TOTAL CUSTOMERS
    cur.execute("SELECT COUNT(*) FROM CUSTOMER")
    total_customers = cur.fetchone()[0]

    # TOTAL ORDERS
    cur.execute("SELECT COUNT(*) FROM SALES_ORDER")
    total_orders = cur.fetchone()[0]

    # TOTAL SUPPLIERS
    cur.execute("SELECT COUNT(*) FROM SUPPLIER")
    total_suppliers = cur.fetchone()[0]

    # LOW STOCK PRODUCTS
    cur.execute("""
        SELECT 
            p.product_name,
            i.quantity_on_hand,
            p.reorder_level
        FROM PRODUCT p
        JOIN INVENTORY i
            ON p.product_id = i.product_id
        WHERE i.quantity_on_hand <= p.reorder_level
        ORDER BY i.quantity_on_hand ASC
        LIMIT 5
    """)

    low_stock = cur.fetchall()

    cur.execute("""
        SELECT COUNT(*)
        FROM PRODUCT p
        JOIN INVENTORY i
            ON p.product_id = i.product_id
        WHERE i.quantity_on_hand <= p.reorder_level
    """)
    low_stock_count = cur.fetchone()[0] or 0

    cur.execute("""
        SELECT p.product_name,
               COALESCE(i.quantity_on_hand, 0) AS quantity_on_hand
        FROM PRODUCT p
        LEFT JOIN INVENTORY i
            ON p.product_id = i.product_id
        ORDER BY p.product_name
    """)
    stock_levels = cur.fetchall()

    # HIGHEST PRODUCT PRICE
    cur.execute("""
        SELECT MAX(unit_price)
        FROM PRODUCT
    """)

    highest_price = cur.fetchone()[0]

    if highest_price is None:
        highest_price = 0

    # TOTAL INVENTORY STOCKS
    cur.execute("""
        SELECT SUM(quantity_on_hand)
        FROM INVENTORY
    """)

    inventory_total = cur.fetchone()[0]

    if inventory_total is None:
        inventory_total = 0

    # ORDER COMPLETION RATE
    cur.execute("""
        SELECT COUNT(*)
        FROM SALES_ORDER
        WHERE status = 'Delivered'
    """)

    delivered_orders = cur.fetchone()[0]

    completion_rate = 0

    if total_orders > 0:
        completion_rate = round(
            (delivered_orders / total_orders) * 100
        )

    # RECENT ORDERS / ACTIVITY
    cur.execute("""
        SELECT 
            order_id,
            status,
            total_amount,
            order_date
        FROM SALES_ORDER
        ORDER BY order_date DESC
        LIMIT 5
    """)

    recent_orders = cur.fetchall()

    cur.close()

    return render_template(
        'index.html',

        total_products=total_products,
        total_customers=total_customers,
        total_orders=total_orders,
        total_suppliers=total_suppliers,

        low_stock=low_stock,
        low_stock_count=low_stock_count,
        stock_levels=stock_levels,

        highest_price=highest_price,
        inventory_total=inventory_total,
        completion_rate=completion_rate,

        recent_orders=recent_orders
    )
# =========================
# PRODUCTS 
# =========================

@app.route('/products')
def products():
    success_message = request.args.get('success')
    error_message = request.args.get('error')
    undo_url = request.args.get('undo_url')

    cur = mysql.connection.cursor()

    cur.execute("""
        SELECT 
            p.product_id,
            p.product_name,
            p.unit_price,
            c.category_name,
            s.supplier_name,
            p.reorder_level,
            p.category_id,
            p.supplier_id
        FROM PRODUCT p
        JOIN CATEGORY c ON p.category_id = c.category_id
        JOIN SUPPLIER s ON p.supplier_id = s.supplier_id
    """)
    products_data = cur.fetchall()

    cur.execute("SELECT category_id, category_name FROM CATEGORY ORDER BY category_name")
    categories_data = cur.fetchall()

    cur.execute("SELECT supplier_id, supplier_name FROM SUPPLIER ORDER BY supplier_name")
    suppliers_data = cur.fetchall()

    cur.close()

    return render_template(
        'products.html',
        products=products_data,
        categories=categories_data,
        suppliers=suppliers_data,
        success_message=success_message,
        error_message=error_message,
        undo_url=undo_url
    )

#add product

@app.route('/add_product', methods=['POST'])
def add_product():
    d = request.form
    cur = mysql.connection.cursor()

    cur.execute("""
        INSERT INTO PRODUCT
        (product_name, unit_price, category_id, supplier_id, reorder_level)
        VALUES (%s,%s,%s,%s,%s)
    """, (
        d['product_name'],
        d['unit_price'],
        d['category_id'],
        d['supplier_id'],
        d['reorder_level']
    ))

    mysql.connection.commit()
    cur.close()

    return redirect('/products')

#update product

@app.route('/update_product', methods=['POST'])
def update_product():
    d = request.form
    cur = mysql.connection.cursor()

    cur.execute("""
        UPDATE PRODUCT
        SET product_name=%s,
            unit_price=%s,
            category_id=%s,
            supplier_id=%s,
            reorder_level=%s
        WHERE product_id=%s
    """, (
        d['product_name'],
        d['unit_price'],
        d['category_id'],
        d['supplier_id'],
        d['reorder_level'],
        d['id']
    ))

    mysql.connection.commit()
    cur.close()

    return redirect('/products')

#delete product

@app.route('/delete_product/<int:id>')
def delete_product(id):
    cur = mysql.connection.cursor()

    cur.execute("DELETE FROM PRODUCT WHERE product_id=%s", (id,))

    mysql.connection.commit()
    cur.close()

    return redirect('/products')

# =========================
# CATEGORIES
# =========================
#read categories
@app.route('/categories')
def categories():
    success_message = request.args.get('success')
    error_message = request.args.get('error')
    undo_url = request.args.get('undo_url')

    cur = mysql.connection.cursor()
    cur.execute("SELECT * FROM CATEGORY")
    data = cur.fetchall()
    cur.close()
    return render_template(
        'categories.html',
        categories=data,
        success_message=success_message,
        error_message=error_message,
        undo_url=undo_url
    )

#create category
@app.route('/add_category', methods=['POST'])
def add_category():
    d = request.form
    cur = mysql.connection.cursor()

    cur.execute("""
        INSERT INTO CATEGORY (category_name, description)
        VALUES (%s, %s)
    """, (d['category_name'], d['description']))

    mysql.connection.commit()
    cur.close()
    return redirect('/categories')

#update category
@app.route('/update_category', methods=['POST'])
def update_category():
    d = request.form
    cur = mysql.connection.cursor()

    cur.execute("""
        UPDATE CATEGORY
        SET category_name=%s,
            description=%s
        WHERE category_id=%s
    """, (
        d['category_name'],
        d['description'],
        d['id']
    ))

    mysql.connection.commit()
    cur.close()
    return redirect('/categories')

#delete category
@app.route('/delete_category/<int:id>')
def delete_category(id):
    cur = mysql.connection.cursor()
    cur.execute("DELETE FROM CATEGORY WHERE category_id=%s", (id,))
    mysql.connection.commit()
    cur.close()
    return redirect('/categories')

# =========================
# CUSTOMERS
# =========================

import re
from flask import request, redirect, render_template

EMAIL_REGEX = r'^[^@\s]+@[^@\s]+\.[^@\s]+$'
PHONE_REGEX = r'^09\d{9}$'


# READ
@app.route('/customers')
def customers():
    success_message = request.args.get('success')
    error_message = request.args.get('error')
    undo_url = request.args.get('undo_url')

    cur = mysql.connection.cursor()
    cur.execute("SELECT * FROM CUSTOMER")
    data = cur.fetchall()
    cur.close()

    return render_template(
        'customers.html',
        customers=data,
        success_message=success_message,
        error_message=error_message,
        undo_url=undo_url
    )


# CREATE
@app.route('/add_customer', methods=['POST'])
def add_customer():

    d = request.form

    # EMAIL VALIDATION
    if not re.match(EMAIL_REGEX, d['email']):
        return redirect('/customers?error=Invalid email format')

    # PHONE VALIDATION
    if not re.match(PHONE_REGEX, d['phone']):
        return redirect('/customers?error=Invalid phone format')

    cur = mysql.connection.cursor()

    cur.execute("""
        INSERT INTO CUSTOMER
        (first_name, last_name, email, phone, address)
        VALUES (%s,%s,%s,%s,%s)
    """, (
        d['first_name'],
        d['last_name'],
        d['email'],
        d['phone'],
        d['address']
    ))

    mysql.connection.commit()
    cur.close()

    return redirect('/customers?success=Customer added successfully')


# UPDATE
@app.route('/edit_customer', methods=['POST'])
def edit_customer():

    d = request.form

    # EMAIL VALIDATION
    if not re.match(EMAIL_REGEX, d['email']):
        return redirect('/customers?error=Invalid email format')

    # PHONE VALIDATION
    if not re.match(PHONE_REGEX, d['phone']):
        return redirect('/customers?error=Invalid phone format')

    cur = mysql.connection.cursor()

    cur.execute("""
        UPDATE CUSTOMER
        SET first_name=%s,
            last_name=%s,
            email=%s,
            phone=%s,
            address=%s
        WHERE customer_id=%s
    """, (
        d['first_name'],
        d['last_name'],
        d['email'],
        d['phone'],
        d['address'],
        d['id']
    ))

    mysql.connection.commit()
    cur.close()

    return redirect('/customers?success=Customer updated successfully')


# DELETE
@app.route('/delete_customer/<int:id>')
def delete_customer(id):

    cur = mysql.connection.cursor()

    cur.execute(
        "DELETE FROM CUSTOMER WHERE customer_id=%s",
        (id,)
    )

    mysql.connection.commit()
    cur.close()

    return redirect('/customers?success=Customer deleted successfully')

# =========================
# SUPPLIERS 
# =========================

#create supplier
@app.route('/add_supplier', methods=['POST'])
def add_supplier():
    d = request.form
    cur = mysql.connection.cursor()

    cur.execute("""
        INSERT INTO SUPPLIER
        (supplier_name, contact_email, phone, address)
        VALUES (%s,%s,%s,%s)
    """, (
        d['supplier_name'],
        d['contact_email'],
        d['phone'],
        d['address']
    ))

    mysql.connection.commit()
    cur.close()
    return redirect('/suppliers?success=Supplier added successfully')

#read supplier
@app.route('/suppliers')
def suppliers():
    success_message = request.args.get('success')
    error_message = request.args.get('error')
    undo_url = request.args.get('undo_url')

    cur = mysql.connection.cursor()
    cur.execute("SELECT * FROM SUPPLIER")
    data = cur.fetchall()
    cur.close()
    return render_template(
        'suppliers.html',
        suppliers=data,
        success_message=success_message,
        error_message=error_message,
        undo_url=undo_url
    )

#update supplier
@app.route('/update_supplier', methods=['POST'])
def update_supplier():
    d = request.form
    cur = mysql.connection.cursor()

    cur.execute("""
        UPDATE SUPPLIER
        SET supplier_name=%s,
            contact_email=%s,
            phone=%s,
            address=%s
        WHERE supplier_id=%s
    """, (
        d['supplier_name'],
        d['contact_email'],
        d['phone'],
        d['address'],
        d['id']
    ))

    mysql.connection.commit()
    cur.close()
    return redirect('/suppliers?success=Supplier updated successfully')

#delete supplier
@app.route('/delete_supplier/<int:id>')
def delete_supplier(id):
    cur = mysql.connection.cursor()
    cur.execute("DELETE FROM SUPPLIER WHERE supplier_id=%s", (id,))
    mysql.connection.commit()
    cur.close()
    return redirect('/suppliers?success=Supplier deleted successfully')

# =========================
# INVENTORY 
# =========================

#read inventory
@app.route('/inventory')
def inventory():
    success_message = request.args.get('success')
    error_message = request.args.get('error')
    undo_url = request.args.get('undo_url')

    cur = mysql.connection.cursor()

    cur.execute("""
        SELECT 
            i.inventory_id,
            p.product_name,
            i.quantity_on_hand,
            i.last_updated,
            i.warehouse_location,
            i.product_id,
            p.reorder_level
        FROM INVENTORY i
        JOIN PRODUCT p ON i.product_id = p.product_id
    """)
    inventory_data = cur.fetchall()

    cur.execute("SELECT product_id, product_name FROM PRODUCT ORDER BY product_name")
    products_data = cur.fetchall()

    cur.close()

    return render_template(
        'inventory.html',
        inventory=inventory_data,
        products=products_data,
        success_message=success_message,
        error_message=error_message,
        undo_url=undo_url
    )

#create inventory
@app.route('/add_inventory', methods=['POST'])
def add_inventory():
    d = request.form
    cur = mysql.connection.cursor()

    cur.execute("""
        INSERT INTO INVENTORY
        (product_id, quantity_on_hand, last_updated, warehouse_location)
        VALUES (%s, %s, CURDATE(), %s)
    """, (
        d['product_id'],
        d['quantity_on_hand'],
        d['warehouse_location']
    ))

    mysql.connection.commit()
    cur.close()
    return redirect('/inventory')

#update inventory
@app.route('/update_inventory', methods=['POST'])
def update_inventory():
    d = request.form
    cur = mysql.connection.cursor()

    cur.execute("""
        UPDATE INVENTORY
        SET quantity_on_hand=%s,
            warehouse_location=%s,
            last_updated=CURDATE()
        WHERE inventory_id=%s
    """, (
        d['quantity_on_hand'],
        d['warehouse_location'],
        d['id']
    ))

    mysql.connection.commit()
    cur.close()
    return redirect('/inventory')

#delete inventory
@app.route('/delete_inventory/<int:id>')
def delete_inventory(id):
    cur = mysql.connection.cursor()
    cur.execute("DELETE FROM INVENTORY WHERE inventory_id=%s", (id,))
    mysql.connection.commit()
    cur.close()
    return redirect('/inventory')

# =========================
# ORDERS 
# =========================

@app.route('/orders')
def orders():
    success_message = request.args.get('success')
    error_message = request.args.get('error')
    undo_url = request.args.get('undo_url')

    cur = mysql.connection.cursor()
    sync_order_totals()

    # Orders + customer name + computed total from related line items
    cur.execute("""
        SELECT 
            o.order_id,
            c.first_name,
            c.last_name,
            o.order_date,
            o.status,
            COALESCE(SUM(oi.quantity * oi.unit_price), 0) AS total_amount,
            o.customer_id
        FROM SALES_ORDER o
        JOIN CUSTOMER c ON o.customer_id = c.customer_id
        LEFT JOIN ORDER_ITEM oi ON oi.order_id = o.order_id
        GROUP BY o.order_id, c.first_name, c.last_name, o.order_date, o.status, o.customer_id
        ORDER BY o.order_date ASC, o.order_id ASC
    """)

    orders_data = cur.fetchall()

    # ALSO FETCH CUSTOMERS FOR DROPDOWN
    cur.execute("""
        SELECT customer_id, first_name, last_name
        FROM CUSTOMER
        ORDER BY first_name, last_name
    """)
    customers_data = cur.fetchall()

    cur.execute("""
        SELECT p.product_id,
               p.product_name,
               p.unit_price,
               COALESCE(i.quantity_on_hand, 0) as quantity_on_hand,
               COALESCE(p.reorder_level, 0) as reorder_level
        FROM PRODUCT p
        LEFT JOIN INVENTORY i ON p.product_id = i.product_id
        ORDER BY p.product_name
    """)
    products_data = cur.fetchall()

    cur.close()

    return render_template(
        'orders.html',
        orders=orders_data,
        customers=customers_data,
        products=products_data,
        success_message=success_message,
        error_message=error_message,
        undo_url=undo_url
    )


# VIEW ORDER DETAILS
@app.route('/view_order/<int:id>')
def view_order(id):
    cur = mysql.connection.cursor()

    cur.execute("""
        SELECT o.order_id,
               CONCAT(c.first_name, ' ', c.last_name) AS customer_name,
               o.order_date,
               o.status,
               COALESCE(SUM(oi.quantity * oi.unit_price), 0) AS total_amount
        FROM SALES_ORDER o
        JOIN CUSTOMER c ON o.customer_id = c.customer_id
        LEFT JOIN ORDER_ITEM oi ON oi.order_id = o.order_id
        WHERE o.order_id = %s
        GROUP BY o.order_id, c.first_name, c.last_name, o.order_date, o.status
    """, (id,))
    order_data = cur.fetchone()

    cur.execute("""
        SELECT oi.order_item_id,
               oi.product_id,
               p.product_name,
               oi.quantity,
               oi.unit_price,
               oi.quantity * oi.unit_price AS amount
        FROM ORDER_ITEM oi
        JOIN PRODUCT p ON oi.product_id = p.product_id
        WHERE oi.order_id = %s
    """, (id,))
    line_items = cur.fetchall()

    cur.close()

    if not order_data:
        return jsonify({'error': 'Order not found'}), 404

    order = {
        'order_id': order_data[0],
        'customer_name': order_data[1],
        'order_date': order_data[2].strftime('%Y-%m-%d'),
        'status': order_data[3],
        'total_amount': float(order_data[4])
    }

    items = [
        {
            'product_id': item[1],
            'product_name': item[2],
            'quantity': item[3],
            'unit_price': float(item[4]),
            'amount': float(item[5])
        }
        for item in line_items
    ]

    return jsonify(order=order, items=items)


# CREATE ORDER
@app.route('/add_order', methods=['POST'])
def add_order():
    d = request.form
    product_ids = request.form.getlist('product_id[]')
    quantities = request.form.getlist('quantity[]')

    if not product_ids:
        return redirect('/orders?error=Please add at least one order item.')

    order_items = []
    total_amount = 0.0
    cur = mysql.connection.cursor()

    for product_id, qty in zip(product_ids, quantities):
        if not product_id or not qty:
            continue

        quantity = int(qty)
        if quantity <= 0:
            continue

        cur.execute("""
            SELECT p.unit_price,
                   COALESCE(i.quantity_on_hand, 0) AS quantity_on_hand
            FROM PRODUCT p
            LEFT JOIN INVENTORY i ON p.product_id = i.product_id
            WHERE p.product_id = %s
        """, (product_id,))
        row = cur.fetchone()

        if not row:
            cur.close()
            return redirect('/orders?error=Invalid product selected.')

        unit_price = float(row[0])
        stock = int(row[1])

        if stock < quantity:
            cur.close()
            return redirect('/orders?error=Insufficient stock available.')

        order_items.append((product_id, quantity, unit_price))
        total_amount += quantity * unit_price

    if not order_items:
        cur.close()
        return redirect('/orders?error=Please add valid order item details.')

    order_date = d.get('order_date') or datetime.now().strftime('%Y-%m-%d %H:%M:%S')

    cur.execute("""
        INSERT INTO SALES_ORDER
        (customer_id, order_date, status, total_amount)
        VALUES (%s, %s, %s, %s)
    """, (
        d.get('customer_id'),
        order_date,
        d.get('status'),
        total_amount
    ))
    order_id = cur.lastrowid

    for product_id, quantity, price in order_items:
        cur.execute("""
            INSERT INTO ORDER_ITEM
            (order_id, product_id, quantity, unit_price)
            VALUES (%s, %s, %s, %s)
        """, (
            order_id,
            product_id,
            quantity,
            price
        ))

        cur.execute("""
            UPDATE INVENTORY
            SET quantity_on_hand = quantity_on_hand - %s,
                last_updated = NOW()
            WHERE product_id = %s
        """, (
            quantity,
            product_id
        ))

    mysql.connection.commit()
    cur.close()

    return redirect('/orders?success=Order created successfully.')


# UPDATE ORDER
@app.route('/update_order', methods=['POST'])
def update_order():

    try:

        d = request.form
        order_id = d.get('id')

        product_ids = request.form.getlist('product_id[]')
        quantities = request.form.getlist('quantity[]')

        if not product_ids:
            return redirect('/orders?error=Please add at least one order item.')

        cur = mysql.connection.cursor()

        # =====================================
        # RESTORE OLD INVENTORY
        # =====================================

        cur.execute("""
            SELECT product_id, quantity
            FROM ORDER_ITEM
            WHERE order_id = %s
        """, (order_id,))

        old_items = cur.fetchall()

        for item in old_items:

            old_product_id = item[0]
            old_quantity = item[1]

            cur.execute("""
                UPDATE INVENTORY
                SET quantity_on_hand = quantity_on_hand + %s,
                    last_updated = NOW()
                WHERE product_id = %s
            """, (
                old_quantity,
                old_product_id
            ))

        # =====================================
        # DELETE OLD ORDER ITEMS
        # =====================================

        cur.execute("""
            DELETE FROM ORDER_ITEM
            WHERE order_id = %s
        """, (order_id,))

        # =====================================
        # PROCESS NEW ITEMS
        # =====================================

        total_amount = 0

        for product_id, qty in zip(product_ids, quantities):

            if not product_id or not qty:
                continue

            quantity = int(qty)

            if quantity <= 0:
                continue

            # GET PRODUCT PRICE + STOCK

            cur.execute("""
                SELECT p.unit_price,
                       COALESCE(i.quantity_on_hand, 0)
                FROM PRODUCT p
                LEFT JOIN INVENTORY i
                    ON p.product_id = i.product_id
                WHERE p.product_id = %s
            """, (product_id,))

            row = cur.fetchone()

            if not row:
                mysql.connection.rollback()
                cur.close()
                return redirect('/orders?error=Invalid product selected.')

            unit_price = float(row[0])
            stock = int(row[1])

            if stock < quantity:
                mysql.connection.rollback()
                cur.close()
                return redirect('/orders?error=Insufficient stock available.')

            # INSERT NEW ORDER ITEM

            cur.execute("""
                INSERT INTO ORDER_ITEM
                (
                    order_id,
                    product_id,
                    quantity,
                    unit_price
                )
                VALUES (%s,%s,%s,%s)
            """, (
                order_id,
                product_id,
                quantity,
                unit_price
            ))

            # DEDUCT INVENTORY

            cur.execute("""
                UPDATE INVENTORY
                SET quantity_on_hand = quantity_on_hand - %s,
                    last_updated = NOW()
                WHERE product_id = %s
            """, (
                quantity,
                product_id
            ))

            total_amount += quantity * unit_price

        # =====================================
        # UPDATE SALES ORDER
        # =====================================

        cur.execute("""
            UPDATE SALES_ORDER
            SET customer_id = %s,
                order_date = %s,
                status = %s,
                total_amount = %s
            WHERE order_id = %s
        """, (
            d.get('customer_id'),
            d.get('order_date'),
            d.get('status'),
            total_amount,
            order_id
        ))

        mysql.connection.commit()
        cur.close()

        return redirect('/orders?success=Order updated successfully.')

    except Exception as e:

        mysql.connection.rollback()

        return redirect(f'/orders?error={str(e)}')

# DELETE ORDER
@app.route('/delete_order/<int:id>')
def delete_order(id):

    try:

        cur = mysql.connection.cursor()

        # =====================================
        # CHECK IF ORDER EXISTS
        # =====================================

        cur.execute("""
            SELECT order_id
            FROM SALES_ORDER
            WHERE order_id = %s
        """, (id,))

        order_exists = cur.fetchone()

        if not order_exists:
            cur.close()
            return redirect('/orders?error=Order not found.')

        # =====================================
        # GET ORDER ITEMS
        # =====================================

        cur.execute("""
            SELECT product_id, quantity
            FROM ORDER_ITEM
            WHERE order_id = %s
        """, (id,))

        items = cur.fetchall()

        # =====================================
        # RESTORE INVENTORY
        # =====================================

        for item in items:

            product_id = item[0]
            quantity = item[1]

            cur.execute("""
                UPDATE INVENTORY
                SET quantity_on_hand = quantity_on_hand + %s,
                    last_updated = NOW()
                WHERE product_id = %s
            """, (
                quantity,
                product_id
            ))

        # =====================================
        # DELETE ORDER ITEMS
        # =====================================

        cur.execute("""
            DELETE FROM ORDER_ITEM
            WHERE order_id = %s
        """, (id,))

        # =====================================
        # DELETE SALES ORDER
        # =====================================

        cur.execute("""
            DELETE FROM SALES_ORDER
            WHERE order_id = %s
        """, (id,))

        mysql.connection.commit()
        cur.close()

        return redirect('/orders?success=Order deleted successfully.')

    except Exception as e:

        mysql.connection.rollback()

        return redirect(f'/orders?error={str(e)}')

# =========================
# REPORTS
# =========================

@app.route('/reports')
def reports():
    cur = mysql.connection.cursor()

    # Report 1: Expensive Products
    cur.execute("SELECT product_name, unit_price FROM PRODUCT WHERE unit_price > 1000 ORDER BY unit_price DESC")
    expensive_products = cur.fetchall()

    # Report 2: UNION - Products from Electronics OR Gym Essentials
    cur.execute("""
        SELECT DISTINCT p.product_id, p.product_name, c.category_name, p.unit_price
        FROM PRODUCT p
        JOIN CATEGORY c ON p.category_id = c.category_id
        WHERE c.category_id = 1

        UNION

        SELECT DISTINCT p.product_id, p.product_name, c.category_name, p.unit_price
        FROM PRODUCT p
        JOIN CATEGORY c ON p.category_id = c.category_id
        WHERE c.category_id = 3
        ORDER BY product_name
    """)
    union_report = cur.fetchall()

    # Report 3: DIFFERENCE - Electronics products NOT ordered
    cur.execute("""
        SELECT p.product_id, p.product_name, c.category_name, p.unit_price, i.quantity_on_hand
        FROM PRODUCT p
        JOIN CATEGORY c ON p.category_id = c.category_id
        JOIN INVENTORY i ON p.product_id = i.product_id
        WHERE p.category_id = 1
        AND p.product_id NOT IN (SELECT DISTINCT product_id FROM ORDER_ITEM)
        ORDER BY p.product_name
    """)
    difference_report = cur.fetchall()

    # Report 4: Complex - Low Stock Alert (AND conditions)
    cur.execute("""
        SELECT p.product_id, p.product_name, c.category_name, p.reorder_level, i.quantity_on_hand,
               CASE 
                   WHEN i.quantity_on_hand < p.reorder_level THEN 'CRITICAL'
                   WHEN i.quantity_on_hand <= p.reorder_level * 1.5 THEN 'WARNING'
                   ELSE 'OK'
               END as status
        FROM PRODUCT p
        JOIN CATEGORY c ON p.category_id = c.category_id
        JOIN INVENTORY i ON p.product_id = i.product_id
        WHERE i.quantity_on_hand <= p.reorder_level * 1.5
        ORDER BY i.quantity_on_hand ASC
    """)
    low_stock_report = cur.fetchall()

    # Report 5: Complex - Sales Performance
    cur.execute("""
        SELECT c.category_name, COUNT(oi.order_item_id) as total_items_sold,
               SUM(oi.quantity) as total_quantity, 
               SUM(oi.quantity * oi.unit_price) as total_revenue,
               AVG(oi.unit_price) as avg_item_price
        FROM CATEGORY c
        LEFT JOIN PRODUCT p ON c.category_id = p.category_id
        LEFT JOIN ORDER_ITEM oi ON p.product_id = oi.product_id
        GROUP BY c.category_id, c.category_name
        HAVING COUNT(oi.order_item_id) > 0
        ORDER BY total_revenue DESC
    """)
    sales_performance = cur.fetchall()

    # Report 6: Complex - Customer Spending Analysis
    cur.execute("""
        SELECT CONCAT(c.first_name, ' ', c.last_name) as customer_name, c.email,
               COUNT(o.order_id) as total_orders, 
               SUM(o.total_amount) as total_spent,
               AVG(o.total_amount) as avg_order_value
        FROM CUSTOMER c
        LEFT JOIN SALES_ORDER o ON c.customer_id = o.customer_id
        WHERE o.order_id IS NOT NULL
        GROUP BY c.customer_id
        ORDER BY total_spent DESC
    """)
    customer_analysis = cur.fetchall()

    cur.close()

    return render_template(
        'reports.html',
        expensive_products=expensive_products,
        union_report=union_report,
        difference_report=difference_report,
        low_stock_report=low_stock_report,
        sales_performance=sales_performance,
        customer_analysis=customer_analysis
    )

# =========================
# OTHER PAGES
# =========================

@app.route('/query_demo', methods=['GET', 'POST'])
def query_demo():
    results = None
    query_title = None
    error = None
    selected_query = None
    
    # Predefined queries
    queries = {
        'low_stock': {
            'title': 'Products Below Reorder Level (AND condition)',
            'query': '''
SELECT p.product_id, p.product_name, p.reorder_level, i.quantity_on_hand
FROM PRODUCT p
JOIN INVENTORY i ON p.product_id = i.product_id
WHERE i.quantity_on_hand < p.reorder_level
AND p.category_id IN (1, 3)
ORDER BY i.quantity_on_hand ASC
            '''
        },
        'pending_orders': {
            'title': 'Orders with Status Pending or Processing (OR condition)',
            'query': '''
SELECT o.order_id, CONCAT(c.first_name, ' ', c.last_name) as customer_name, 
       o.order_date, o.status, o.total_amount
FROM SALES_ORDER o
JOIN CUSTOMER c ON o.customer_id = c.customer_id
WHERE o.status = 'Pending Payment'
OR o.status = 'Processing'
ORDER BY o.order_date DESC
            '''
        },
        'union_categories': {
            'title': 'Products from Electronics OR Gym (UNION)',
            'query': '''
SELECT DISTINCT p.product_id, p.product_name, c.category_name
FROM PRODUCT p
JOIN CATEGORY c ON p.category_id = c.category_id
WHERE c.category_id = 1

UNION

SELECT DISTINCT p.product_id, p.product_name, c.category_name
FROM PRODUCT p
JOIN CATEGORY c ON p.category_id = c.category_id
WHERE c.category_id = 3
ORDER BY product_name
            '''
        },
        'not_ordered': {
            'title': 'Products Never Ordered (DIFFERENCE using NOT IN)',
            'query': '''
SELECT p.product_id, p.product_name, c.category_name, p.unit_price
FROM PRODUCT p
JOIN CATEGORY c ON p.category_id = c.category_id
WHERE p.product_id NOT IN (
    SELECT DISTINCT oi.product_id FROM ORDER_ITEM oi
)
ORDER BY p.product_name
            '''
        },
        'expensive_no_orders': {
            'title': 'Expensive Products That Were Never Ordered (Complex)',
            'query': '''
SELECT p.product_id, p.product_name, c.category_name, p.unit_price, 
       COUNT(oi.order_item_id) as times_ordered
FROM PRODUCT p
JOIN CATEGORY c ON p.category_id = c.category_id
LEFT JOIN ORDER_ITEM oi ON p.product_id = oi.product_id
WHERE p.unit_price > 1000
AND p.product_id NOT IN (SELECT DISTINCT product_id FROM ORDER_ITEM)
GROUP BY p.product_id
ORDER BY p.unit_price DESC
            '''
        },
        'sales_summary': {
            'title': 'Sales Summary with Complex Conditions',
            'query': '''
SELECT c.category_name, COUNT(oi.order_item_id) as items_sold,
       SUM(oi.quantity) as total_quantity, SUM(oi.quantity * oi.unit_price) as revenue
FROM CATEGORY c
LEFT JOIN PRODUCT p ON c.category_id = p.category_id
LEFT JOIN ORDER_ITEM oi ON p.product_id = oi.product_id
GROUP BY c.category_id, c.category_name
HAVING COUNT(oi.order_item_id) > 0
ORDER BY revenue DESC
            '''
        },
        'customer_spending': {
            'title': 'Top Customers by Total Spending',
            'query': '''
SELECT CONCAT(c.first_name, ' ', c.last_name) as customer_name, c.email,
       COUNT(o.order_id) as total_orders, SUM(o.total_amount) as total_spent
FROM CUSTOMER c
LEFT JOIN SALES_ORDER o ON c.customer_id = o.customer_id
WHERE o.order_id IS NOT NULL
GROUP BY c.customer_id
HAVING COUNT(o.order_id) > 0
ORDER BY total_spent DESC
            '''
        },
        'inventory_value': {
            'title': 'Inventory Value by Category',
            'query': '''
SELECT c.category_name, COUNT(p.product_id) as product_count,
       SUM(i.quantity_on_hand) as total_stock,
       SUM(i.quantity_on_hand * p.unit_price) as inventory_value
FROM CATEGORY c
LEFT JOIN PRODUCT p ON c.category_id = p.category_id
LEFT JOIN INVENTORY i ON p.product_id = i.product_id
GROUP BY c.category_id, c.category_name
ORDER BY inventory_value DESC
            '''
        }
    }
    
    if request.method == 'POST':
        selected_query = request.form.get('query_select')
        
        if selected_query and selected_query in queries:
            try:
                cur = mysql.connection.cursor()
                query_info = queries[selected_query]
                query_title = query_info['title']
                
                # Execute the query
                cur.execute(query_info['query'])
                results = cur.fetchall()
                
                # Get column names
                column_names = [desc[0] for desc in cur.description]
                
                cur.close()
                
                # Format results as list of dictionaries
                if results:
                    results = [dict(zip(column_names, row)) for row in results]
                
            except Exception as e:
                error = f"Query Error: {str(e)}"
                results = None
    
    return render_template(
        'query_demo.html',
        queries=queries,
        results=results,
        query_title=query_title,
        error=error,
        selected_query=selected_query
    )


# =========================
# API ENDPOINT FOR DYNAMIC QUERIES
# =========================

@app.route('/execute_custom_query', methods=['POST'])
def execute_custom_query():
    """Execute a custom SQL query (for advanced testing)"""
    try:
        data = request.get_json()
        sql_query = data.get('query', '').strip()
        
        # Security: Only allow SELECT statements
        if not sql_query.upper().startswith('SELECT'):
            return jsonify({'error': 'Only SELECT queries are allowed'}), 400
        
        cur = mysql.connection.cursor()
        cur.execute(sql_query)
        results = cur.fetchall()
        
        # Get column names
        column_names = [desc[0] for desc in cur.description]
        
        cur.close()
        
        # Format results as list of dictionaries
        formatted_results = [dict(zip(column_names, row)) for row in results]
        
        return jsonify({
            'success': True,
            'columns': column_names,
            'results': formatted_results,
            'row_count': len(formatted_results)
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 400


# =========================
# RUN APP
# =========================

if __name__ == '__main__':
    app.run(debug=True)