
## 1. Objective

Understand CSS Typography, Positioning and Variables, their purpose, and how they are applied in the RetailGrid POS frontend.

## 2. CSS Typography

### What is Typography?

CSS Typography controls the appearance of text on a webpage. It helps make text readable, attractive and consistent.

### Important Properties

| Property | Purpose |
|---|---|
| `font-family` | Specifies the font |
| `font-size` | Controls text size |
| `font-weight` | Controls text thickness |
| `font-style` | Applies italic or normal style |
| `text-align` | Aligns text |
| `line-height` | Controls spacing between lines |
| `letter-spacing` | Controls spacing between letters |
| `text-transform` | Changes text capitalization |
| `text-decoration` | Adds or removes text decoration |

### Example

```css
.page-title {
    font-family: Arial, sans-serif;
    font-size: 28px;
    font-weight: 700;
    color: #351078;
    text-align: left;
    line-height: 1.4;
}

.page-description {
    font-size: 14px;
    color: #666;
    line-height: 1.6;
}
```

### Application in RET-CP-02

Typography is used for:
- Dashboard headings and descriptions.
- New Sale form labels.
- Returns and Void page headings.
- Buttons and navigation links.

## 3. CSS Positioning

### What is Positioning?

CSS Positioning controls where HTML elements appear on a webpage.

### Five Position Values

| Value | Explanation |
|---|---|
| `static` | Default positioning of elements |
| `relative` | Positions an element relative to its normal position |
| `absolute` | Positions an element relative to its nearest positioned ancestor |
| `fixed` | Keeps an element in a fixed screen position |
| `sticky` | Switches between normal and fixed-like positioning while scrolling |

### Example

```css
.parent {
    position: relative;
    height: 200px;
}

.child {
    position: absolute;
    top: 20px;
    right: 20px;
}
```

The child element is positioned 20 pixels from the top and right of its positioned parent.

### Other Positioning Properties

- `top`: Sets distance from the top.
- `bottom`: Sets distance from the bottom.
- `left`: Sets distance from the left.
- `right`: Sets distance from the right.
- `z-index`: Controls the stacking order of overlapping elements.

### Application in RET-CP-02

Positioning can be used for:
- POS application header.
- Sidebar navigation.
- User profile and notification elements.
- Dropdown menus and popup messages.
- Fixed or sticky navigation elements.

## 4. CSS Variables

### What are CSS Variables?

CSS Variables are reusable values stored in custom properties. They help avoid repeating the same CSS values throughout a stylesheet.

They are also called **CSS Custom Properties**.

### Syntax

Variables are commonly declared inside the `:root` selector.

```css
:root {
    --primary-color: #4b12a8;
    --secondary-color: #c4b5fd;
    --text-color: #333333;
    --font-size: 16px;
    --border-radius: 8px;
}
```

### Using CSS Variables

The `var()` function is used to access CSS variables.

```css
body {
    color: var(--text-color);
    font-size: var(--font-size);
}

button {
    background-color: var(--primary-color);
    border-radius: var(--border-radius);
    color: white;
}
```

### Advantages

1. Avoids repeating CSS values.
2. Maintains consistent design.
3. Makes theme changes easier.
4. Improves code readability and maintenance.

### Application in RET-CP-02

CSS Variables can maintain common theme colors, typography, spacing and border radius across Dashboard, New Sale, Returns and Void pages.

## 5. Important Files and Terms

| File / Term | Purpose |
|---|---|
| `common.css` | Contains shared POS styles |
| `dashboard.css` | Contains Dashboard-specific styles |
| `login.css` | Contains Login page styles |
| `:root` | Defines global CSS variables |
| `var()` | Accesses CSS variables |
| `position` | Controls element placement |
| `z-index` | Controls stacking order |

## 6. How These Concepts Work Together

In the RetailGrid POS application:

1. Typography makes page headings, labels and buttons readable.
2. Positioning places the header, sidebar and other elements correctly.
3. CSS Variables maintain consistent colors, font sizes and spacing throughout the application.

Together, these concepts improve the appearance, usability and maintainability of the POS frontend.

## 7. Viva Preparation

**Q1. What is CSS Typography?**

Typography controls the appearance of text using properties such as font size, font family and font weight.

**Q2. What is the difference between relative and absolute positioning?**

Relative positioning moves an element from its normal position. Absolute positioning positions an element relative to its nearest positioned ancestor.

**Q3. What are CSS Variables?**

CSS Variables are reusable custom properties that store values such as colors, sizes and spacing.

**Q4. Why do we use `:root`?**

We use `:root` to declare global CSS variables that can be accessed throughout the stylesheet.

**Q5. What is the purpose of `z-index`?**

It controls the stacking order of overlapping positioned elements.

## 8. Learning Outcome

After completing S3-T13, I understood:

- How CSS Typography improves text readability.
- How CSS Positioning controls element placement.
- How CSS Variables simplify stylesheet maintenance.
- How these concepts can be applied to the RetailGrid POS frontend.

**Task Status:** Foundation / Learning Notes Completed