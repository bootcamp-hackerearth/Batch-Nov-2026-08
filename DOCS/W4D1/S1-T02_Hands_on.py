from flask import Flask , jsonify, request


app=Flask(__name__)
items=[{'id':1, 'name':'apple', 'price':10}]


@app.route('/')
def index():
    return jsonify({"status":"Running"}),200

@app.route('/items', methods=["GET", 'POST'])
def list_items():
    if request.method=='GET':
        return jsonify({"items":items}), 200

    json_data=request.get_json()
    if 'name' not in json_data or 'price' not in json_data:
        return jsonify({"message":'bad request'}),400

    id=json_data.get('id')
    name=json_data.get('name')
    price=json_data.get('price')

    new_item={'id':id, 'name':name,'price':price}
    items.append(new_item)
    return jsonify(items), 201

@app.route('/items/<int:item_id>', methods=["GET"])
def get_items(item_id):
    for item in items:
        if item['id']==item_id:
            return jsonify({"item found": item}),200
        return jsonify({"message":'not found'}),404
if __name__=='__main__':
    app.run(debug=True)
