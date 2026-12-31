S3-T22 – Responsive Design & Media Queries
W7D3 – Foundation / Learning Task
1. What is Responsive Design?
Responsive Design is a web design approach that makes a website automatically adjust to different screen sizes and devices.

For example, a POS application should display properly on:
- Desktop computers
- Laptops
- Tablets
- Mobile phones
The layout should remain readable and easy to use on all devices.
2. What are Media Queries?
Media Queries are CSS rules used to apply different styles based on the screen size or device characteristics.

Example:
/* Desktop layout */
.dashboard-grid {
    display: grid;
    grid-template-columns: repeat(3, 1fr);
    gap: 20px;
}

/* Tablet layout */
@media (max-width: 768px) {
    .dashboard-grid {
        grid-template-columns: repeat(2, 1fr);
    }
}

/* Mobile layout */
@media (max-width: 576px) {
    .dashboard-grid {
        grid-template-columns: 1fr;
    }
}


Here:
- Desktop displays three columns.
- Tablet displays two columns.
- Mobile displays one column.
3. Important Key Terms
Term	Simple Explanation
Responsive Design	Website adjusts to different screen sizes.
Media Query	Applies CSS based on screen conditions.
Breakpoint	Screen width where the layout changes.
Viewport	Visible area of the webpage.
Flexbox	Arranges elements in rows or columns.
CSS Grid	Creates rows and columns for layouts.
max-width	Applies styles up to a specified width.
min-width	Applies styles from a specified width onwards.
4. Important Files and Classes in RET-CP-02
- common.css – Shared styles for all POS pages.
- dashboard.css – Dashboard layout and responsive styles.
- index.html – POS Dashboard page.
- transaction.html – New Sale page.
- return.html – Return page.
- void.html – Void Transaction page.
- sync.html – Offline Sync page.
Important existing CSS classes:
- .app-layout
- .app-header
- .app-sidebar
- .app-main
- .dashboard-grid
- .dashboard-card
- .quick-actions-grid
5. Why is Responsive Design Used?
1. Makes websites usable on different devices.
2. Improves readability and user experience.
3. Prevents horizontal scrolling on smaller screens.
4. Makes buttons and forms easier to access.
5. Maintains a consistent application layout.
6. Practical Example in RET-CP-02
In our RetailGrid POS application, the dashboard contains multiple operation cards such as New Sale, Returns, Void and Offline Sync.

On a desktop, these cards can appear in multiple columns. On a mobile screen, they should automatically change to a single-column layout.

This makes the POS application easier to use on tablets and mobile devices.
7. What I Learned
- Responsive Design helps websites adapt to different screen sizes.
- Media Queries allow us to change CSS styles based on screen width.
- Breakpoints help control when layouts change.
- CSS Grid and Flexbox help create flexible layouts.
- Responsive Design will help make all RetailGrid POS pages usable on desktop, tablet and mobile devices.
8. Doubts to Clarify
1. How do we select suitable breakpoints for a project?
2. When should we use CSS Grid instead of Flexbox?
3. How can we test responsive layouts on different screen sizes?
9. Conclusion
I learned the basic concepts of Responsive Design and Media Queries. I understood how to use CSS breakpoints, Grid and Flexbox to make the RetailGrid POS application responsive across desktop, tablet and mobile devices.