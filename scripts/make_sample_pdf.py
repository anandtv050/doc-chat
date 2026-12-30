import pymupdf

PAGES = [
    "Leave Policy\n\n1. Annual Leave\nEmployees get 18 days of annual leave per year. "
    "Unused leave up to 5 days can be carried forward to the next year.\n\n"
    "2. Sick Leave\nEmployees get 10 days of sick leave per year. "
    "A medical certificate is required for more than 2 consecutive days.",

    "Notice Period\n\n3. Resignation\nEmployees must give a notice period of 60 days. "
    "Managers must give 90 days.\n\n4. Probation\nDuring probation, the notice period is 15 days.",

    "Travel Policy\n\n5. Domestic Travel\nEmployees can claim up to Rs 3,000 per day for hotel stays. "
    "Bills must be submitted within 15 days of returning.\n\n"
    "6. Approval\nAll travel must be approved by the reporting manager in advance.",
]

doc = pymupdf.open()
for text in PAGES:
    page = doc.new_page()
    page.insert_textbox(pymupdf.Rect(50, 50, 550, 800), text, fontsize=12)
doc.save("employeehandbook52439bfa08fd43f3bbf3e41852b38e1a.pdf")
print("employeehandbook52439bfa08fd43f3bbf3e41852b38e1a.pdf created with", len(PAGES), "pages")