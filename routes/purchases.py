from flask import Blueprint, render_template, request, redirect, url_for, flash
from database.db_connection import get_connection

purchases = Blueprint('purchases', __name__)

# Display Purchases
@purchases.route('/purchases')
def show_purchases():

    connection = get_connection()
    cursor = connection.cursor(dictionary=True)

    cursor.execute("""
        SELECT purchases.*, products.name AS product_name
        FROM purchases
        JOIN products
        ON purchases.product_id = products.product_id
        ORDER BY purchases.purchase_id DESC
    """)

    all_purchases = cursor.fetchall()

    cursor.close()
    connection.close()

    return render_template(
        'purchases.html',
        purchases=all_purchases
    )

# Add New Purchase
@purchases.route('/add-purchase', methods=['GET', 'POST'])
def add_purchase():

    connection = get_connection()
    cursor = connection.cursor(dictionary=True)

    if request.method == 'POST':

        product_id = request.form['product_id']
        quantity_purchased = int(request.form['quantity_purchased'])

        cursor.execute(
            "SELECT * FROM products WHERE product_id = %s",
            (product_id,)
        )

        product = cursor.fetchone()

        if product is None:
            flash("Product not found!")

        elif quantity_purchased <= 0:
            flash("Enter a valid quantity!")

        else:

            cursor.execute(
                """INSERT INTO purchases
                (product_id, quantity_purchased, purchase_date)
                VALUES (%s, %s, CURDATE())""",
                (product_id, quantity_purchased)
            )

            cursor.execute(
                """UPDATE products
                SET quantity = quantity + %s
                WHERE product_id = %s""",
                (quantity_purchased, product_id)
            )

            connection.commit()

            cursor.close()
            connection.close()

            flash("Purchase added successfully!")

            return redirect(url_for('purchases.show_purchases'))

    cursor.execute("SELECT *, name AS product_name FROM products")
    all_products = cursor.fetchall()

    cursor.close()
    connection.close()

    return render_template(
        'add_purchase.html',
        products=all_products
    )
