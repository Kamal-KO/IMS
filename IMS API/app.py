# importing flask
from flask import *
from flask_cors import CORS

# importing pymysql
import pymysql

import os

# Initialize the app
app=Flask(__name__)
CORS(app)

# create a folder
UPLOAD_FOLDER = "static/images"
if not os.path.exists(UPLOAD_FOLDER):
    os.makedirs(UPLOAD_FOLDER)

app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER

# CREATING THE SIGNUP API
# initialize signup route
@app.route("/api/signup",methods=["POST"])
def signup():
    # request user inputs

    user_name=request.form["user_name"]
    email=request.form["email"]
    password=request.form["password"]
    phone_number=request.form["phone_number"]
    role=request.form["role"]

    # create a connection to mysql database
    connection=pymysql.connect(host='mysql-paakamal.alwaysdata.net',user='paakamal',password='modcom2026',database='paakamal_inventory_management_system')

    # create a cursor
    cursor=connection.cursor()

    # sql statement to insert the user inputs
    sql="insert into user_details (user_name,email,phone_number,password,role)values(%s,%s,%s,%s,%s)"

    # prepare the  data
    data=(user_name,email,phone_number,password,role)

    # execute or run
    cursor.execute(sql,data)

    # commit and save
    connection.commit()

    # return a response to the user
    return jsonify({"Message":"Thank You for Joining..."})



# CREATING A SIGNIN API
# create a route
@app.route("/api/signin",methods=["POST"])
def signin():
    # request user inputs
    email=request.form["email"]
    password=request.form["password"]

    # create a connection to mysql
    connection=pymysql.connect(host='mysql-paakamal.alwaysdata.net',user='paakamal',password='modcom2026',database='paakamal_inventory_management_system')
    # create a cursor
    cursor=connection.cursor(pymysql.cursors.DictCursor)

    # sql statement to select
    sql="select * from user_details where email=%s and password=%s"

    # prepare the data
    data=(email,password)

    # execute or run
    cursor.execute(sql,data)

    #Response
    if cursor.rowcount==0:
        return jsonify ({"message":"Login Failed"})
    else:
        user=cursor.fetchone()
        user.pop("password",None)
        return jsonify({"message":"Login Success","user":user})


# CREATING ADD PRODUCT ROUTE
@app.route("/api/add_product",methods=["POST"])
def add_product():

    # request user inputs
    product_name=request.form["product_name"]
    category=request.form["category"]
    product_description=request.form["product_description"]
    product_cost=request.form["product_cost"]
    quantity=request.form["quantity"]
    unit_of_measure=request.form["unit_of_measure"]
    serial_number=request.form["serial_number"]
    expiry_date=request.form["expiry_date"]
    product_photo=request.files["product_photo"]
    offer=request.form["offer"]

    # extract file name
    filename=product_photo.filename
    photo_path=os.path.join(app.config["UPLOAD_FOLDER"],filename)
    product_photo.save(photo_path)

    #connect to mysql database
    connection=pymysql.connect(host='mysql-paakamal.alwaysdata.net',user='paakamal',password='modcom2026',database='paakamal_inventory_management_system')

    # create a cursor
    cursor=connection.cursor()

    # sql statement
    sql="insert into product_details (product_name,category,product_description,product_cost,quantity,unit_of_measure,serial_number,expiry_date,product_photo,offer)values(%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)"

    # prepare data
    data=(product_name,category,product_description,product_cost,quantity,unit_of_measure,serial_number,expiry_date,filename,offer)

    # execute
    cursor.execute(sql,data)

    # commit/save
    connection.commit()

    # response
    return jsonify({"Message":"A product has been added successfully"})

# CREATING GET PRODUCT ROUTE
@app.route("/api/get_product", methods=["GET"])
def get_product():
    
    # create a connection to my sql database
    connection=pymysql.connect(host='mysql-paakamal.alwaysdata.net',user='paakamal',password='modcom2026',database='paakamal_inventory_management_system')

    # create a cursor
    cursor=connection.cursor(pymysql.cursors.DictCursor)

    # sql statement to retrieve data from mysql database
    sql="select * from product_details"

    # execute/run
    cursor.execute(sql)

    # fetch the data from mysql database  to flask
    product=cursor.fetchall()
   
    # response
    return jsonify(product)




# CREATING MPESA ROUTE/END POINT
import requests
import datetime
import base64
from requests.auth import HTTPBasicAuth

@app.route('/api/mpesa_payment', methods=['POST'])
def mpesa_payment():
    if request.method == 'POST':
        amount = request.form['amount']
        phone = request.form['phone']
        # GENERATING THE ACCESS TOKEN
        # create an account on safaricom daraja
        consumer_key = "GTWADFxIpUfDoNikNGqq1C3023evM6UH"
        consumer_secret = "amFbAoUByPV2rM5A"

        api_URL = "https://sandbox.safaricom.co.ke/oauth/v1/generate?grant_type=client_credentials"  # AUTH URL
        r = requests.get(api_URL, auth=HTTPBasicAuth(consumer_key, consumer_secret))

        data = r.json()
        access_token = "Bearer" + ' ' + data['access_token']

        #  GETTING THE PASSWORD
        timestamp = datetime.datetime.today().strftime('%Y%m%d%H%M%S')
        passkey = 'bfb279f9aa9bdbcf158e97dd71a467cd2e0c893059b10f78e6b72ada1ed2c919'
        business_short_code = "174379"
        data = business_short_code + passkey + timestamp
        encoded = base64.b64encode(data.encode())
        password = encoded.decode('utf-8')

        # BODY OR PAYLOAD
        payload = {
            "BusinessShortCode": "174379",
            "Password": "{}".format(password),
            "Timestamp": "{}".format(timestamp),
            "TransactionType": "CustomerPayBillOnline",
            "Amount": amount,  # use 1 when testing
            "PartyA": phone,  # change to your number
            "PartyB": "174379",
            "PhoneNumber": phone,
            "CallBackURL": "https://modcom.co.ke/api/confirmation.php",
            "AccountReference": "account",
            "TransactionDesc": "account"
        }

        # POPULAING THE HTTP HEADER
        headers = {
            "Authorization": access_token,
            "Content-Type": "application/json"
        }

        url = "https://sandbox.safaricom.co.ke/mpesa/stkpush/v1/processrequest"  # C2B URL

        response = requests.post(url, json=payload, headers=headers)
        print(response.text)
        return jsonify({"message": "Please Complete Payment in Your Phone and we will deliver in minutes"})

#Run the app

app.run(debug=True)