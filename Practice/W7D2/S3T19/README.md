
S3-T19 – CSS Grid Layouts
W7D2 – Day 32 | Foundation / Learning Task

1. Objective
To understand CSS Grid Layouts and learn how to arrange webpage elements in rows and columns. The focus is on understanding basic Grid properties and their application in the RET-CP-02 POS project.

2. What is CSS Grid?
CSS Grid is a two-dimensional CSS layout system used to arrange HTML elements in rows and columns.

It helps developers create structured and responsive webpage layouts.

3. Why is CSS Grid used?
To arrange elements in rows and columns.

To create structured webpage layouts.

To control spacing between elements.

To create responsive layouts.

To organize dashboard cards and content sections.

4. Important CSS Grid Properties
Property

Description

display: grid

Enables Grid layout

grid-template-columns

Defines column sizes

grid-template-rows

Defines row sizes

gap

Adds spacing between rows and columns

grid-column

Controls item column placement

grid-row

Controls item row placement

fr

Represents a fraction of available space

repeat()

Repeats column or row definitions

minmax()

Defines minimum and maximum sizes

5. Basic CSS Grid Example
HTML:

<div class="dashboard-grid">
    <div class="card">Total Sales</div>
    <div class="card">Transactions</div>
    <div class="card">Returns</div>
    <div class="card">Voided Transactions</div>
</div>

CSS:

.dashboard-grid {
    display: grid;
    grid-template-columns: repeat(2, 1fr);
    gap: 20px;
}

.card {
    padding: 20px;
    background-color: white;
    border-radius: 8px;
}

Explanation:

display: grid enables Grid layout.

repeat(2, 1fr) creates two equal-width columns.

gap: 20px adds spacing between cards.

Four cards are arranged in two columns and two rows.

6. Responsive CSS Grid
The following CSS allows dashboard cards to adjust automatically based on available screen width.

.dashboard-grid {
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(220px, 1fr));
    gap: 20px;
}

7. CSS Grid in RET-CP-02
CSS Grid can be applied in the RetailGrid POS application.

Possible areas of implementation:

Dashboard cards for sales and transactions.

Dashboard content sections.

Product information layouts.

Responsive layouts for desktop, tablet and mobile screens.

8. Related Project Files
File

Purpose

pos/frontend/templates/index.html

Dashboard HTML structure

pos/frontend/css/common.css

Shared application styling

pos/frontend/css/dashboard.css

Dashboard-specific styling

9. CSS Grid vs Flexbox
CSS Grid

Flexbox

Two-dimensional layout

One-dimensional layout

Works with rows and columns

Works mainly with a row or column

Suitable for dashboard layouts

Suitable for navigation bars

Controls both horizontal and vertical placement

Controls items along a main axis

10. Personal Learning Notes
CSS Grid is a two-dimensional CSS layout system used to arrange webpage elements in rows and columns.

The display: grid property enables Grid layout. Properties like grid-template-columns, grid-template-rows and gap help control the layout.

In the RET-CP-02 POS application, CSS Grid can be used to arrange dashboard cards and organize page content. Responsive Grid helps the dashboard adjust to different screen sizes.