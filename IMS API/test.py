from flask import *

app=Flask(__name__)

@app.route("/api/weather")
def products():
    return jsonify({"Message":"Todays the weather is raining heavily."})


app.run(debug=True)