
# S3-T11 – CSS3 Core: Selectors & the Box Model

## Objective
Build a standalone student registration page to practise CSS3 selectors, the CSS box model, sizing units, and display properties.

## Files
```text
S3T11/
├── registration.html
├── style.css
└── README.md
```

## Concepts Implemented

### 1. CSS Selectors
- Universal selector (`*`)
- Element selectors (`body`, `h1`, `button`)
- Class selectors (`.container`, `.registration-card`)
- ID selector (`#email`)
- Group selector (`label, input`)

### 2. CSS Box Model
Applied the following properties to the registration card and form elements:
- `padding` – space inside an element.
- `border` – outline around an element.
- `margin` – space outside an element.
- `box-sizing: border-box` – includes padding and border in the declared element width.

### 3. CSS Units
Used `rem` for padding, margins, and font sizes to provide scalable sizing.

### 4. Display Properties
- `display: block` – displays labels and inputs as block elements.
- `display: none` – hides the success message initially.
- `display: block` – JavaScript displays the success message after form submission.

## How to Run
1. Open `registration.html` in a web browser.
2. Enter a name, email address, and password.
3. Click **Register**.
4. Verify that the registration success message appears.

## Expected Result
A styled student registration card with properly spaced input fields, borders, consistent typography, and a success message that appears after submission.

## Task Status
- [x] Linked external CSS file.
- [x] Applied CSS selectors to headings and inputs.
- [x] Applied padding, border, and margin to the card.
- [x] Set global `box-sizing: border-box`.
- [x] Used `rem` units.
- [x] Implemented success message visibility.
- [ ] Browser testing and evidence capture.
