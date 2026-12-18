from flask import Blueprint, render_template, request, redirect, url_for
from database.db_connection import get_connection

products = Blueprint('products', __name__)

# Display Products
@products.route('/products')
def show_products():

    connection = get_connection()
    cursor = connection.cursor(dictionary=True)

    cursor.execute("SELECT *, name AS product_name FROM products")
    all_products = cursor.fetchall()

    # Check Low Stock Products
    low_stock_products = []

    for product in all_products:

        if product['quantity'] <= product['reorder_level']:
            low_stock_products.append(product)

    cursor.close()
    connection.close()

    return render_template(
        'products.html',
        products=all_products,
        low_stock_products=low_stock_products
    )

# Add New Product
@products.route('/add-product', methods=['GET', 'POST'])
def add_product():

    if request.method == 'POST':

        product_name = request.form['product_name']
        category = request.form['category']
        price = request.form['price']
        quantity = request.form['quantity']
        reorder_level = request.form['reorder_level']

        connection = get_connection()
        cursor = connection.cursor()

        cursor.execute(
            """INSERT INTO products
            (name, category, price, quantity, reorder_level)
            VALUES (%s, %s, %s, %s, %s)""",
            (product_name, category, price, quantity, reorder_level)
        )

        connection.commit()
        cursor.close()
        connection.close()

        return redirect(url_for('products.show_products'))

    return render_template('add_product.html')

# Edit Product
@products.route('/edit-product/<int:product_id>', methods=['GET', 'POST'])
def edit_product(product_id):

    connection = get_connection()
    cursor = connection.cursor(dictionary=True)

    if request.method == 'POST':

        product_name = request.form['product_name']
        category = request.form['category']
        price = request.form['price']
        quantity = request.form['quantity']
        reorder_level = request.form['reorder_level']

        cursor.execute(
            """UPDATE products
            SET name=%s,
                category=%s,
                price=%s,
                quantity=%s,
                reorder_level=%s
            WHERE product_id=%s""",
            (product_name, category, price, quantity,
             reorder_level, product_id)
        )

        connection.commit()
        cursor.close()
        connection.close()

        return redirect(url_for('products.show_products'))

    cursor.execute(
        "SELECT *, name AS product_name FROM products WHERE product_id=%s",
        (product_id,)
    )

    product = cursor.fetchone()

    cursor.close()
    connection.close()

    return render_template('edit_product.html', product=product)

# Delete Product
@products.route('/delete-product/<int:product_id>')
def delete_product(product_id):

    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute(
        "DELETE FROM products WHERE product_id=%s",
        (product_id,)
    )

    connection.commit()

    cursor.close()
    connection.close()

    return redirect(url_for('products.show_products'))
