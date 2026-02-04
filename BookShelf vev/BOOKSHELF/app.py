from datetime import timedelta
from functools import wraps

from flask import Flask, render_template, request, redirect, url_for, session, flash

app = Flask(__name__)
app.secret_key = 'dev-secret-key-change-in-production'
app.permanent_session_lifetime = timedelta(minutes=5)

# Hardcoded user for demo purposes
DEMO_USER = {'username': 'admin', 'password': 'admin'}


def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'username' not in session:
            flash('Vous devez vous connecter pour acceder a cette page.')
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated_function


books_list = [
    {"id": 1, "title": "lune", "author": "victor"},
    {"id": 2, "title": "soleil", "author": "Amadou"},
    {"id": 3, "title": "etoile", "author": "Amine"},
]


@app.route('/')
def index():
    return redirect(url_for('login'))


@app.route('/login', methods=['GET', 'POST'])
def login():
    if 'username' in session:
        return redirect(url_for('dashboard'))

    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')

        if username == DEMO_USER['username'] and password == DEMO_USER['password']:
            session.permanent = True
            session['username'] = username
            flash('Connexion reussie!')
            return redirect(url_for('dashboard'))
        else:
            flash('Identifiants invalides.')

    return render_template('login.html')


@app.route('/dashboard')
@login_required
def dashboard():
    return render_template('dashboard.html', username=session['username'])


@app.route('/logout')
@login_required
def logout():
    session.clear()
    flash('Vous avez ete deconnecte.')
    return redirect(url_for('login'))


if __name__ == '__main__':
    app.run(debug=True)


@app.route("/books")
@login_required
def books_list():
    # 1. Récupération des paramètres de l'URL
    query = request.args.get('q', '').lower()
    author_filter = request.args.get('author', '')
    page = int(request.args.get('page', 1))
    per_page = 5

    # 2. FILTRAGE (Recherche + Auteur)
    filtered_books = books_list
    if query:
        filtered_books = [b for b in filtered_books if query in b['title'].lower()]
    
    if author_filter:
        filtered_books = [b for b in filtered_books if b['author'] == author_filter]

    # 3. PAGINATION (Calcul du découpage)
    total_results = len(filtered_books)
    total_pages = (total_results + per_page - 1) // per_page
    start = (page - 1) * per_page
    end = start + per_page
    
    books_to_show = filtered_books[start:end]

    # Liste des auteurs pour le menu déroulant
    authors_list = sorted(list(set(b['author'] for b in books_list)))

    return render_template(
        "book.html",
        books=books_to_show,
        authors=authors_list,
        page=page,
        total_pages=total_pages,
        current_search=query,
        current_author=author_filter
    )




from flask import render_template, request, redirect, url_for, flash, session

@app.route("/books/add", methods=["GET", "POST"])
@login_required
def ajouts():
    if request.method == "POST":
        # 1. Récupération des données
        title = request.form.get("title", "").strip()
        author = request.form.get("author", "").strip()

        # 2. Validation
        errors = False
        if not title:
            flash("Le titre est obligatoire.", "error")
            errors = True
        if not author:
            flash("L'auteur est obligatoire.", "error")
            errors = True

        if errors:
            return render_template("ajout.html", title=title, author=author)

        #
        new_id = max(b['id'] for b in books_list) + 1 if books_list else 1
        books_list.append({
            "id": new_id,
            "title": title,
            "author": author,
        })
        
        flash(f"Le livre '{title}' a été ajouté !", "success")
        return redirect(url_for("books_list"))

    # Affichage du formulaire vide (GET)
    return render_template("ajout.html")


@app.route("/books/edit/<int:book_id>", methods=["GET", "POST"])
@login_required
def edit_book(book_id):
    book = next((b for b in books_list if b['id'] == book_id), None)
    if not book:
        flash("Livre non trouvé.", "error")
        return redirect(url_for('books_list'))

    if request.method == "POST":
        title = request.form.get("title", "").strip()
        author = request.form.get("author", "").strip()

        errors = False
        if not title:
            flash("Le titre est obligatoire.", "error")
            errors = True
        if not author:
            flash("L'auteur est obligatoire.", "error")
            errors = True

        if errors:
            return render_template("edit.html", book=book, title=title, author=author)

        book['title'] = title
        book['author'] = author
        flash(f"Le livre '{title}' a été modifié !", "success")
        return redirect(url_for("books_list"))

    return render_template("edit.html", book=book)


@app.route("/books/delete/<int:book_id>", methods=["GET", "POST"])
@login_required
def delete_book(book_id):
    book = next((b for b in books_list if b['id'] == book_id), None)
    if not book:
        flash("Livre non trouvé.", "error")
        return redirect(url_for('books_list'))

    if request.method == "POST":
        # Remove the book from the list
        books_list.remove(book)
        flash(f"Le livre '{book['title']}' a été supprimé !", "success")
        return redirect(url_for("books_list"))

    # GET request: show confirmation page
    return render_template("delete.html", book=book)
