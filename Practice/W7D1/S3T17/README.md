# S3-T17 – Flexbox Layouts: Guided Hands-on Practice

## 1. Objective

The objective of this exercise is to understand and implement CSS Flexbox layouts using practical examples.

Flexbox is a one-dimensional CSS layout system used to arrange elements in rows or columns. It helps create flexible and responsive webpage layouts.

## 2. Technologies Used

- HTML5 – To create the webpage structure.
- CSS3 – To style the webpage and implement Flexbox.
- Visual Studio Code – Code editor.
- Web Browser – To run and verify the webpage.

## 3. Exercises Implemented

### Exercise 1: Navigation Bar

**Objective:** Create a navigation bar using `justify-content: space-between`.

**Implementation:**
- Created a navigation bar using the HTML `<nav>` element.
- Used `display: flex` to arrange the logo and navigation links horizontally.
- Used `justify-content: space-between` to position the logo on the left and navigation links on the right.
- Used `align-items: center` for vertical alignment.
- Used `gap` to create spacing between navigation links.

**Important CSS properties:**
- `display: flex`
- `justify-content: space-between`
- `align-items: center`
- `gap`

### Exercise 2: Wrapping Product Cards

**Objective:** Create product cards using `flex-wrap` and `gap`.

**Implementation:**
- Created five product cards representing retail products: Rice, Sugar, Milk, Bread and Tea.
- Used `display: flex` to arrange the cards horizontally.
- Used `flex-wrap: wrap` to move cards to the next row when horizontal space is insufficient.
- Used `gap: 20px` to maintain consistent spacing between cards.
- Used `flex: 1 1 180px` to allow cards to grow and shrink with a preferred base width of 180px.

**Important CSS properties:**
- `display: flex`
- `flex-wrap: wrap`
- `gap`
- `flex-grow`
- `flex-shrink`
- `flex-basis`

### Exercise 3: Three-Column Layout

**Objective:** Create a three-column layout with a middle card approximately twice as wide as the side cards using `flex-grow`.

**Implementation:**
- Created three cards: Left Card, Middle Card and Right Card.
- Used `display: flex` to arrange the cards horizontally.
- Used `flex: 1 1 0` for the three cards.
- Used `flex-grow: 2` on the middle card.
- The side cards have a growth factor of 1, while the middle card has a growth factor of 2.

**Expected width ratio:**

Left Card : Middle Card : Right Card = 1 : 2 : 1

**Important CSS properties:**
- `display: flex`
- `flex-grow`
- `flex-shrink`
- `flex-basis`
- `gap`

## 4. Responsive Design

Implemented a CSS media query for screens with a maximum width of 600px.

- The three-column layout changes to a vertical layout using `flex-direction: column`.
- The navigation bar changes to a vertical arrangement.
- Navigation links can wrap and remain centered.
- Product cards automatically wrap based on the available width.

## 5. Project Structure

```text
Practice/
└── S3-T17-Flexbox/
    ├── index.html
    ├── style.css
    └── README.md
```

## 6. Key Concepts Learned

| Concept | Purpose |
|---|---|
| `display: flex` | Activates Flexbox |
| `flex-direction` | Controls row or column direction |
| `justify-content` | Aligns items along the main axis |
| `align-items` | Aligns items along the cross axis |
| `flex-wrap` | Allows items to move to another row |
| `gap` | Adds spacing between items |
| `flex-grow` | Controls how items use available free space |
| `flex-shrink` | Controls how items shrink |
| `flex-basis` | Defines the initial main size of an item |
| `@media` | Applies responsive styles based on screen conditions |

## 7. Verification

The following checks should be performed in the browser:

1. Verify that the navigation logo appears on the left and links on the right.
2. Verify that product cards appear in rows and wrap when the browser width decreases.
3. Verify that the middle card is approximately twice as wide as either side card on a sufficiently wide screen.
4. Verify that the three-column layout stacks vertically on screens 600px wide or less.
5. Verify that the webpage displays without HTML or CSS errors.

## 8. Conclusion

Successfully practised CSS Flexbox by creating a navigation bar, responsive product cards and a three-column layout.

Learned how to use Flexbox properties such as `justify-content`, `flex-wrap`, `gap` and `flex-grow` to create flexible and responsive webpage layouts.

These concepts can also be applied to real-world retail POS applications for navigation bars, product displays, dashboards and responsive page layouts.