
import streamlit as st
import pandas as pd
import psycopg2
from database import get_connection


# -----------------------------
# Check Login
# -----------------------------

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


# -----------------------------
# Login Page
# -----------------------------

def login_page():

    st.title("Sales Management System")

    st.subheader("Login")

    username = st.text_input("Username")

    password = st.text_input(
        "Password",
        type="password"
    )

    if st.button("Login"):

        user = login(username, password)

        if user:

            # Store user information
            st.session_state["logged_in"] = True
            st.session_state["user_id"] = user[0]
            st.session_state["username"] = user[1]
            st.session_state["branch_id"] = user[2]
            st.session_state["role"] = user[3]

            st.rerun()

        else:

            st.error("Invalid username or password")


# -----------------------------
# Dashboard
# -----------------------------

def dashboard():

    username = st.session_state["username"]
    role = st.session_state["role"]
    branch_id = st.session_state["branch_id"]

    st.title("Dashboard")

    st.write(f"Welcome, **{username}**")

    # -------------------------
    # Super Admin
    # -------------------------

    if role == "Super Admin":

        st.header("Super Admin")

        st.write("You can access all branches.")

        st.write("✅ View all sales")
        st.write("✅ View all payments")
        st.write("✅ View all branches")
        st.write("✅ View business analytics")

    # -------------------------
    # Admin
    # -------------------------

    elif role == "Admin":

        st.header("Admin")

        st.write(
            f"You are assigned to Branch ID: {branch_id}"
        )

        st.write("✅ Add sales")
        st.write("✅ Add payment details")
        st.write("✅ View branch sales")
        st.write("✅ View pending payments")
        st.write("✅ View branch reports")

    else:
        st.error("Invalid role")


# -----------------------------
# Customer Sales Report
# -----------------------------


def render_customer_sales_report(user_role, branch_id=None):
    st.markdown("---")

    st.header("📋 Customer Sales Report Ledger")

    df = pd.DataFrame()

    try:
        conn = get_connection()

        if user_role == "Super Admin":

            if branch_id:  # FIX: a specific branch was selected (not "ALL")
                query = """
                    SELECT s.sale_id, b.branch_name, s.name, s.mobile_number,
                    s.date, s.product_name, s.gross_sales, s.received_amount
                    FROM customer_sales s
                    LEFT JOIN branches b ON s.branch_id = b.branch_id
                    WHERE s.branch_id = %s;
                """
                df = pd.read_sql(query, conn, params=(branch_id,))
            else:  # FIX: "ALL" branches -> no WHERE clause, same as before
                query = """
                    SELECT s.sale_id, b.branch_name, s.name, s.mobile_number,
                    s.date, s.product_name, s.gross_sales, s.received_amount
                    FROM customer_sales s
                    LEFT JOIN branches b ON s.branch_id = b.branch_id;
                """
                df = pd.read_sql(query, conn)

            st.dataframe(df)

        elif user_role == "Admin":
            query = """
                SELECT s.sale_id, b.branch_name, s.name, s.mobile_number,
                s.date, s.product_name, s.gross_sales, s.received_amount
                FROM customer_sales s
                LEFT JOIN branches b ON s.branch_id = b.branch_id
                WHERE s.branch_id = %s;
            """
            df = pd.read_sql(query, conn, params=(branch_id,))
            st.dataframe(df)

        conn.close()

    except Exception as e:
        st.error(f"❌ Actual Database Error Log: {e}")
        df = pd.DataFrame()

    if not df.empty:
        df["gross_sales"] = df["gross_sales"].astype(float)
        df["received_amount"] = df["received_amount"].astype(float)

        df["pending_amount"] = df["gross_sales"] - df["received_amount"]

        total_sales = df["gross_sales"].sum()
        total_received = df["received_amount"].sum()
        total_pending = df["pending_amount"].sum()

        c1, c2, c3 = st.columns(3)
        c1.metric("Total Sales", f"₹{total_sales:,.2f}")
        c2.metric("Received Amount", f"₹{total_received:,.2f}")
        c3.metric("Pending Amount", f"₹{total_pending:,.2f}")

    else:
        st.warning("⚠️ No sales records detected inside the connected database.")

    # -------------------------
    # Logout
    # -------------------------

    if st.button("Logout", key="unique_system_logout_secure_key_101"):
        st.session_state.clear()
        st.rerun()


def render_student_enrollment_dashboard(user_role, branch_id=None):

    st.sidebar.title("Navigation")
    page = st.sidebar.radio(
        "Go to",
        ["Dashboard & Reports", "Data Entry Workspace", "Advanced SQL Engine"],
        key="completely_different_dashboard_radiokey"
    )

    st.sidebar.write("---")

    
    # Chennai = 1, Kochi = 2, Coimbatore = 3 
    branch_name_to_id = {"Chennai": 1, "Bangalore": 2, "Hyderabad": 3, "Delhi": 4, "Mumbai": 5, "Pune": 6, "Kolkata": 7, "Ahmedabad": 8}

    if user_role == "Super Admin":
        allowed_branches = ["Chennai","Bangalore", "Hyderabad", "Delhi", "Mumbai", "Pune", "Kolkata", "Ahmedabad"]
    elif user_role == "Admin":

        if branch_id == 1:
            allowed_branches = ["Chennai"]
        elif branch_id == 2:
            allowed_branches = ["Bangalore"]
        elif branch_id == 3:
            allowed_branches = ["Hyderabad"]
        elif branch_id == 4:
            allowed_branches = ["Delhi"]
        elif branch_id == 5:
            allowed_branches = ["Mumbai"]
        elif branch_id == 6:
             allowed_branches = ["Pune"]
        elif branch_id == 7:
            allowed_branches = ["Kolkata"]
        elif branch_id == 8:
            allowed_branches = ["Ahmedabad"]
        
        else:
            allowed_branches = []
    else:
        allowed_branches = []

    st.sidebar.write(f"👤 **Role:** {user_role}")
    if allowed_branches:
        branch = st.sidebar.selectbox("Branches:", allowed_branches)
    else:
        branch = st.sidebar.selectbox("Branches:", ["ALL"])

    if st.sidebar.button("Log Out"):
        st.session_state.clear()
        st.rerun()

    # Create Student Enrollment Dashboard & Filter Option
    if page == "Dashboard & Reports":
        dashboard()

        
        # Super Admin: "ALL" 
        # Admin: always own branch
        if user_role == "Super Admin":
            selected_branch_id = branch_name_to_id.get(branch) if branch != "ALL" else None
        else:
            selected_branch_id = branch_id

        render_customer_sales_report(user_role, branch_id=selected_branch_id)

        st.markdown("---")

        st.subheader("🎓 Student Enrollment Dashboard")

        f_col1, f_col2, f_col3, f_col4 = st.columns(4)

        with f_col1:
            branch_filter = st.selectbox("Branch Name", ["All", "Chennai","Bangalore", "Hyderabad", "Delhi", "Mumbai", "Pune", "Kolkata", "Ahmedabad" ])
        with f_col2:
            product_filter = st.selectbox("Product Name", ["All", "DS", "BA", "DA", "FSD", "ML", "AI", "SQL", "BI" ])
        with f_col3:
            start_date = st.date_input("Start Date")
        with f_col4:
            end_date = st.date_input("End Date")

        
        # Integrate database Con customer sale
        try:
            conn = get_connection()
            cursor = conn.cursor()

            cursor.execute("SELECT * FROM customer_sales;")
            rows = cursor.fetchall()

            colnames = [desc[0].lower() for desc in cursor.description]
            df = pd.DataFrame(rows, columns=colnames)

            cursor.close()
            conn.close()
        except Exception:
            df = pd.DataFrame(columns=['branch_id', 'product_name', 'date', 'gross_sales', 'received_amount', 'pending_amount'])

        try:
            if not df.empty:
                
                branch_mapping = {"Chennai": 1, "Bangalore": 2, "Hyderabad": 3, "Delhi": 4, "Mumbai": 5, "Pune": 6, "Kolkata": 7, "Ahmedabad": 8}

                if branch_filter != "All":
                    target_id = branch_mapping.get(branch_filter)
                    b_cond = (df['branch_id'] == target_id)
                else:
                    b_cond = (df['branch_id'].notna())

                p_cond = (df['product_name'].astype(str).str.lower() == product_filter.lower()) if product_filter != "All" else (df['product_name'].notna())

                if 'date' in df.columns:
                    df['date'] = pd.to_datetime(df['date']).dt.date
                    d_cond = df['date'].between(start_date, end_date)
                else:
                    d_cond = True

                filtered_df = df[b_cond & p_cond & d_cond]
            else:
                filtered_df = pd.DataFrame()
        except Exception:
            filtered_df = pd.DataFrame()

        st.write("---")

        # Auto Increement filter & Course (sale, Received amt, Pending amt) Financial Summary
        try:
            if not filtered_df.empty:
                total_gross = float(filtered_df['gross_sales'].sum())
                total_received = float(filtered_df['received_amount'].sum())
                total_pending = total_gross - total_received

                if total_gross > 0:
                    pending_pct = f"{(total_pending / total_gross) * 100:.1f}%"
                else:
                    pending_pct = "0.0%"
            else:
                total_gross = 0.0
                total_received = 0.0
                total_pending = 0.0
                pending_pct = "0.0%"
        except Exception:
            total_gross = 0.0
            total_received = 0.0
            total_pending = 0.0
            pending_pct = "0.0%"

        st.subheader("📊 Financial Summary")
        m1, m2, m3, m4 = st.columns(4)
        m1.metric("Overall Revenue (Gross)", f"₹{total_gross:,.2f}")
        m2.metric("Total Received Amount", f"₹{total_received:,.2f}")
        m3.metric("Total Pending Amount", f"₹{total_pending:,.2f}")
        m4.metric("Pending Collection Pct", pending_pct)

    # Create & con New Student entry
    if page == "Data Entry Workspace":
        st.title("📑 Operations Record Creator")

        tab1, tab2 = st.tabs(["➕ Add New Sales Entry", "💳 Log Payment Split Details"])

        with tab1:
            st.markdown("### 🚀 New Sale Generation")

            with st.form("operations_sales_form", clear_on_submit=True):

                col1, col2 = st.columns(2)

                with col1:
                    target_branch = st.selectbox(
                        "Select Target Branch *",
                        ["Chennai", "Bangalore", "Hyderabad", "Delhi", "Mumbai", "Pune", "Kolkata", "Ahmedabad"]
                    )
                    student_name = st.text_input("Student Name *")
                    mobile_number = st.text_input("Mobile Number *")
                    gross_sales = st.number_input("Gross Sales Amount (₹) *", min_value=0.0, step=500.0)

                with col2:
                    course_name = st.selectbox(
                        "Select Course Name *",
                        ["DS", "BA", "DA", "FSD", "ML", "AI", "SQL", "BI"]
                    )
                    joining_date = st.date_input("Joining Date *")
                    received_amount = st.number_input("Initial Received Status / Amount (₹)", min_value=0.0, step=500.0)

                st.write("---")
                submit_sale = st.form_submit_button("🚀 Submit Sale Entry")

                if submit_sale:
                    if student_name.strip() == "" or mobile_number.strip() == "":
                        st.error("Please fill in the required fields: Student Name and Mobile Number.")
                    else:
                        conn = None
                        cursor = None
                        try:
                            import database
                            conn = database.get_connection()
                            cursor = conn.cursor()

                            insert_query = """
                            INSERT INTO customer_sales (branch_id, name, mobile_number, product_name, gross_sales, received_amount, date)
                            VALUES (%s, %s, %s, %s, %s, %s, %s)
                            """
                            
                            branch_id_map = {"Chennai": 1, "Bangalore": 2, "Hyderabad": 3, "Delhi": 4, "Mumbai": 5, "Pune": 6, "Kolkata": 7, "Ahmedabad": 8}
                            insert_branch_id = branch_id_map.get(target_branch, 1)

                            cursor.execute(
                                insert_query,
                                (insert_branch_id, student_name, mobile_number, course_name, float(gross_sales), float(received_amount), joining_date)
                            )
                            conn.commit()
                            st.success(f"🎉Success! Record for '{student_name}' has been successfully created.")

                        except Exception as e:
                            if conn:
                                conn.rollback()
                            st.error(f"Database insertion failed: {e}")
                        finally:
                            if cursor:
                                cursor.close()
                            if conn:
                                conn.close()  

        # Create & conn payment split
        with tab2:
            st.markdown("### 💳 Log Payment Split Details")
            total_amount = st.number_input("Total Amount to Split (₹)", min_value=0.0, step=100.0, format="%.2f")
            number_of_people = st.number_input("Number of People", min_value=1, step=1, value=2)
            payment_mode = st.selectbox("Payment Method", ["UPI", "Net Banking", "Credit Card", "Cash"])
            if number_of_people > 0:
                split_amount = total_amount / number_of_people
            else:
                split_amount = 0.0

            st.info(f"Each person owes: **₹{split_amount:,.2f}**")

            if st.button("Confirm and Log Split"):
                if total_amount <= 0:
                    st.error("Please enter an amount greater than 0.")
                else:
                    try:
                        import database
                        success_count = 0

                        test_sale_id = 2
                        for i in range(int(number_of_people)):
                            success, message = database.add_payment_split(
                                sale_id=test_sale_id,
                                amount_paid=split_amount,
                                payment_method=payment_mode
                            )

                            if success:
                                success_count += 1
                        if success_count == number_of_people:
                            st.success(f"Successfully logged split of ₹{total_amount} among {number_of_people} people via {payment_mode}!")
                        else:
                            st.warning("Some payment splits failed to log.")

                    except Exception as e:
                        st.error(f"Database error occurred: {e}")

    # Advanced SQL Engine
    if page == "Advanced SQL Engine":

        st.title("📊 Live SQL Business Analytics Engine")

        st.markdown("Select and execute any of the mandatory verification queries to audit records from your sales datasets.")

        
        query_mapping = {

        "1. Retrieve all records from the customer_sales table":
        "SELECT * FROM customer_sales;",

        "2. Retrieve all records from the branches table":
        "SELECT * FROM branches;",

        "3. Retrieve all records from the payment_splits table":
        "SELECT * FROM payment_splits;",

        "4. Display all sales with a pending amount":
        "SELECT * FROM customer_sales WHERE (gross_sales - received_amount) > 0;",

        "5. Retrieve all sales belonging to the Chennai branch":
        """SELECT s.* FROM customer_sales s
        JOIN branches b ON s.branch_id = b.branch_id
        WHERE b.branch_name = 'Chennai';""",

        "6. Calculate the total gross sales across all branches":
        "SELECT SUM(gross_sales) AS total_gross_sales FROM customer_sales;",

        "7. Calculate the total received amount across all sales":
        "SELECT SUM(received_amount) AS total_received_amount FROM customer_sales;",

        "8. Calculate the total pending amount across all sales":
        "SELECT SUM(gross_sales - received_amount) AS total_pending_amount FROM customer_sales;",

        "9. Count the total number of sales per branch":
        "SELECT b.branch_name, COUNT(*) AS total_sales FROM customer_sales cs JOIN branches b ON cs.branch_id = b.branch_id GROUP BY b.branch_name;",

        "10. Find the average gross sales amount":
        "SELECT AVG(gross_sales) AS average_gross_sales FROM customer_sales;",

        "11. Retrieve sales details along with the branch name":
        "SELECT cs.*, b.branch_name FROM customer_sales cs JOIN branches b ON cs.branch_id = b.branch_id;",

        "12. Retrieve sales details along with total payment received (using payment_splits)":
        "SELECT cs.*, SUM(ps.received_amount) AS total_payment_received FROM customer_sales cs JOIN payment_splits ps ON cs.sales_id = ps.sales_id GROUP BY cs.sales_id;",

        "13. Show branch-wise total gross sales (using JOIN & GROUP BY)":
        "SELECT b.branch_name, SUM(cs.gross_sales) AS total_gross_sales FROM customer_sales cs JOIN branches b ON cs.branch_id = b.branch_id GROUP BY b.branch_name;",

        "14. Display sales along with payment method used":
        "SELECT cs.*, ps.payment_method FROM customer_sales cs JOIN payment_splits ps ON cs.sales_id = ps.sales_id;",

        "15. Retrieve sales details along with branch admin name":
        "SELECT cs.*, b.admin_name FROM customer_sales cs JOIN branches b ON cs.branch_id = b.branch_id;",

        "16. Find sales where the pending amount is greater than 5000":
        "SELECT * FROM customer_sales WHERE (gross_sales - received_amount) > 5000;",

        "17. Retrieve top 3 highest gross sales":
        "SELECT * FROM customer_sales ORDER BY gross_sales DESC LIMIT 3;",

        "18. Find the branch with highest total gross sales":
        "SELECT b.branch_name, SUM(cs.gross_sales) AS total_gross FROM customer_sales cs JOIN branches b ON cs.branch_id = b.branch_id GROUP BY b.branch_name ORDER BY total_gross DESC LIMIT 1;"



    }

        selected_query_label = st.selectbox(
            "Choose Target Predefined Operational Query:",
            list(query_mapping.keys()))

        sql_to_run = query_mapping[selected_query_label]
        st.markdown("### ⚡ SQL Script Engine Preview")
        st.code(sql_to_run, language="sql")

        if st.button("Run Live Audit Query", type="primary"):
            with st.spinner("Fetching analytical data from PostgreSQL instance..."):
                conn = get_connection()

                if conn:
                    try:
                        df_result = pd.read_sql_query(sql_to_run, conn)
                        if df_result.empty:
                            st.info("Query successfully executed, but returned an empty dataset layout.")
                        else:
                            st.success(f"Transaction executed with clean status interpretation! ({len(df_result)} rows loaded)")
                            st.markdown("### 📋 Database Output Workspace Grid")
                            st.dataframe(df_result, use_container_width=True)
                    except Exception as e:
                        st.error(f"PostgreSQL Execution Error occurred: {e}")
                    finally:
                        conn.close()


if __name__ == "__main__":

    if "logged_in" not in st.session_state:
        st.session_state["logged_in"] = False

    if not st.session_state["logged_in"]:
        login_page()
    else:
        role = st.session_state.get("role", "Super Admin")
        branch_id = st.session_state.get("branch_id", None)

        
        render_student_enrollment_dashboard(role, branch_id=branch_id)