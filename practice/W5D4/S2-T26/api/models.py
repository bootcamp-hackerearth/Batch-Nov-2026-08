
from api.extension import db


class Author(db.Model):
    __tablename__ = "authors"

    author_id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    author_name = db.Column(db.String(100), nullable=False)

    # One author can have many books
    books = db.relationship("Book", back_populates="author")


class Book(db.Model):
    __tablename__ = "books"

    book_id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    isbn = db.Column(db.String(20), nullable=False, unique=True)
    title = db.Column(db.String(150), nullable=False)

    author_name_old = db.Column(
        "author", db.String(100), nullable=False
    )

    author_id = db.Column(
        db.Integer,
        db.ForeignKey("authors.author_id"),
        nullable=False
    )

    price = db.Column(db.Numeric(8, 2), nullable=False)

    author = db.relationship("Author", back_populates="books")


class Member(db.Model):
    __tablename__ = "members"

    member_id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(150), nullable=False, unique=True)
    phone = db.Column(db.String(15), nullable=True, unique=True)
