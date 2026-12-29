# S3-T08 – Accessibility & HTML Review

## 1. Objective

To review and improve the accessibility of an HTML webpage by testing keyboard navigation, checking colour contrast, and running a Lighthouse accessibility audit.

## 2. Technologies Used

- HTML5
- CSS3
- JavaScript
- Google Chrome
- Chrome Developer Tools
- Lighthouse
- Python HTTP Server

## 3. Project Structure

```text
S3T08/
├── index.html
├── style.css
└── README.md
```

## 4. Implementation

Created a POS Management System practice webpage containing:

- Semantic HTML structure.
- Header and navigation menu.
- Product information sections.
- Transaction form.
- Cashier ID, product and quantity fields.
- Submit transaction button.
- Footer section.

## 5. Keyboard Accessibility Testing

Tested the webpage using only the keyboard.

| Test | Result |
|---|---|
| Tab navigation | Pass |
| Visible keyboard focus | Pass |
| Keyboard form operation | Pass |
| Shift + Tab navigation | Pass |

**Result:** All four keyboard accessibility checks passed.

## 6. Colour Contrast Improvements

Reviewed the foreground and background colours and improved the CSS styling.

Changes made:

- Improved navigation link contrast.
- Changed button background and text colours.
- Improved footer background and text contrast.
- Added visible keyboard focus indicators.
- Added hover styling.
- Improved responsive layout for smaller screens.

WCAG AA contrast requirements:

- Normal text: 4.5:1 minimum.
- Large text: 3:1 minimum.

## 7. Lighthouse Accessibility Audit

The webpage was hosted locally using Python's HTTP server because Lighthouse requires an HTTP or HTTPS URL.

Command used:

```bash
python -m http.server 8000
```

Local URL:

```text
http://localhost:8000
```

Audit configuration:

- Mode: Navigation
- Device: Desktop
- Category: Accessibility

### Audit Results

| Metric | Before Fix | After Fix |
|---|---|---|
| Accessibility Score | Pending | Pending |
| Failed Audits | Pending | Pending |

*Update this table with the actual Lighthouse results.*

## 8. Testing Summary

- Verified keyboard navigation.
- Verified backward navigation using Shift + Tab.
- Tested transaction form keyboard operation.
- Improved colour contrast.
- Added visible focus indicators.
- Prepared the webpage for Lighthouse accessibility auditing.

## 9. Conclusion

Successfully completed the accessibility review practice by testing keyboard navigation, improving colour contrast, and preparing the webpage for Lighthouse auditing.

The exercise improved understanding of accessible HTML structure, CSS styling, keyboard interaction, WCAG contrast requirements, and browser accessibility testing.</Writing