from flask import *
import sqlite3 as sq
import os
from datetime import datetime, timedelta

app = Flask(__name__)
app.secret_key = "ecommerce123"

def connect():
    return sq.connect("ecom.db")


def createordertables():
    conn = connect()
    mycursor = conn.cursor()

    mycursor.execute("""create table if not exists orders (
        oid integer primary key autoincrement,
        userid integer,
        total real,
        orderstatus varchar(100) default 'Pending',
        orderdate date,
        expecteddate date,
        deliverydate date,
        orderaddress text,
        billingaddress text,
        foreign key(userid) references users(id)
    )""")

    mycursor.execute("""create table if not exists orderdetails (
        odid integer primary key autoincrement,
        oid integer,
        pid integer,
        quantity integer,
        price real,
        tax real,
        total real,
        foreign key(oid) references orders(oid),
        foreign key(pid) references products(pid)
    )""")

    conn.commit()
    mycursor.close()
    conn.close()


@app.route("/", methods=["GET"])
def home():
    try:
        conn = connect()
        mycursor = conn.cursor()
        mycursor.execute("select * from products")
        data = mycursor.fetchall()
        mycursor.close()
        conn.close()
        return render_template("home.html", data=data)
    except Exception as e:
        print(e)
        return "Error loading products"


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        mobile = request.form["mobile"]
        password = request.form["password"]

        try:
            conn = connect()
            mycursor = conn.cursor()
            mycursor.execute(
                "select * from users where mobile=? and password=?",
                (mobile, password)
            )
            data = mycursor.fetchone()

            if data:
                session["id"] = data[0]
                session["role"] = data[-1]
                mycursor.execute(
                    "select count(*) from cart where userid=?",
                    (data[0],)
                )
                count = mycursor.fetchone()
                session["cart"] = count[0]
                mycursor.close()
                conn.close()
                if data[-1] == "admin":
                    return redirect("/index")
                return redirect("/user")

            mycursor.close()
            conn.close()
            return "Invalid mobile number or password"

        except Exception as e:
            print(e)
            return "Login failed"

    return render_template("auth.html", mode="login")


@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "GET":
        return render_template("auth.html", mode="register")

    try:
        name = request.form["name"]
        mobile = request.form["mobile"]
        password = request.form["password"]

        conn = connect()
        mycursor = conn.cursor()
        mycursor.execute(
            """insert into users (name,mobile,password,role)
            values(?,?,?,'user')""",
            (name, mobile, password)
        )
        conn.commit()
        mycursor.close()
        conn.close()
        return redirect("/login")

    except Exception as e:
        print(e)
        return "Registration failed"


@app.route("/index", methods=["GET"])
def index():
    if "id" not in session or session.get("role") != "admin":
        return redirect("/login")

    try:
        conn = connect()
        mycursor = conn.cursor()
        mycursor.execute(
            "select * from products where user_id=?",
            (session["id"],)
        )
        data = mycursor.fetchall()
        mycursor.close()
        conn.close()
        return render_template("index.html", data=data)

    except Exception as e:
        print(e)
        return "Error loading products"


@app.route("/user", methods=["GET"])
def user():
    if "id" not in session or session.get("role") != "user":
        return redirect("/login")

    try:
        conn = connect()
        mycursor = conn.cursor()
        mycursor.execute("select * from products")
        data = mycursor.fetchall()
        mycursor.close()
        conn.close()
        return render_template("user.html", data=data)

    except Exception as e:
        print(e)
        return "Error loading products"


@app.route("/add", methods=["GET"])
def add():
    if "id" not in session or session.get("role") != "admin":
        return redirect("/login")
    return render_template("add.html")


@app.route("/addproduct", methods=["POST"])
def addproduct():
    if "id" not in session or session.get("role") != "admin":
        return redirect("/login")

    try:
        pname = request.form["pname"]
        price = request.form["price"]
        offer_price = request.form["offer_price"]
        file = request.files["image"]
        filename = ""

        if file and file.filename:
            filename = file.filename
            file.save(os.path.join("static/images", filename))

        conn = connect()
        mycursor = conn.cursor()
        mycursor.execute(
            """insert into products
            (user_id,pname,price,offer_price,image)
            values(?,?,?,?,?)""",
            (session["id"], pname, price, offer_price, filename)
        )
        conn.commit()
        mycursor.close()
        conn.close()
        return redirect("/index")

    except Exception as e:
        print(e)
        return "Product adding failed"


@app.route("/edit", methods=["POST"])
def edit():
    if "id" not in session or session.get("role") != "admin":
        return redirect("/login")

    try:
        pid = request.form["pid"]
        conn = connect()
        mycursor = conn.cursor()
        mycursor.execute(
            "select * from products where pid=? and user_id=?",
            (pid, session["id"])
        )
        data = mycursor.fetchone()
        mycursor.close()
        conn.close()
        if data:
            return render_template("edit.html", data=data)
        return redirect("/index")

    except Exception as e:
        print(e)
        return "Error fetching product"


@app.route("/update", methods=["POST"])
def update():
    if "id" not in session or session.get("role") != "admin":
        return redirect("/login")

    try:
        pid = request.form["pid"]
        pname = request.form["pname"]
        price = request.form["price"]
        offer_price = request.form["offer_price"]
        conn = connect()
        mycursor = conn.cursor()
        mycursor.execute(
            "select image from products where pid=? and user_id=?",
            (pid, session["id"])
        )
        data = mycursor.fetchone()
        if not data:
            mycursor.close()
            conn.close()
            return redirect("/index")

        filename = data[0]
        file = request.files["image"]
        if file and file.filename:
            filename = file.filename
            file.save(os.path.join("static/images", filename))

        mycursor.execute(
            """update products set pname=?,price=?,offer_price=?,image=?
            where pid=? and user_id=?""",
            (pname, price, offer_price, filename, pid, session["id"])
        )
        conn.commit()
        mycursor.close()
        conn.close()
        return redirect("/index")

    except Exception as e:
        print(e)
        return "Product update failed"


@app.route("/delete", methods=["POST"])
def delete():
    if "id" not in session or session.get("role") != "admin":
        return redirect("/login")

    try:
        pid = request.form["pid"]
        conn = connect()
        mycursor = conn.cursor()
        mycursor.execute(
            "delete from products where pid=? and user_id=?",
            (pid, session["id"])
        )
        conn.commit()
        mycursor.close()
        conn.close()
        return redirect("/index")

    except Exception as e:
        print(e)
        return "Product deletion failed"


@app.route("/logout", methods=["GET"])
def logout():
    session.clear()
    return redirect("/")


@app.route("/addtocart", methods=["POST"])
def addtocart():
    if "id" not in session or session.get("role") != "user":
        return "login"

    try:
        productid = request.form["productid"]
        conn = connect()
        mycursor = conn.cursor()
        mycursor.execute(
            "select count(*) from cart where productid=? and userid=?",
            (productid, session["id"])
        )
        d = mycursor.fetchone()[0]

        if d == 0:
            mycursor.execute(
                "insert into cart (userid,productid,quantity) values (?,?,?)",
                (session["id"], productid, 1)
            )
        else:
            mycursor.execute(
                "update cart set quantity=quantity+1 where userid=? and productid=?",
                (session["id"], productid)
            )

        conn.commit()
        mycursor.close()
        conn.close()
        return "success"

    except Exception as e:
        print(e)
        return "failed"


@app.route("/getcartcount", methods=["GET"])
def getcartcount():
    if "id" not in session or session.get("role") != "user":
        return "0"

    try:
        conn = connect()
        mycursor = conn.cursor()
        mycursor.execute(
            "select count(*) from cart where userid=?",
            (session["id"],)
        )
        count = mycursor.fetchone()
        session["cart"] = count[0]
        mycursor.close()
        conn.close()
        return str(count[0])
    except Exception as e:
        print(e)
        return "0"


@app.route("/cart", methods=["GET"])
def cart():
    if "id" not in session or session.get("role") != "user":
        return redirect("/login")

    try:
        conn = connect()
        mycursor = conn.cursor()
        mycursor.execute(
            "select * from cart c join products p on c.productid=p.pid where c.userid=?",
            (session["id"],)
        )
        data = mycursor.fetchall()
        mycursor.close()
        conn.close()
        return render_template("cart.html", data=data)

    except Exception as e:
        print(e)
        return "Error loading cart"


@app.route("/updatecart", methods=["POST"])
def updatecart():
    if "id" not in session or session.get("role") != "user":
        return "failed"

    try:
        usercartid = request.form["usercartid"]
        action = request.form["action"]
        conn = connect()
        mycursor = conn.cursor()

        if action == "plus":
            mycursor.execute(
                "update cart set quantity=quantity+1 where usercartid=? and userid=?",
                (usercartid, session["id"])
            )
        elif action == "minus":
            mycursor.execute(
                "update cart set quantity=quantity-1 where usercartid=? and userid=?",
                (usercartid, session["id"])
            )

        mycursor.execute(
            "select quantity from cart where usercartid=? and userid=?",
            (usercartid, session["id"])
        )
        data = mycursor.fetchone()

        if not data:
            mycursor.close()
            conn.close()
            return "failed"

        if data[0] < 1:
            mycursor.execute(
                "delete from cart where usercartid=? and userid=?",
                (usercartid, session["id"])
            )
            conn.commit()
            mycursor.close()
            conn.close()
            return "removed"

        conn.commit()
        mycursor.close()
        conn.close()
        return str(data[0])

    except Exception as e:
        print(e)
        return "failed"


@app.route("/removecart", methods=["POST"])
def removecart():
    if "id" not in session or session.get("role") != "user":
        return "failed"

    try:
        usercartid = request.form["usercartid"]
        conn = connect()
        mycursor = conn.cursor()
        mycursor.execute(
            "delete from cart where usercartid=? and userid=?",
            (usercartid, session["id"])
        )
        conn.commit()
        mycursor.close()
        conn.close()
        return "success"
    except Exception as e:
        print(e)
        return "failed"


@app.route("/checkout", methods=["GET", "POST"])
def checkout():
    if "id" not in session or session.get("role") != "user":
        return redirect("/login")

    if request.method == "POST":
        try:
            orderaddress = request.form["orderaddress"]
            billingaddress = request.form["billingaddress"]
            conn = connect()
            mycursor = conn.cursor()
            mycursor.execute(
                "select c.productid,c.quantity,p.offer_price from cart c join products p on c.productid=p.pid where c.userid=?",
                (session["id"],)
            )
            cartdata = mycursor.fetchall()

            if not cartdata:
                mycursor.close()
                conn.close()
                return redirect("/cart")

            subtotal = 0
            for item in cartdata:
                subtotal = subtotal + (float(item[2]) * item[1])
            taxamount = subtotal * 0.05
            ordertotal = subtotal + taxamount

            orderdate = datetime.now().date()
            expecteddate = orderdate + timedelta(days=5)

            mycursor.execute(
                """insert into orders
                (userid,total,orderstatus,orderdate,expecteddate,deliverydate,orderaddress,billingaddress)
                values(?,?,?,?,?,?,?,?)""",
                (session["id"], ordertotal, "Pending", orderdate, expecteddate, None, orderaddress, billingaddress)
            )
            oid = mycursor.lastrowid

            for item in cartdata:
                pid = item[0]
                quantity = item[1]
                price = float(item[2])
                tax = (price * quantity) * 0.05
                detailtotal = (price * quantity) + tax
                mycursor.execute(
                    """insert into orderdetails
                    (oid,pid,quantity,price,tax,total)
                    values(?,?,?,?,?,?)""",
                    (oid, pid, quantity, price, tax, detailtotal)
                )

            mycursor.execute("delete from cart where userid=?", (session["id"],))
            conn.commit()
            session["cart"] = 0
            mycursor.close()
            conn.close()
            return redirect("/orders")

        except Exception as e:
            print(e)
            return "Order placing failed"

    try:
        conn = connect()
        mycursor = conn.cursor()
        mycursor.execute(
            "select c.quantity,p.pname,p.offer_price from cart c join products p on c.productid=p.pid where c.userid=?",
            (session["id"],)
        )
        data = mycursor.fetchall()
        subtotal = 0
        for item in data:
            subtotal = subtotal + (float(item[2]) * item[0])
        mycursor.close()
        conn.close()
        if not data:
            return redirect("/cart")
        return render_template("checkout.html", data=data, subtotal=subtotal)
    except Exception as e:
        print(e)
        return "Error loading checkout"


@app.route("/adminorders", methods=["GET"])
def adminorders():
    if "id" not in session or session.get("role") != "admin":
        return redirect("/login")

    try:
        conn = connect()
        mycursor = conn.cursor()
        mycursor.execute(
            """select o.*,u.name,u.mobile from orders o
            join users u on o.userid=u.id order by o.oid desc"""
        )
        data = mycursor.fetchall()
        mycursor.close()
        conn.close()
        return render_template("adminorders.html", data=data)
    except Exception as e:
        print(e)
        return "Error loading orders"


@app.route("/updateorderstatus", methods=["POST"])
def updateorderstatus():
    if "id" not in session or session.get("role") != "admin":
        return redirect("/login")

    try:
        oid = request.form["oid"]
        orderstatus = request.form["orderstatus"]
        statuslist = ["Pending", "Confirmed", "Processing", "Shipped", "Out for Delivery", "Delivered", "Cancelled"]
        if orderstatus not in statuslist:
            return "Invalid order status"

        conn = connect()
        mycursor = conn.cursor()
        if orderstatus == "Delivered":
            mycursor.execute(
                "update orders set orderstatus=?,deliverydate=? where oid=?",
                (orderstatus, datetime.now().date(), oid)
            )
        else:
            mycursor.execute(
                "update orders set orderstatus=? where oid=?",
                (orderstatus, oid)
            )
        conn.commit()
        mycursor.close()
        conn.close()
        return redirect("/adminorders")
    except Exception as e:
        print(e)
        return "Order status update failed"


@app.route("/orders", methods=["GET"])
def orders():
    if "id" not in session or session.get("role") != "user":
        return redirect("/login")

    try:
        conn = connect()
        mycursor = conn.cursor()
        mycursor.execute(
            """select o.*,u.name from orders o
            join users u on o.userid=u.id where o.userid=? order by o.oid desc""",
            (session["id"],)
        )
        data = mycursor.fetchall()
        mycursor.execute(
            """select od.*,p.pname,p.image from orderdetails od
            join products p on od.pid=p.pid join orders o on od.oid=o.oid
            where o.userid=?""",
            (session["id"],)
        )
        details = mycursor.fetchall()
        mycursor.close()
        conn.close()
        return render_template("orders.html", data=data, details=details)
    except Exception as e:
        print(e)
        return "Error loading orders"


@app.route("/orderdetails", methods=["POST"])
def orderdetails():
    if "id" not in session:
        return redirect("/login")

    try:
        oid = request.form["oid"]
        conn = connect()
        mycursor = conn.cursor()
        if session.get("role") == "admin":
            mycursor.execute(
                """select od.*,p.pname from orderdetails od
                join products p on od.pid=p.pid where od.oid=?""",
                (oid,)
            )
        else:
            mycursor.execute(
                """select od.*,p.pname from orderdetails od
                join products p on od.pid=p.pid join orders o on od.oid=o.oid
                where od.oid=? and o.userid=?""",
                (oid, session["id"])
            )
        data = mycursor.fetchall()
        mycursor.close()
        conn.close()
        return render_template("orderdetails.html", data=data, oid=oid)
    except Exception as e:
        print(e)
        return "Error loading order details"


if __name__ == '__main__':
    os.makedirs("static/images", exist_ok=True)
    createordertables()
    app.run(debug=True, port="5050")
