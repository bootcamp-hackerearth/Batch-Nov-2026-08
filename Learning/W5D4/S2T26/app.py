
from flask import Flask, request, jsonify
from sqlalchemy.exc import IntegrityError

from models import (
    Author,
    Book,
    Member,
    SessionLocal,
    create_tables
)

app = Flask(__name__)


# Convert database objects into JSON-friendly dictionaries
def author_data(author):
    return {
        "id": author.id,
        "name": author.name
    }


def book_data(book):
    return {
        "id": book.id,
        "title": book.title,
        "author_id": book.author_id,
        "author_name": book.author.name
    }


def member_data(member):
    return {
        "id": member.id,
        "name": member.name,
        "email": member.email
    }


# ---------------- AUTHORS CRUD ----------------

@app.route("/api/authors", methods=["POST"])
def create_author():
    data = request.get_json(silent=True) or {}

    if not data.get("name"):
        return jsonify({"error": "Author name is required"}), 400

    with SessionLocal() as session:
        author = Author(name=data["name"])
        session.add(author)
        session.commit()
        return jsonify(author_data(author)), 201


@app.route("/api/authors", methods=["GET"])
def get_authors():
    with SessionLocal() as session:
        authors = session.query(Author).all()
        return jsonify([author_data(a) for a in authors]), 200


@app.route("/api/authors/<int:author_id>", methods=["GET"])
def get_author(author_id):
    with SessionLocal() as session:
        author = session.get(Author, author_id)

        if author is None:
            return jsonify({"error": "Author not found"}), 404

        return jsonify(author_data(author)), 200


@app.route("/api/authors/<int:author_id>", methods=["PUT"])
def update_author(author_id):
    data = request.get_json(silent=True) or {}

    with SessionLocal() as session:
        author = session.get(Author, author_id)

        if author is None:
            return jsonify({"error": "Author not found"}), 404

        if not data.get("name"):
            return jsonify({"error": "Author name is required"}), 400

        author.name = data["name"]
        session.commit()

        return jsonify(author_data(author)), 200


@app.route("/api/authors/<int:author_id>", methods=["DELETE"])
def delete_author(author_id):
    with SessionLocal() as session:
        author = session.get(Author, author_id)

        if author is None:
            return jsonify({"error": "Author not found"}), 404

        if author.books:
            return jsonify({
                "error": "Delete this author's books first"
            }), 409

        session.delete(author)
        session.commit()

        return jsonify({"message": "Author deleted successfully"}), 200


# ---------------- BOOKS CRUD ----------------

@app.route("/api/books", methods=["POST"])
def create_book():
    data = request.get_json(silent=True) or {}

    if not data.get("title") or not data.get("author_id"):
        return jsonify({
            "error": "Title and author_id are required"
        }), 400

    with SessionLocal() as session:
        author = session.get(Author, data["author_id"])

        if author is None:
            return jsonify({"error": "Author not found"}), 404

        book = Book(
            title=data["title"],
            author_id=data["author_id"]
        )

        session.add(book)
        session.commit()

        return jsonify(book_data(book)), 201


@app.route("/api/books", methods=["GET"])
def get_books():
    with SessionLocal() as session:
        books = session.query(Book).all()
        return jsonify([book_data(b) for b in books]), 200


@app.route("/api/books/<int:book_id>", methods=["GET"])
def get_book(book_id):
    with SessionLocal() as session:
        book = session.get(Book, book_id)

        if book is None:
            return jsonify({"error": "Book not found"}), 404

        return jsonify(book_data(book)), 200


@app.route("/api/books/<int:book_id>", methods=["PUT"])
def update_book(book_id):
    data = request.get_json(silent=True) or {}

    with SessionLocal() as session:
        book = session.get(Book, book_id)

        if book is None:
            return jsonify({"error": "Book not found"}), 404

        if "title" in data:
            if not data["title"]:
                return jsonify({"error": "Title cannot be empty"}), 400
            book.title = data["title"]

        if "author_id" in data:
            author = session.get(Author, data["author_id"])

            if author is None:
                return jsonify({"error": "Author not found"}), 404

            book.author_id = data["author_id"]

        session.commit()

        return jsonify(book_data(book)), 200


@app.route("/api/books/<int:book_id>", methods=["DELETE"])
def delete_book(book_id):
    with SessionLocal() as session:
        book = session.get(Book, book_id)

        if book is None:
            return jsonify({"error": "Book not found"}), 404

        session.delete(book)
        session.commit()

        return jsonify({"message": "Book deleted successfully"}), 200


# ---------------- MEMBERS CRUD ----------------

@app.route("/api/members", methods=["POST"])
def create_member():
    data = request.get_json(silent=True) or {}

    if not data.get("name") or not data.get("email"):
        return jsonify({
            "error": "Name and email are required"
        }), 400

    with SessionLocal() as session:
        member = Member(
            name=data["name"],
            email=data["email"]
        )

        session.add(member)

        try:
            session.commit()
        except IntegrityError:
            session.rollback()
            return jsonify({"error": "Email already exists"}), 409

        return jsonify(member_data(member)), 201


@app.route("/api/members", methods=["GET"])
def get_members():
    with SessionLocal() as session:
        members = session.query(Member).all()
        return jsonify([member_data(m) for m in members]), 200


@app.route("/api/members/<int:member_id>", methods=["GET"])
def get_member(member_id):
    with SessionLocal() as session:
        member = session.get(Member, member_id)

        if member is None:
            return jsonify({"error": "Member not found"}), 404

        return jsonify(member_data(member)), 200


@app.route("/api/members/<int:member_id>", methods=["PUT"])
def update_member(member_id):
    data = request.get_json(silent=True) or {}

    with SessionLocal() as session:
        member = session.get(Member, member_id)

        if member is None:
            return jsonify({"error": "Member not found"}), 404

        if "name" in data:
            member.name = data["name"]

        if "email" in data:
            member.email = data["email"]

        try:
            session.commit()
        except IntegrityError:
            session.rollback()
            return jsonify({"error": "Email already exists"}), 409

        return jsonify(member_data(member)), 200


@app.route("/api/members/<int:member_id>", methods=["DELETE"])
def delete_member(member_id):
    with SessionLocal() as session:
        member = session.get(Member, member_id)

        if member is None:
            return jsonify({"error": "Member not found"}), 404

        session.delete(member)
        session.commit()

        return jsonify({"message": "Member deleted successfully"}), 200


@app.route("/", methods=["GET"])
def home():
    return jsonify({
        "message": "Library Management API is running"
    }), 200


if __name__ == "__main__":
    create_tables()
    app.run(debug=True)
