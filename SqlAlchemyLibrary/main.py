from flask import Flask, render_template, request, redirect, url_for
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy.orm import Mapped, mapped_column
from sqlalchemy import Integer, String, Float

app = Flask(__name__)
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///books.db"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

db = SQLAlchemy(app)

#MODEL
class Book(db.Model):
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    title: Mapped[str] = mapped_column(String(250), nullable=False)
    author: Mapped[str] = mapped_column(String(250), nullable=False)
    rating: Mapped[float] = mapped_column(Float, nullable=False)

    def __repr__(self):
        return f"<Book {self.title}>"

# CREATING TABLES
with app.app_context():
    db.create_all()

@app.route("/")
def home():
    books = db.session.execute(db.select(Book)).scalars().all()
    return render_template("index.html", books=books)

@app.route("/add", methods=["GET", "POST"])
def add():
    if request.method == "POST":
        try:
            rating = float(request.form["rating"])
        except ValueError:
            return "Rating must be a number", 400
        new_book = Book(
            title=request.form["title"],
            author=request.form["author"],
            rating=rating
        )
        db.session.add(new_book)
        db.session.commit()
        return redirect(url_for("home"))
    return render_template("add.html")

# UPDATING RATING
@app.route("/update_rating/<int:book_id>", methods=["GET", "POST"])
def update_rating(book_id):
    book = db.get_or_404(Book, book_id)
    if request.method == "POST":
        try:
            new_rating = float(request.form["rating"])
            if not (0 <= new_rating <= 10):
                return "Rating must be between 0 and 10", 400
        except ValueError:
            return "Rating must be a number", 400

        book.rating = new_rating
        db.session.commit()
        return redirect(url_for("home"))

    return render_template("update.html", book=book)

if __name__ == "__main__":
    app.run(debug=True)

