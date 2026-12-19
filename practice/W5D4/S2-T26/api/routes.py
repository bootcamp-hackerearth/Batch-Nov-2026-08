
from flask import Blueprint, request, jsonify
from api.extension import db
from api.models import Book, Author

books_bp = Blueprint("books", __name__, url_prefix="/api/books")


# GET - View all books
@books_bp.route("/", methods=["GET"])
def get_books():
    books = Book.query.all()

    result = []
    for book in books:
        result.append({
            "book_id": book.book_id,
            "isbn": book.isbn,
            "title": book.title,
            "author_id": book.author_id,
            "author_name": book.author.author_name,
            "price": float(book.price)
        })

    return jsonify(result), 200


# GET - View one book
@books_bp.route("/<int:book_id>", methods=["GET"])
def get_book(book_id):
    book = db.session.get(Book, book_id)

    if not book:
        return jsonify({"message": "Book not found"}), 404

    return jsonify({
        "book_id": book.book_id,
        "isbn": book.isbn,
        "title": book.title,
        "author_id": book.author_id,
        "author_name": book.author.author_name,
        "price": float(book.price)
    }), 200


# POST - Add a book
@books_bp.route("/", methods=["POST"])
def add_book():
    data = request.get_json()

    if not data:
        return jsonify({"message": "JSON data required"}), 400

    author = db.session.get(Author, data.get("author_id"))

    if not author:
        return jsonify({"message": "Author not found"}), 404

    book = Book(
    isbn=data["isbn"],
    title=data["title"],
    author_name_old=author.author_name,
    author_id=author.author_id,
    price=data["price"]
)

    db.session.add(book)
    db.session.commit()

    return jsonify({"message": "Book added successfully"}), 201


# PUT - Update a book
@books_bp.route("/<int:book_id>", methods=["PUT"])
def update_book(book_id):
    book = db.session.get(Book, book_id)

    if not book:
        return jsonify({"message": "Book not found"}), 404

    data = request.get_json()

    book.isbn = data["isbn"]
    book.title = data["title"]
    book.price = data["price"]

    if "author_id" in data:
        author = db.session.get(Author, data["author_id"])

        if not author:
            return jsonify({"message": "Author not found"}), 404

        book.author_id = author.author_id

    db.session.commit()

    return jsonify({"message": "Book updated successfully"}), 200


# DELETE - Delete a book
@books_bp.route("/<int:book_id>", methods=["DELETE"])
def delete_book(book_id):
    book = db.session.get(Book, book_id)

    if not book:
        return jsonify({"message": "Book not found"}), 404

    db.session.delete(book)
    db.session.commit()

    return jsonify({"message": "Book deleted successfully"}), 200

# GET - View all authors
@books_bp.route("/authors", methods=["GET"])
def get_authors():
    authors = Author.query.all()

    result = []

    for author in authors:
        result.append({
            "author_id": author.author_id,
            "author_name": author.author_name
        })

    return jsonify(result), 200
# POST - Add a new author
@books_bp.route("/authors", methods=["POST"])
def add_author():
    data = request.get_json()

    if not data or not data.get("author_name"):
        return jsonify({"message": "Author name is required"}), 400

    author = Author(
        author_name=data["author_name"]
    )

    db.session.add(author)
    db.session.commit()

    return jsonify({
        "message": "Author added successfully",
        "author_id": author.author_id
    }), 201
# PUT - Update an author
@books_bp.route("/authors/<int:author_id>", methods=["PUT"])
def update_author(author_id):
    author = db.session.get(Author, author_id)

    if not author:
        return jsonify({"message": "Author not found"}), 404

    data = request.get_json()

    if not data or not data.get("author_name"):
        return jsonify({"message": "Author name is required"}), 400

    author.author_name = data["author_name"]

    db.session.commit()

    return jsonify({
        "message": "Author updated successfully"
    }), 200
# DELETE - Delete an author
@books_bp.route("/authors/<int:author_id>", methods=["DELETE"])
def delete_author(author_id):
    author = db.session.get(Author, author_id)

    if not author:
        return jsonify({"message": "Author not found"}), 404

    if author.books:
        return jsonify({
            "message": "Cannot delete author because books are associated with this author"
        }), 409

    db.session.delete(author)
    db.session.commit()

    return jsonify({
        "message": "Author deleted successfully"
    }), 200
