# S3-T20 – CSS Grid Layouts Guided Hands-on Task

**Week:** W7D2  
**Day:** 32  
**Topic:** CSS Grid Layouts

## 1. Objective

To understand and implement CSS Grid Layouts through practical exercises, including a three-column layout, dashboard layout using Grid Areas, and responsive image gallery.

## 2. Files Created

| File | Description |
|---|---|
| index.html | HTML structure for all three exercises |
| style.css | CSS Grid layouts and responsive styling |
| README.md | Implementation and testing documentation |

## 3. Exercise 1 – Three-column Grid

Created a three-column layout using CSS Grid.

CSS implementation:

```css
.three-column-grid {
    display: grid;
    grid-template-columns: 1fr 2fr 1fr;
    gap: 15px;
}