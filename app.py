from flask import Flask, render_template, request, redirect, url_for
from pymongo import MongoClient

app = Flask(__name__)

# ---- MongoDB Connection ----
client = MongoClient("mongodb://localhost:27017/")  # or your Atlas URI
db = client["real_estate_crm"]

clients_col = db["clients"]
properties_col = db["properties"]
deals_col = db["deals"]

# ---- ROUTES ----

@app.route('/')
def dashboard():
    total_clients = clients_col.count_documents({})
    total_properties = properties_col.count_documents({})
    total_deals = deals_col.count_documents({})
    closed_deals = deals_col.count_documents({'status': 'Closed'})

    return render_template('dashboard.html',
                           total_clients=total_clients,
                           total_properties=total_properties,
                           total_deals=total_deals,
                           closed_deals=closed_deals)

@app.route('/clients', methods=['GET', 'POST'])
def clients():
    if request.method == 'POST':
        name = request.form['name']
        email = request.form['email']
        phone = request.form['phone']
        clients_col.insert_one({'name': name, 'email': email, 'phone': phone})
        return redirect(url_for('clients'))

    all_clients = list(clients_col.find())
    return render_template('clients.html', clients=all_clients)

@app.route('/delete_client/<id>')
def delete_client(id):
    from bson import ObjectId
    clients_col.delete_one({'_id': ObjectId(id)})
    return redirect(url_for('clients'))

@app.route('/properties', methods=['GET', 'POST'])
def properties():
    if request.method == 'POST':
        title = request.form['title']
        location = request.form['location']
        price = request.form['price']
        status = request.form['status']
        properties_col.insert_one({'title': title, 'location': location, 'price': price, 'status': status})
        return redirect(url_for('properties'))

    all_props = list(properties_col.find())
    return render_template('properties.html', properties=all_props)

from bson import ObjectId

@app.route('/deals', methods=['GET', 'POST'])
def deals():
    if request.method == 'POST':
        client_id = ObjectId(request.form['client'])
        property_id = ObjectId(request.form['property'])
        status = request.form['status']

        deals_col.insert_one({
            'client_id': client_id,
            'property_id': property_id,
            'status': status
        })
        return redirect(url_for('deals'))

    # Fetch all deals and join with client/property names
    all_deals = []
    for deal in deals_col.find():
        if 'client_id' in deal and 'property_id' in deal:
            client = clients_col.find_one({'_id': deal['client_id']})
            prop = properties_col.find_one({'_id': deal['property_id']})
            client_name = client['name'] if client else 'Unknown'
            property_title = prop['title'] if prop else 'Unknown'
        else:
            client_name = deal.get('client', 'Unknown')
            property_title = deal.get('property', 'Unknown')

        all_deals.append({
            'client_name': client_name,
            'property_title': property_title,
            'status': deal['status']
        })

    # ✅ You need to pass these lists to your deals.html form
    clients_list = list(clients_col.find())
    properties_list = list(properties_col.find())

    return render_template('deals.html',
                           deals=all_deals,
                           clients=clients_list,
                           properties=properties_list)


if __name__ == '__main__':
    app.run(debug=True)
