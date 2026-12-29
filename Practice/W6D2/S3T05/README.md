# S3-T05 – HTML Forms and Tables

## Objective
To create a Student Registration Form with HTML5 validation and a Student Results Table using HTML table elements.

## Tasks Completed

### 1. Student Registration Form
- Created a registration form using HTML5.
- Added Student Name, Student ID, Email, Phone, Age, Date of Birth, Gender and Course fields.
- Used different input types such as `text`, `email`, `tel`, `number` and `date`.
- Added Register and Clear buttons.
- Centered the form inside a styled container.

### 2. Form Validation
Implemented HTML5 validation using:
- `required` – Makes fields mandatory.
- `minlength` – Sets minimum text length.
- `min` – Sets minimum age.
- `max` – Sets maximum age.
- `pattern` – Validates the input format.

### 3. Student Results Table
- Created a student marks table.
- Used `<thead>`, `<tbody>` and `<tfoot>`.
- Used `rowspan` and `colspan` for grouped headers.
- Displayed subject-wise marks and total marks.

### 4. Browser Testing
Tested the form in Google Chrome.

| Test | Validation | Result |
|---|---|---|
| Empty fields | required | Passed |
| Short student name | minlength | Passed |
| Name containing numbers | pattern | Passed |
| Invalid Student ID | pattern | Passed |
| Invalid phone number | pattern | Passed |
| Age below 18 | min | Passed |
| Age above 30 | max | Passed |
| Invalid email | email type | Passed |

## Conclusion
Successfully completed the HTML Forms and Tables task with form validation, grouped table headers, totals footer and browser testing.