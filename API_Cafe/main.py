from flask import Flask, jsonify, render_template, request
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column
from sqlalchemy import Integer, String, Boolean
import random

app = Flask(__name__)

# CREATE DB
class Base(DeclarativeBase):
    pass
# Connect to Database
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///cafes.db'
db = SQLAlchemy(model_class=Base)
db.init_app(app)


# Cafe TABLE Configuration
class Cafe(db.Model):
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    name: Mapped[str] = mapped_column(String(250), unique=True, nullable=False)
    map_url: Mapped[str] = mapped_column(String(500), nullable=False)
    img_url: Mapped[str] = mapped_column(String(500), nullable=False)
    location: Mapped[str] = mapped_column(String(250), nullable=False)
    seats: Mapped[str] = mapped_column(String(250), nullable=False)
    has_toilet: Mapped[bool] = mapped_column(Boolean, nullable=False)
    has_wifi: Mapped[bool] = mapped_column(Boolean, nullable=False)
    has_sockets: Mapped[bool] = mapped_column(Boolean, nullable=False)
    can_take_calls: Mapped[bool] = mapped_column(Boolean, nullable=False)
    coffee_price: Mapped[str] = mapped_column(String(250), nullable=True)

    def to_dict(self):
        dictionary = {}
        # Loop through each column in the data record
        for column in self.__table__.columns:
            # Create a new dictionary entry;
            # where the key is the name of the column
            # and the value is the value of the column
            dictionary[column.name] = getattr(self, column.name)
        return dictionary

with app.app_context():
    db.create_all()

@app.route("/")
def home():
    return render_template("index.html")

@app.route("/random", methods=["GET"])
def get_random_cafe():
    result = db.session.execute(db.select(Cafe))
    all_cafes = result.scalars().all()
    random_cafe = random.choice(all_cafes)
    #Simply convert the random_cafe data record to a dictionary of key-value pairs.
    return jsonify(cafe=random_cafe.to_dict())

@app.route("/all", methods=["GET"])
def get_all_cafes():
    result = db.session.execute(db.select(Cafe))
    all_cafes = result.scalars().all()
    cafes_list = [cafe.to_dict() for cafe in all_cafes]
    return jsonify(cafes=cafes_list)

@app.route("/search", methods=["GET"])
def search_cafes():
    location = request.args.get("loc")
    result = db.session.execute(
        db.select(Cafe).where(Cafe.location == location)
    )
    cafes = result.scalars().all()
    if cafes:
        return jsonify(cafes=[cafe.to_dict() for cafe in cafes])
    else:
        return jsonify(error="No cafes found at that location"), 404


@app.route("/cafes", methods=["POST"])
def add_cafe():
    data = request.get_json()

    new_cafe = Cafe(
        name=data["name"],
        location=data["location"],
        has_wifi=data.get("has_wifi", False)
        #chyba doplnenie z objektu Cafe hore v kode
    )

    db.session.add(new_cafe)
    db.session.commit()

    return jsonify(message="Cafe added successfully"), 201

@app.route("/update-price/<cafe_id>",methods=["PATCH"])
def update_price(cafe_id):
    try:
        cafe = Cafe.query.get(cafe_id)
        cafe.coffee_price = request.args.get("new_price")
        db.session.commit()
        return jsonify(success="Price updated successfully")
    except AttributeError:
        return jsonify(error="Cafe not found"), 404



@app.route("/cafe-closed/<cafe_id>",methods=["DELETE"])
def cafe_closed(cafe_id):
    api_key="TopSecretAPIKey"
    api_key_user = request.args.get("api_key")
    if api_key_user == api_key:
        try:
            cafe = db.get(Cafe,cafe_id)
        except AttributeError:
            return jsonify(error="Cafe not found"), 404
        else:
            db.session.delete(cafe)
            db.session.commit()
            return jsonify(success="Cafe deleted successfully")
    else:
        return jsonify(error={"Forbidden": "Sorry, that's not allowed. Make sure you have the correct api_key."}), 403




# HTTP GET - Read Record

# HTTP POST - Create Record

# HTTP PUT/PATCH - Update Record

# HTTP DELETE - Delete Record


if __name__ == '__main__':
    app.run(debug=True)
