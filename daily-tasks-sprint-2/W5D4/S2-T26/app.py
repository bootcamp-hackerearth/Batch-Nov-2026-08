
from flask import Flask, request, jsonify
from sqlalchemy.exc import IntegrityError

from extensions import db
from models import Author, Book, Member


def create_app():
    app = Flask(__name__)

    # MySQL database configuration
    app.config["SQLALCHEMY_DATABASE_URI"] = (
        "mysql+pymysql://root:Kiru%40123@localhost:3306/library_db"
    )
    app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

    db.init_app(app)

    # -------------------------------
    # Common error response
    # -------------------------------

    @app.errorhandler(404)
    def not_found(error):
        return jsonify({
            "success": False,
            "message": "Resource not found"
        }), 404

    @app.errorhandler(405)
    def method_not_allowed(error):
        return jsonify({
            "success": False,
            "message": "Method not allowed"
        }), 405

    # -------------------------------
    # HOME ROUTE
    # -------------------------------

    @app.route("/")
    def home():
        return jsonify({
            "success": True,
            "message": "Library ORM API is running"
        })

    # =================================================
    # AUTHOR CRUD
    # =================================================

    @app.route("/api/v1/authors", methods=["POST"])
    def create_author():
        data = request.get_json(silent=True) or {}

        if not isinstance(data.get("name"), str) or not data["name"].strip():
            return jsonify({
                "success": False,
                "message": "Author name is required"
            }), 400

        author = Author(
            name=data["name"].strip(),
            country=data.get("country")
        )

        try:
            db.session.add(author)
            db.session.commit()

            return jsonify({
                "success": True,
                "message": "Author created",
                "data": {
                    "author_id": author.author_id,
                    "name": author.name,
                    "country": author.country
                }
            }), 201

        except IntegrityError:
            db.session.rollback()
            return jsonify({
                "success": False,
                "message": "Author already exists"
            }), 409

    @app.route("/api/v1/authors", methods=["GET"])
    def get_authors():
        authors = Author.query.all()

        return jsonify({
            "success": True,
            "data": [{
                "author_id": a.author_id,
                "name": a.name,
                "country": a.country,
                "books": [{
                    "book_id": b.book_id,
                    "title": b.title
                } for b in a.books]
            } for a in authors]
        }), 200

    @app.route("/api/v1/authors/<int:author_id>", methods=["GET"])
    def get_author(author_id):
        author = db.session.get(Author, author_id)

        if not author:
            return jsonify({
                "success": False,
                "message": "Author not found"
            }), 404

        return jsonify({
            "success": True,
            "data": {
                "author_id": author.author_id,
                "name": author.name,
                "country": author.country,
                "books": [{
                    "book_id": b.book_id,
                    "title": b.title
                } for b in author.books]
            }
        }), 200

    @app.route("/api/v1/authors/<int:author_id>", methods=["PUT"])
    def update_author(author_id):
        author = db.session.get(Author, author_id)

        if not author:
            return jsonify({
                "success": False,
                "message": "Author not found"
            }), 404

        data = request.get_json(silent=True) or {}

        if "name" in data:
            if not isinstance(data["name"], str) or not data["name"].strip():
                return jsonify({
                    "success": False,
                    "message": "Author name cannot be empty"
                }), 400
            author.name = data["name"].strip()

        if "country" in data:
            author.country = data["country"]

        try:
            db.session.commit()
            return jsonify({
                "success": True,
                "message": "Author updated"
            }), 200
        except IntegrityError:
            db.session.rollback()
            return jsonify({
                "success": False,
                "message": "Author name already exists"
            }), 409

    @app.route("/api/v1/authors/<int:author_id>", methods=["DELETE"])
    def delete_author(author_id):
        author = db.session.get(Author, author_id)

        if not author:
            return jsonify({
                "success": False,
                "message": "Author not found"
            }), 404

        try:
            db.session.delete(author)
            db.session.commit()

            return jsonify({
                "success": True,
                "message": "Author deleted"
            }), 200

        except IntegrityError:
            db.session.rollback()
            return jsonify({
                "success": False,
                "message": "Cannot delete author because books are linked"
            }), 409

    # =================================================
    # BOOK CRUD
    # =================================================

    @app.route("/api/v1/books", methods=["POST"])
    def create_book():
        data = request.get_json(silent=True) or {}

        required = ["title", "isbn", "author_id"]

        if any(field not in data for field in required):
            return jsonify({
                "success": False,
                "message": "title, isbn and author_id are required"
            }), 400

        if not isinstance(data["title"], str) or not data["title"].strip():
            return jsonify({
                "success": False,
                "message": "Book title cannot be empty"
            }), 400

        if not isinstance(data["isbn"], str) or not data["isbn"].strip():
            return jsonify({
                "success": False,
                "message": "ISBN cannot be empty"
            }), 400

        author = db.session.get(Author, data["author_id"])

        if not author:
            return jsonify({
                "success": False,
                "message": "Author not found"
            }), 404

        book = Book(
            title=data["title"].strip(),
            isbn=data["isbn"].strip(),
            published_year=data.get("published_year"),
            author_id=author.author_id
        )

        try:
            db.session.add(book)
            db.session.commit()

            return jsonify({
                "success": True,
                "message": "Book created",
                "data": {
                    "book_id": book.book_id,
                    "title": book.title,
                    "isbn": book.isbn,
                    "author_id": book.author_id
                }
            }), 201

        except IntegrityError:
            db.session.rollback()
            return jsonify({
                "success": False,
                "message": "ISBN already exists or data is invalid"
            }), 409

    @app.route("/api/v1/books", methods=["GET"])
    def get_books():
        books = Book.query.all()

        return jsonify({
            "success": True,
            "data": [{
                "book_id": b.book_id,
                "title": b.title,
                "isbn": b.isbn,
                "published_year": b.published_year,
                "author_id": b.author_id,
                "author_name": b.author.name
            } for b in books]
        }), 200

    @app.route("/api/v1/books/<int:book_id>", methods=["GET"])
    def get_book(book_id):
        book = db.session.get(Book, book_id)

        if not book:
            return jsonify({
                "success": False,
                "message": "Book not found"
            }), 404

        return jsonify({
            "success": True,
            "data": {
                "book_id": book.book_id,
                "title": book.title,
                "isbn": book.isbn,
                "published_year": book.published_year,
                "author_id": book.author_id,
                "author_name": book.author.name
            }
        }), 200

    @app.route("/api/v1/books/<int:book_id>", methods=["PUT"])
    def update_book(book_id):
        book = db.session.get(Book, book_id)

        if not book:
            return jsonify({
                "success": False,
                "message": "Book not found"
            }), 404

        data = request.get_json(silent=True) or {}

        if "title" in data:
            if not isinstance(data["title"], str) or not data["title"].strip():
                return jsonify({
                    "success": False,
                    "message": "Book title cannot be empty"
                }), 400
            book.title = data["title"].strip()

        if "isbn" in data:
            if not isinstance(data["isbn"], str) or not data["isbn"].strip():
                return jsonify({
                    "success": False,
                    "message": "ISBN cannot be empty"
                }), 400
            book.isbn = data["isbn"].strip()

        if "published_year" in data:
            book.published_year = data["published_year"]

        if "author_id" in data:
            author = db.session.get(Author, data["author_id"])

            if not author:
                return jsonify({
                    "success": False,
                    "message": "Author not found"
                }), 404

            book.author_id = author.author_id

        try:
            db.session.commit()
            return jsonify({
                "success": True,
                "message": "Book updated"
            }), 200

        except IntegrityError:
            db.session.rollback()
            return jsonify({
                "success": False,
                "message": "ISBN already exists or data is invalid"
            }), 409

    @app.route("/api/v1/books/<int:book_id>", methods=["DELETE"])
    def delete_book(book_id):
        book = db.session.get(Book, book_id)

        if not book:
            return jsonify({
                "success": False,
                "message": "Book not found"
            }), 404

        db.session.delete(book)
        db.session.commit()

        return jsonify({
            "success": True,
            "message": "Book deleted"
        }), 200

    # =================================================
    # MEMBER CRUD
    # =================================================

    @app.route("/api/v1/members", methods=["POST"])
    def create_member():
        data = request.get_json(silent=True) or {}

        if not data.get("member_name") or not data.get("email"):
            return jsonify({
                "success": False,
                "message": "Member name and email are required"
            }), 400

        member = Member(
            member_name=data["member_name"],
            email=data["email"],
            phone=data.get("phone")
        )

        try:
            db.session.add(member)
            db.session.commit()

            return jsonify({
                "success": True,
                "message": "Member created",
                "data": {
                    "member_id": member.member_id,
                    "member_name": member.member_name,
                    "email": member.email,
                    "phone": member.phone
                }
            }), 201

        except IntegrityError:
            db.session.rollback()
            return jsonify({
                "success": False,
                "message": "Email already exists"
            }), 409

    @app.route("/api/v1/members", methods=["GET"])
    def get_members():
        members = Member.query.all()

        return jsonify({
            "success": True,
            "data": [{
                "member_id": m.member_id,
                "member_name": m.member_name,
                "email": m.email,
                "phone": m.phone
            } for m in members]
        }), 200

    @app.route("/api/v1/members/<int:member_id>", methods=["GET"])
    def get_member(member_id):
        member = db.session.get(Member, member_id)

        if not member:
            return jsonify({
                "success": False,
                "message": "Member not found"
            }), 404

        return jsonify({
            "success": True,
            "data": {
                "member_id": member.member_id,
                "member_name": member.member_name,
                "email": member.email,
                "phone": member.phone
            }
        }), 200

    @app.route("/api/v1/members/<int:member_id>", methods=["PUT"])
    def update_member(member_id):
        member = db.session.get(Member, member_id)

        if not member:
            return jsonify({
                "success": False,
                "message": "Member not found"
            }), 404

        data = request.get_json(silent=True) or {}

        if "member_name" in data:
            member.member_name = data["member_name"]

        if "email" in data:
            member.email = data["email"]

        if "phone" in data:
            member.phone = data["phone"]

        try:
            db.session.commit()
            return jsonify({
                "success": True,
                "message": "Member updated"
            }), 200

        except IntegrityError:
            db.session.rollback()
            return jsonify({
                "success": False,
                "message": "Email already exists"
            }), 409

    @app.route("/api/v1/members/<int:member_id>", methods=["DELETE"])
    def delete_member(member_id):
        member = db.session.get(Member, member_id)

        if not member:
            return jsonify({
                "success": False,
                "message": "Member not found"
            }), 404

        db.session.delete(member)
        db.session.commit()

        return jsonify({
            "success": True,
            "message": "Member deleted"
        }), 200

    return app


app = create_app()

if __name__ == "__main__":
    app.run(debug=True, port=5000)
