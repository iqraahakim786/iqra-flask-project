from flask import Blueprint, render_template, request, redirect, url_for, flash
from database.db_connection import get_connection

sales = Blueprint('sales', __name__)

# Display Sales
@sales.route('/sales')
def show_sales():

    connection = get_connection()
    cursor = connection.cursor(dictionary=True)

    cursor.execute("""
        SELECT sales.*, products.name AS product_name
        FROM sales
        JOIN products
        ON sales.product_id = products.product_id
        ORDER BY sales.sale_id DESC
    """)

    all_sales = cursor.fetchall()

    cursor.close()
    connection.close()

    return render_template('sales.html', sales=all_sales)

# Add New Sale
@sales.route('/add-sale', methods=['GET', 'POST'])
def add_sale():

    connection = get_connection()
    cursor = connection.cursor(dictionary=True)

    if request.method == 'POST':

        product_id = request.form['product_id']
        quantity_sold = int(request.form['quantity_sold'])

        cursor.execute(
            "SELECT * FROM products WHERE product_id = %s",
            (product_id,)
        )

        product = cursor.fetchone()

        if product is None:
            flash("Product not found!")

        elif quantity_sold <= 0:
            flash("Enter a valid quantity!")

        elif quantity_sold > product['quantity']:
            flash("Not enough stock available!")

        else:

            total_amount = float(product['price']) * quantity_sold

            cursor.execute(
                """INSERT INTO sales
                (product_id, quantity, total_amount, sale_date)
                VALUES (%s, %s, %s, CURDATE())""",
                (product_id, quantity_sold, total_amount)
            )

            cursor.execute(
                """UPDATE products
                SET quantity = quantity - %s
                WHERE product_id = %s""",
                (quantity_sold, product_id)
            )

            connection.commit()

            cursor.close()
            connection.close()

            flash("Sale added successfully!")

            return redirect(url_for('sales.show_sales'))

    cursor.execute("SELECT *, name AS product_name FROM products")
    all_products = cursor.fetchall()

    cursor.close()
    connection.close()

    return render_template('add_sale.html', products=all_products)
