# W7D1 – Flexbox Layouts – Foundation / Learning Task
---

## 1. Objective

To understand the core concepts of CSS Flexbox and learn how to arrange, align, and distribute elements within a webpage. This knowledge helps in creating flexible and responsive layouts.

## 2. What is CSS Flexbox?

Flexbox (Flexible Box Layout) is a CSS layout model used to arrange elements in rows or columns.

It helps to:
- Align elements horizontally and vertically.
- Distribute available space between elements.
- Create flexible layouts.
- Build responsive webpage designs.
- Control the size and position of elements easily.

## 3. Flex Container and Flex Items

Flexbox has two main components:

**Flex Container:**
- The parent element that contains flex items.
- It is created using `display: flex`.

**Flex Items:**
- The direct child elements inside a flex container.
- Their alignment and arrangement are controlled by Flexbox properties.

Example:

```html
<div class="container">
    <div class="item">Item 1</div>
    <div class="item">Item 2</div>
    <div class="item">Item 3</div>
</div>
```

```css
.container {
    display: flex;
}
```

## 4. Important Flexbox Properties

### 4.1 display: flex

Enables Flexbox on a container.

```css
.container {
    display: flex;
}
```

By default, the child elements are arranged in a row.

### 4.2 flex-direction

Defines the direction in which flex items are arranged.

| Value | Description |
|---|---|
| row | Arranges items horizontally from left to right. |
| row-reverse | Arranges items horizontally in reverse order. |
| column | Arranges items vertically from top to bottom. |
| column-reverse | Arranges items vertically in reverse order. |

Example:

```css
.container {
    display: flex;
    flex-direction: column;
}
```

### 4.3 justify-content

Controls the alignment of flex items along the main axis.

| Value | Description |
|---|---|
| flex-start | Aligns items at the beginning. |
| flex-end | Aligns items at the end. |
| center | Aligns items at the center. |
| space-between | Places equal space between items. |
| space-around | Places space around each item. |
| space-evenly | Places equal space between and around items. |

Example:

```css
.container {
    display: flex;
    justify-content: center;
}
```

### 4.4 align-items

Controls the alignment of items along the cross axis.

| Value | Description |
|---|---|
| stretch | Stretches items to fill the container's cross axis. |
| flex-start | Aligns items at the start. |
| flex-end | Aligns items at the end. |
| center | Aligns items at the center. |
| baseline | Aligns items based on their text baseline. |

Example:

```css
.container {
    display: flex;
    align-items: center;
}
```

### 4.5 flex-wrap

Controls whether flex items should stay in one line or move to the next line.

| Value | Description |
|---|---|
| nowrap | Keeps all items in one line. |
| wrap | Moves items to the next line when required. |
| wrap-reverse | Wraps items in reverse cross-axis direction. |

Example:

```css
.container {
    display: flex;
    flex-wrap: wrap;
}
```

### 4.6 gap

Adds spacing between flex items.

```css
.container {
    display: flex;
    gap: 20px;
}
```

It avoids adding individual margins to every flex item.

### 4.7 flex-grow

Specifies how much a flex item can grow when additional space is available.

```css
.item {
    flex-grow: 1;
}
```

### 4.8 flex-shrink

Specifies how much a flex item can shrink when there is not enough space.

```css
.item {
    flex-shrink: 1;
}
```

### 4.9 flex-basis

Defines the initial main size of a flex item before extra space is distributed.

```css
.item {
    flex-basis: 200px;
}
```

### 4.10 align-self

Allows an individual flex item to have a different cross-axis alignment from the other items.

```css
.item {
    align-self: flex-end;
}
```

## 5. Main Axis and Cross Axis

Flexbox works with two axes.

- **Main Axis:** The primary direction in which flex items are arranged.
- **Cross Axis:** The direction perpendicular to the main axis.

For `flex-direction: row`:
- Main axis: Horizontal.
- Cross axis: Vertical.

For `flex-direction: column`:
- Main axis: Vertical.
- Cross axis: Horizontal.

## 6. Difference Between justify-content and align-items

| Property | Purpose |
|---|---|
| justify-content | Aligns items along the main axis. |
| align-items | Aligns items along the cross axis. |

Example:

```css
.container {
    display: flex;
    justify-content: center;
    align-items: center;
    height: 300px;
}
```

This places the flex items at the center of the container.

## 7. Creating a Simple Flexbox Layout

### HTML

```html
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Flexbox Layout</title>
    <link rel="stylesheet" href="style.css">
</head>
<body>

    <h1>Flexbox Layout Example</h1>

    <div class="container">
        <div class="item">Home</div>
        <div class="item">About</div>
        <div class="item">Services</div>
        <div class="item">Contact</div>
    </div>

</body>
</html>
```

### CSS (style.css)

```css
* {
    box-sizing: border-box;
}

body {
    font-family: Arial, sans-serif;
    margin: 0;
    padding: 20px;
    background-color: #f4f4f4;
}

h1 {
    text-align: center;
}

.container {
    display: flex;
    justify-content: center;
    align-items: center;
    flex-wrap: wrap;
    gap: 20px;
    padding: 30px;
    background-color: #ffffff;
}

.item {
    flex: 1 1 150px;
    padding: 25px;
    text-align: center;
    background-color: #4b12a8;
    color: white;
    border-radius: 8px;
}
```

**Expected Result:**

- Four items are displayed using Flexbox.
- Items are aligned at the center.
- Equal spacing is maintained between items.
- Items automatically wrap when the available width is insufficient.

## 8. Flexbox in Responsive Web Design

Flexbox helps create responsive layouts that adjust according to screen size.

Example:

```css
.container {
    display: flex;
    flex-wrap: wrap;
    gap: 15px;
}

.item {
    flex: 1 1 200px;
}

@media (max-width: 600px) {
    .container {
        flex-direction: column;
    }
}
```

**Explanation:**
- On larger screens, items can appear side by side.
- On smaller screens, items are arranged vertically.
- `flex-wrap` allows items to move to another line when necessary.

## 9. Real-World Applications of Flexbox

Flexbox is commonly used in:

1. Navigation bars – arranging menu links horizontally.
2. Dashboards – aligning cards and widgets.
3. Login pages – centering login forms.
4. Headers – positioning logos and navigation menus.
5. Footers – distributing footer content.
6. Buttons – aligning icons and text.
7. Responsive layouts – adjusting content for different screen sizes.

## 10. Flexbox vs CSS Grid

| Flexbox | CSS Grid |
|---|---|
| One-dimensional layout system. | Two-dimensional layout system. |
| Works with rows or columns. | Works with rows and columns together. |
| Useful for navigation bars and card alignment. | Useful for complete page layouts. |
| Controls items along one main axis. | Controls layout along both axes. |

## 11. Important Points Learned

- Flexbox is used to create flexible layouts.
- `display: flex` enables the Flexbox layout.
- `flex-direction` controls the arrangement direction.
- `justify-content` controls main-axis alignment.
- `align-items` controls cross-axis alignment.
- `flex-wrap` allows items to move to another line.
- `gap` adds spacing between items.
- `flex-grow`, `flex-shrink`, and `flex-basis` control item sizing.
- Media queries can be combined with Flexbox for responsive designs.

## 12. Conclusion

Through this learning task, I understood the fundamentals of CSS Flexbox and its important properties. I learned how to arrange elements horizontally and vertically, control spacing, align items, and create responsive layouts.

These concepts will help me implement clean, flexible, and responsive user interfaces in the upcoming Sprint 3 frontend development tasks.

**Task Status: Completed**