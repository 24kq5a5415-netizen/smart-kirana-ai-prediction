
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas
from datetime import datetime
import os


def generate_bill(
    invoice_number,
    store_name,
    store_address,
    customer_name,
    customer_mobile,
    items,
    payment_method,
    total_amount
):

    # Create bills folder
    os.makedirs("bills", exist_ok=True)

    # PDF file name
    file_name = f"bills/{invoice_number}.pdf"

    # Create PDF
    pdf = canvas.Canvas(file_name, pagesize=A4)

    width, height = A4

    # Heading
    pdf.setFont("Helvetica-Bold", 22)
    pdf.drawCentredString(width / 2, height - 50, store_name)

    pdf.setFont("Helvetica", 10)
    pdf.drawCentredString(width / 2, height - 70, store_address)

    # Invoice details
    pdf.setFont("Helvetica-Bold", 16)
    pdf.drawString(50, height - 120, "CUSTOMER INVOICE")

    pdf.setFont("Helvetica", 10)
    pdf.drawString(50, height - 150, f"Invoice Number: {invoice_number}")
    pdf.drawString(50, height - 170, f"Date: {datetime.now().strftime('%d-%m-%Y %H:%M')}")

    pdf.drawString(50, height - 205, f"Customer Name: {customer_name}")
    pdf.drawString(50, height - 225, f"Mobile Number: {customer_mobile}")

    # Table headings
    y = height - 275

    pdf.setFont("Helvetica-Bold", 10)
    pdf.drawString(50, y, "Product")
    pdf.drawString(250, y, "Qty")
    pdf.drawString(320, y, "Price")
    pdf.drawString(420, y, "Amount")

    pdf.line(50, y - 8, 540, y - 8)

    # Product details
    y -= 30
    pdf.setFont("Helvetica", 10)

    for item in items:

        product_name = str(item["product_name"])
        quantity = int(item["quantity"])
        price = float(item["price"])
        amount = quantity * price

        pdf.drawString(50, y, product_name[:30])
        pdf.drawString(250, y, str(quantity))
        pdf.drawString(320, y, f"Rs. {price:.2f}")
        pdf.drawString(420, y, f"Rs. {amount:.2f}")

        y -= 25

        if y < 100:
            pdf.showPage()
            y = height - 60
            pdf.setFont("Helvetica", 10)

    # Total
    y -= 10
    pdf.line(50, y, 540, y)

    pdf.setFont("Helvetica-Bold", 13)
    pdf.drawString(320, y - 30, f"Total: Rs. {total_amount:.2f}")

    pdf.setFont("Helvetica", 10)
    pdf.drawString(50, y - 60, f"Payment Method: {payment_method}")

    pdf.drawCentredString(
        width / 2,
        50,
        "Thank you for shopping with us!"
    )

    # Save PDF
    pdf.save()

    return file_name
