# W7D2 – CSS Grid Layouts
## Foundation / Learning Task (S3-T19)

## 1. Introduction to CSS Grid

CSS Grid is a CSS layout system used to arrange webpage elements into rows and columns.

It helps create structured, responsive layouts without using complicated positioning or float properties.

**Main purpose:**
- Create two-dimensional layouts.
- Arrange elements in rows and columns.
- Control spacing and alignment.
- Build responsive page layouts.

## 2. What is a Grid Container?

A grid container is the parent element that holds all the grid items.

To create a grid container, use:

```css
.container {
    display: grid;
}
```

The child elements inside the container automatically become grid items.

## 3. Grid Rows and Columns

CSS Grid allows us to define rows and columns.

### grid-template-columns

Defines the number and width of columns.

```css
.container {
    display: grid;
    grid-template-columns: 200px 200px 200px;
}
```

This creates three columns, each with a width of 200px.

### grid-template-rows

Defines the height of grid rows.

```css
.container {
    display: grid;
    grid-template-rows: 100px 200px;
}
```

This creates two rows with heights of 100px and 200px.

## 4. Fractional Unit (fr)

The `fr` unit represents a fraction of the available space in a grid container.

```css
.container {
    display: grid;
    grid-template-columns: 1fr 2fr 1fr;
}
```

This creates three columns:
- First column takes one fraction.
- Second column takes two fractions.
- Third column takes one fraction.

The second column gets twice the space of the first and third columns.

## 5. repeat() Function

The `repeat()` function avoids writing the same column or row values multiple times.

```css
.container {
    display: grid;
    grid-template-columns: repeat(3, 1fr);
}
```

This creates three equal-width columns.

## 6. gap Property

The `gap` property adds space between grid rows and columns.

```css
.container {
    display: grid;
    grid-template-columns: repeat(3, 1fr);
    gap: 20px;
}
```

Other gap properties:

```css
row-gap: 15px;
column-gap: 20px;
```

## 7. Grid Item Placement

CSS Grid allows us to control how much space an item occupies.

### grid-column

Controls the column position and span of a grid item.

```css
.item {
    grid-column: 1 / 3;
}
```

The item starts at column line 1 and ends at column line 3.

### grid-row

Controls the row position and span of a grid item.

```css
.item {
    grid-row: 1 / 3;
}
```

The item occupies the space between row lines 1 and 3.

### span

The `span` keyword specifies how many grid tracks an item should occupy.

```css
.item {
    grid-column: span 2;
}
```

The item occupies two columns.

## 8. Grid Template Areas

The `grid-template-areas` property helps create layouts by assigning names to different sections.

```css
.container {
    display: grid;
    grid-template-areas:
        "header header"
        "sidebar main"
        "footer footer";
    grid-template-columns: 200px 1fr;
}

.header {
    grid-area: header;
}

.sidebar {
    grid-area: sidebar;
}

.main {
    grid-area: main;
}

.footer {
    grid-area: footer;
}
```

This is useful for creating dashboard layouts.

## 9. Alignment in CSS Grid

CSS Grid provides properties to align grid items and their content.

| Property | Purpose |
|---|---|
| `justify-items` | Aligns items horizontally inside their grid areas |
| `align-items` | Aligns items vertically inside their grid areas |
| `place-items` | Combines align-items and justify-items |
| `justify-content` | Aligns the entire grid horizontally |
| `align-content` | Aligns the entire grid vertically |
| `place-content` | Combines align-content and justify-content |

Example:

```css
.container {
    display: grid;
    place-items: center;
}
```

## 10. Responsive CSS Grid

CSS Grid can create responsive layouts that adjust based on screen size.

### Using auto-fit and minmax()

```css
.container {
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
    gap: 20px;
}
```

- `auto-fit` adjusts the number of columns based on available space.
- `minmax()` defines the minimum and maximum size of a column.
- `1fr` allows columns to use the available space.

### Using Media Queries

```css
.container {
    display: grid;
    grid-template-columns: repeat(3, 1fr);
}

@media (max-width: 768px) {
    .container {
        grid-template-columns: 1fr;
    }
}
```

This changes the layout from three columns to one column on smaller screens.

## 11. CSS Grid vs Flexbox

| CSS Grid | Flexbox |
|---|---|
| Two-dimensional layout system | One-dimensional layout system |
| Works with rows and columns | Works mainly with a row or column |
| Suitable for complete page layouts | Suitable for navigation bars and smaller components |
| Controls both rows and columns | Controls one direction at a time |

Both can be used together to create responsive webpages.

## 12. Common CSS Grid Properties

| Property | Description |
|---|---|
| `display: grid` | Creates a grid container |
| `grid-template-columns` | Defines columns |
| `grid-template-rows` | Defines rows |
| `grid-template-areas` | Names layout sections |
| `grid-column` | Controls column placement |
| `grid-row` | Controls row placement |
| `gap` | Adds space between grid items |
| `grid-auto-flow` | Controls automatic item placement |
| `justify-items` | Aligns items horizontally |
| `align-items` | Aligns items vertically |
| `grid-auto-columns` | Defines automatically created column sizes |
| `grid-auto-rows` | Defines automatically created row sizes |

## 13. Practical Applications in RetailGrid POS Central

CSS Grid can be used in the POS application for:

- **Dashboard:** Arrange transaction summary cards in rows and columns.
- **Sidebar and Main Content:** Create a structured dashboard layout.
- **Transactions:** Organize transaction details and form sections.
- **Returns:** Arrange return information and input fields.
- **Reconciliation:** Display summary information and data sections.
- **Responsive Design:** Adjust layouts for desktop, tablet, and mobile screens.

## 14. Key Takeaways

- CSS Grid is used to create two-dimensional layouts.
- `display: grid` converts a parent element into a grid container.
- `grid-template-columns` and `grid-template-rows` define the grid structure.
- The `fr` unit distributes available space.
- `gap` controls spacing between grid items.
- `grid-column` and `grid-row` control item placement.
- `grid-template-areas` makes page layouts easier to understand.
- `auto-fit` and `minmax()` help create responsive layouts.
- CSS Grid and Flexbox can work together.

## 15. Learning Outcome

After studying CSS Grid Layouts, I understood how to create structured webpage layouts using rows and columns. I learned the important Grid properties, item placement, alignment, and responsive techniques. These concepts will help me design and improve the layout of the RetailGrid POS Central application.