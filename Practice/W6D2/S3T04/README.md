# S3-T04: HTML Forms & Tables

## 1. Objective

Understand HTML Forms and Tables and learn how they can be used in the RET-CP-02 POS Management System.

## 2. What is an HTML Form?

An HTML form is used to collect information from users.

For example:
- Cashier login
- Product entry
- Customer details
- Sales transaction details
- Return requests

The `<form>` element is used to create a form.

### Important Form Elements

| HTML element | Purpose |
|---|---|
| `<form>` | Creates a form |
| `<label>` | Provides a name for an input field |
| `<input>` | Accepts user input |
| `<select>` | Creates a dropdown list |
| `<option>` | Defines dropdown options |
| `<textarea>` | Accepts multiple lines of text |
| `<button>` | Creates a clickable button |

## 3. Important Input Types

| Input type | Purpose |
|---|---|
| `text` | Enter text |
| `number` | Enter numbers |
| `email` | Enter an email address |
| `password` | Enter a password |
| `date` | Select a date |
| `radio` | Select one option |
| `checkbox` | Select multiple options |
| `submit` | Submit the form |

## 4. Important Form Attributes

- `name` – Identifies the submitted field name.
- `id` – Uniquely identifies an HTML element.
- `placeholder` – Displays example text inside an input.
- `required` – Makes a field mandatory.
- `value` – Sets the input's value.
- `type` – Defines the kind of input.
- `action` – Specifies where form data is sent.
- `method` – Specifies how form data is sent.

### GET and POST

**GET**
- Sends form data through URL query parameters.
- Commonly used for searching and filtering.

**POST**
- Sends form data in the request body.
- Commonly used for creating or submitting information.

## 5. Practical HTML Form Example – POS Product Entry

```html
<form action="/products" method="POST">

    <label for="product_name">Product Name:</label>
    <input type="text" id="product_name"
           name="product_name" required>

    <label for="price">Price:</label>
    <input type="number" id="price"
           name="price" required>

    <label for="quantity">Quantity:</label>
    <input type="number" id="quantity"
           name="quantity" required>

    <button type="submit">Add Product</button>

</form>
```

This form collects product name, price and quantity.

## 6. What is an HTML Table?

An HTML table displays data in rows and columns.

In a POS application, tables can display:
- Product lists
- Transaction history
- Sales details
- Return details
- Payment information

### Important Table Elements

| HTML element | Purpose |
|---|---|
| `<table>` | Creates a table |
| `<caption>` | Adds a table title |
| `<thead>` | Groups header rows |
| `<tbody>` | Groups main data rows |
| `<tfoot>` | Groups footer or summary rows |
| `<tr>` | Creates a table row |
| `<th>` | Creates a header cell |
| `<td>` | Creates a data cell |

## 7. Practical HTML Table Example – POS Transactions

```html
<table>
    <caption>Transaction Details</caption>

    <thead>
        <tr>
            <th>Transaction ID</th>
            <th>Product</th>
            <th>Quantity</th>
            <th>Amount</th>
        </tr>
    </thead>

    <tbody>
        <tr>
            <td>TXN001</td>
            <td>Rice</td>
            <td>2</td>
            <td>₹120</td>
        </tr>

        <tr>
            <td>TXN002</td>
            <td>Sugar</td>
            <td>1</td>
            <td>₹45</td>
        </tr>
    </tbody>
</table>
```

## 8. Bootstrap 5 Classes

Bootstrap provides ready-made classes for styling forms and tables.

| Bootstrap class | Purpose |
|---|---|
| `form-label` | Styles form labels |
| `form-control` | Styles input fields |
| `form-select` | Styles dropdown lists |
| `btn` | Basic button styling |
| `btn-primary` | Primary button styling |
| `table` | Basic table styling |
| `table-striped` | Adds alternate row backgrounds |
| `table-bordered` | Adds table borders |
| `table-hover` | Highlights rows on hover |
| `table-responsive` | Makes tables horizontally scrollable on smaller screens |

## 9. How Forms and Tables Apply to RET-CP-02

### Forms
- Cashier enters product details.
- Cashier selects payment method.
- Cashier enters transaction information.
- Cashier submits return information.

### Tables
- Display available products.
- Display transaction records.
- Display transaction line items.
- Display payment and return details.


## 12. Conclusion

HTML Forms and Tables are important building blocks of a web application. Forms collect user information, while tables display structured information. Both will be useful when developing the RET-CP-02 POS Management System.