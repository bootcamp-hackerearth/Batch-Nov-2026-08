# S3-T14 – CSS Typography, Positioning & Variables

**Sprint:** 3  
**Week:** 6  
**Day:** 5  
**Task:** W6D5 – Guided Hands-on Task  
**Project:** CSS Learning Lab (Standalone Practice)

## 1. Objective

Implement CSS Typography, Positioning and Variables through a practical webpage. Create light and dark themes, a sticky header, positioned badges, and interactive button and link styles.

## 2. Project Structure

```text
S3-T14-CSS-Variables/
│
├── index.html
├── style.css
├── script.js
└── README.md
```

## 3. CSS Typography and Font Stack

CSS Typography controls the appearance and readability of text.

The exercise uses the following font stack:

```css
:root {
    --font-family: Arial, Helvetica, sans-serif;
    --heading-size: 28px;
    --body-size: 16px;
}
```

Important properties used:

| Property | Purpose |
|---|---|
| `font-family` | Defines the font |
| `font-size` | Controls text size |
| `font-weight` | Controls text thickness |
| `line-height` | Controls line spacing |
| `letter-spacing` | Controls letter spacing |
| `text-align` | Aligns text |

## 4. CSS Variables and Colour Palette

CSS Variables store reusable values that can be accessed using the `var()` function.

Example:

```css
:root {
    --primary-color: #5b21b6;
    --secondary-color: #ede9fe;
    --text-color: #1f2937;
    --background-color: #f8fafc;
    --card-background: #ffffff;
    --border-color: #e5e7eb;
}
```

Advantages:
- Avoids repeating CSS values.
- Maintains consistent colours.
- Makes theme changes easier.
- Improves code maintenance.

## 5. Light and Dark Themes

The light theme is defined using `:root`.

The dark theme overrides the variables using an attribute selector.

```css
[data-theme="dark"] {
    --primary-color: #c4b5fd;
    --secondary-color: #312e81;
    --text-color: #f1f5f9;
    --background-color: #111827;
    --card-background: #1f2937;
    --border-color: #374151;
}
```

JavaScript handles theme switching:

```javascript
const root = document.documentElement;

themeToggle.addEventListener("click", () => {
    const currentTheme = root.getAttribute("data-theme");

    if (currentTheme === "dark") {
        root.setAttribute("data-theme", "light");
    } else {
        root.setAttribute("data-theme", "dark");
    }
});
```

The webpage changes its colours without modifying individual elements.

## 6. Sticky Header and Positioned Badge

### Sticky Header

The header remains at the top while scrolling.

```css
.site-header {
    position: sticky;
    top: 0;
    z-index: 1000;
}
```

### Positioned Badge

The content card uses relative positioning, and the badge uses absolute positioning.

```css
.content-card {
    position: relative;
}

.status-badge {
    position: absolute;
    top: 12px;
    right: 15px;
}
```

The badge appears at the top-right corner of its card.

## 7. Hover, Focus and Transitions

### Hover Effects

Hover effects change an element's appearance when the mouse pointer moves over it.

```css
.primary-button:hover {
    background-color: #7c3aed;
    transform: translateY(-2px);
}
```

### Focus Effects

Focus styles help keyboard users identify the currently selected element.

```css
.primary-button:focus-visible,
.theme-button:focus-visible,
.learn-link:focus-visible {
    outline: 3px solid #f59e0b;
    outline-offset: 4px;
}
```

### CSS Transitions

Transitions make visual changes smoother.

```css
.primary-button {
    transition: background-color 0.3s,
                transform 0.3s;
}
```

## 8. JavaScript Functionality

The `script.js` file:
- Waits for the HTML document to load.
- Selects the theme toggle button.
- Detects the current theme.
- Changes the `data-theme` attribute.
- Updates the button text.

## 9. Files Used

| File | Responsibility |
|---|---|
| `index.html` | Webpage structure |
| `style.css` | Typography, variables, positioning, themes and interactions |
| `script.js` | Light and dark theme switching |

## 10. Testing and Verification

The following manual tests should be performed:

| Test | Expected Result |
|---|---|
| Open `index.html` | Light theme appears |
| Click theme button | Dark theme appears |
| Click again | Light theme returns |
| Scroll webpage | Header stays at the top |
| Inspect content cards | Badges appear at the top-right |
| Hover over buttons | Button changes appearance |
| Hover over links | Link changes appearance |
| Press Tab | Keyboard focus outline appears |
| Resize browser | Layout adapts to smaller screens |

## 11. Git Commands

Create or switch to the working branch:

```bash
git switch -c day30-css-variables
```

Stage the exercise:

```bash
git add Practice/S3-T14-CSS-Variables/
```

Commit the implementation:

```bash
git commit -m "Complete S3-T14 CSS typography positioning and themes"
```

Push the branch:

```bash
git push -u origin day30-css-variables
```

## 12. Viva Questions

**Q1. What is CSS Typography?**

It controls how text appears on a webpage using font properties, alignment and spacing.

**Q2. What are CSS Variables?**

They are reusable custom properties used to store values such as colours, sizes and spacing.

**Q3. What is the difference between relative and absolute positioning?**

Relative positioning moves an element relative to its normal position. Absolute positioning positions it relative to its nearest positioned ancestor.

**Q4. What is sticky positioning?**

It allows an element to remain at a specified position while scrolling after reaching its scroll threshold.

**Q5. What is the purpose of z-index?**

It controls the stacking order of overlapping elements.

**Q6. What is the difference between hover and focus?**

Hover is generally triggered by a pointer, while focus identifies an element selected through keyboard or other input methods.

**Q7. Why do we use CSS transitions?**

They make changes in CSS properties happen smoothly over a specified duration.

## 13. Learning Outcome

After completing S3-T14, I learned:

1. How to define font stacks and colour palettes.
2. How to use CSS Variables for reusable styles.
3. How to implement light and dark themes.
4. How to create sticky headers and position badges.
5. How to implement hover and focus effects.
6. How CSS transitions improve user interaction.

**Task:** S3-T14 – CSS Typography, Positioning & Variables – Guided Hands-on Task

**Status:** Implementation and verification pending final testing and GitHub push.