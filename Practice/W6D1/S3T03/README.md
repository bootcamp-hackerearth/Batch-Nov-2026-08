# S3-T03: POS Base Layout Using HTML5, Bootstrap 5 and CSS Variables

## 1. Objective
Create the basic frontend layout for the POS (Point of Sale) and In-Store Transaction Management system.

## 2. Technologies Used
- HTML5 – Defines the webpage structure.
- Bootstrap 5 – Provides responsive layout and navigation styling.
- CSS3 – Adds custom styling.
- Flask – Connects the HTML page to the backend.

## 3. Project Structure

```text
pos/
│
├── api/
│   └── app.py
│
├── templates/
│   └── index.html
│
└── static/
    └── css/
        └── style.css
```

## 4. HTML5 Semantic Elements

| Element | Purpose |
|---|---|
| `<header>` | Displays the page title |
| `<nav>` | Contains navigation links |
| `<main>` | Contains the main page content |
| `<section>` | Groups related content |
| `<footer>` | Displays copyright information |

## 5. Bootstrap 5

Bootstrap 5 is a CSS framework used to create responsive and attractive webpages.

Classes used in this task:

- `container` – Creates a responsive content area.
- `navbar` – Creates navigation.
- `navbar-dark` – Provides dark navigation styling.
- `bg-dark` – Sets a dark background.
- `nav-link` – Styles navigation links.
- `mt-4` – Adds top margin.

Bootstrap is included using its CDN stylesheet.

## 6. CSS Variables

CSS variables store reusable values.

```css
:root {
    --primary-color: #212529;
    --background-color: #f8f9fa;
    --text-color: #212529;
}
```

Usage:

```css
body {
    background-color: var(--background-color);
    color: var(--text-color);
}
```

**Benefit:** If we want to change the primary colour, we can update the variable in one place instead of changing multiple CSS rules.

## 7. Flask Integration

Flask uses `render_template()` to display HTML pages.

```python
from flask import Flask, render_template

app = Flask(
    __name__,
    template_folder="../templates",
    static_folder="../static"
)

@app.route("/")
def home():
    return render_template("index.html")
```

- `Flask(__name__)` creates the Flask application.
- `template_folder` identifies the HTML templates folder.
- `static_folder` identifies the CSS and other static files.
- `render_template()` loads the HTML page.


## 10. Conclusion

Successfully created the base layout for the POS Management System using HTML5, Bootstrap 5, CSS variables and Flask integration.