
# S3-T16 – Flexbox Layouts
## W7D1 – Foundation / Learning Task

### 1. What is Flexbox?

Flexbox stands for Flexible Box Layout. It is a CSS layout model used to arrange elements inside a parent container in rows or columns.

### 2. Why is Flexbox used?

- To align elements horizontally and vertically.
- To distribute available space between elements.
- To centre elements easily.
- To create flexible and responsive layouts.
- To control the size and position of child elements.

### 3. Important Flexbox terms

- Flex container: Parent element with display: flex.
- Flex items: Direct child elements.
- Main axis: Primary direction of arrangement.
- Cross axis: Direction perpendicular to the main axis.
- Flex direction: Defines row or column.
- Justify content: Aligns items along the main axis.
- Align items: Aligns items along the cross axis.
- Flex wrap: Moves items to another line when required.
- Gap: Adds spacing between items.

### 4. Important CSS properties

Parent properties:
- display: flex
- flex-direction
- justify-content
- align-items
- flex-wrap
- gap

Child properties:
- flex-grow
- flex-shrink
- flex-basis
- align-self
- order

### 5. Practical example

```css
.container {
    display: flex;
    justify-content: space-between;
    align-items: center;
    gap: 15px;
}
```

This arranges child elements in a row, distributes available space and vertically centres the elements.

### 6. Application in RET-CP-02

Flexbox can be used in:

- POS header to align the brand and employee details.
- Header actions to arrange status and logout controls.
- Login page to centre the login card.
- Navigation to align menu items.
- Forms to arrange buttons and controls.
- Footer to centre its content.

### 7. What I understood

Flexbox makes it easier to arrange and align elements without using complicated positioning. It helps create clean and responsive layouts.

### 8. Questions for discussion

1. What is the difference between justify-content and align-items?
2. What is the difference between flex-direction: row and column?
3. When should flex-wrap be used?
4. What is the difference between flex-grow and flex-shrink?

### 9. Conclusion

Flexbox is an important CSS layout technique. I can use it in the RET-CP-02 POS application to improve alignment, spacing and responsive behaviour.
