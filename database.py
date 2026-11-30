import psycopg2

def get_connection():
    return psycopg2.connect(
        database="sales_management_system",
        user="111111",
        password="123456",
        host="localhost",
        port="5400"
    )

def setup_database():
    conn = get_connection()
    if conn:
        print("Database connection successful!")
        cursor = conn.cursor()
        
        try:
            # 1. Users Table
            cursor.execute("""
            CREATE TABLE IF NOT EXISTS users (
                id SERIAL PRIMARY KEY,
                username VARCHAR(50) NOT NULL UNIQUE,
                password VARCHAR(100) NOT NULL,
                role VARCHAR(20) NOT NULL,
                branch_id INT DEFAULT NULL,
                email VARCHAR(255) NOT NULL
            );
            """)
            conn.commit()
            print("Users table created successfully!")

            # 2. Customer Sales Table
            create_table_query = """
            CREATE TABLE IF NOT EXISTS customer_sales(
                sale_id SERIAL PRIMARY KEY,
                branch_id INT NOT NULL,
                date DATE NOT NULL DEFAULT CURRENT_DATE,
                product_name VARCHAR(50) NOT NULL,
                gross_sales DECIMAL(12,2) NOT NULL DEFAULT 0.00,
                received_amount DECIMAL(12,2) NOT NULL DEFAULT 0.00,
                pending_amount DECIMAL(12,2) GENERATED ALWAYS AS (gross_sales - received_amount) STORED,
                status VARCHAR(10) NOT NULL DEFAULT 'OPEN'
            );
            """
            cursor.execute(create_table_query)
            conn.commit()
            print("Customer Sales table created successfully!")

            cursor.execute("""
                SELECT setval(
                    pg_get_serial_sequence('customer_sales', 'sale_id'),
                    COALESCE(MAX(sale_id), 1),
                    MAX(sale_id) IS NOT NULL
                )
                FROM customer_sales;
            """)
            conn.commit()

        except Exception as e:
            print("Error setting up database components:", e)
        finally:

            cursor.close()
            conn.close()
# New Student Entry 
def add_new_sale(branch_id, date, name, mobile_number, product_name, gross_sales, received_amount):
    """
    Streamlit Form-New Student Details 
    customer_sales Add Function.
    """
    conn = get_connection()
    if not conn:
        return False, "Database connection failed"
        
    cursor = conn.cursor()
    try:
        insert_query = """
            INSERT INTO customer_sales (
                branch_id, date, name, mobile_number, product_name,
                gross_sales, received_amount
            )
            VALUES (%s, %s, %s, %s, %s, %s, %s)
        """
        
        cursor.execute(insert_query, (
            branch_id, date, name, mobile_number, product_name,
            gross_sales, received_amount
        ))
        conn.commit()
        return True, "Sale recorded successfully!"
        
    except Exception as e:
        conn.rollback()
        return False, f"Error saving transaction: {e}"
    finally:
        cursor.close()
        conn.close()

def add_payment_split(sale_id, amount_paid, payment_method):
    """
    payment_splits _Database Fuction.
    """
    conn = get_connection()
    if not conn:
        return False, "Database connection failed"
        
    try:
        cursor = conn.cursor()
        
        
        insert_query = """
            INSERT INTO payment_splits (sale_id, amount_paid, payment_method, payment_date)
            VALUES (%s, %s, %s,CURRENT_DATE);
        """
        
        
        cursor.execute(insert_query, (int(sale_id), float(amount_paid), payment_method))
        conn.commit()
        return True, "Payment split recorded successfully!"
        
    except Exception as e:
        conn.rollback()
        return False, f"Error saving payment split: {e}"
        
    finally:
        cursor.close()
        conn.close()

if __name__ == "__main__":
    setup_database()

def login(username, password):

    conn = get_connection()
    cursor = conn.cursor()

    query = """
        SELECT user_id, username, branch_id, role
        FROM users
        WHERE username = %s
        AND password = %s
    """

    cursor.execute(query, (username, password))

    user = cursor.fetchone()

    cursor.close()
    conn.close()

    return user