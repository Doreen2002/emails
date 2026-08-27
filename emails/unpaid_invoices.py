import frappe
import datetime
from frappe.core.doctype.communication.email import make
from frappe.utils.pdf import get_pdf
from frappe.utils.file_manager import save_file
from frappe.utils import today
@frappe.whitelist()
def get_unpaid_invoices(customer_name=None):
    frappe.logger().info("Fetching unpaid invoices for customer: " + str(customer_name))
    today_date = datetime.datetime.strptime(today(), '%Y-%m-%d')

    # Get the first day and last day of the current month
    first_day_of_month = today_date.replace(day=1)
    last_day_of_month = today_date.replace(day=28) + datetime.timedelta(days=4)
    last_day_of_month = last_day_of_month - datetime.timedelta(days=last_day_of_month.day)
    filters = {
        "status": ["in", ["Unpaid", "Partly Paid", "Overdue"]],
    }

    if customer_name:
        filters["customer"] = customer_name

    unpaid_invoices = frappe.get_all("Sales Invoice", filters=filters, fields=["name", "posting_date", "due_date", "outstanding_amount"])
    customer_email = frappe.get_value("Customer", customer_name, "email_id")

    return {
        "unpaid_invoices": unpaid_invoices,
        "customer_email": customer_email,
        "customer_name": customer_name
    }

@frappe.whitelist()
def generate_report_content_api(unpaid_invoices):
    unpaid_invoices = frappe.parse_json(unpaid_invoices)
    return generate_report_content(unpaid_invoices)

@frappe.whitelist()
def generate_report_html_api(unpaid_invoices):
    unpaid_invoices = frappe.parse_json(unpaid_invoices)
    return generate_report_html(unpaid_invoices)

@frappe.whitelist()
def create_pdf_attachment_api(html, customer_name):
    return create_pdf_attachment(html, customer_name)

@frappe.whitelist()
def send_email_api(customer_name, customer_email, report_content, pdf_attachment):
    send_email(customer_name, customer_email, report_content, pdf_attachment)

def generate_report_content(unpaid_invoices):
    report_content = "List of Unpaid Invoices:\n\n"
    for invoice in unpaid_invoices:
        report_content += f"Invoice: {invoice['name']}, Date: {invoice['posting_date']}, Due Date: {invoice['due_date']}, Outstanding Amount: {invoice['outstanding_amount']}\n"
    return report_content

def generate_report_html(unpaid_invoices):
    report_html = """
        <html>
        <head>
            <title>Unpaid Invoices Report</title>
            <style>
                body {
                    font-family: Arial, sans-serif;
                    background-color: #f4f4f4;
                    margin: 20px;
                }
                h3 {
                    color: #333;
                    text-align: center;
                }
                table {
                    width: 100%;
                    border-collapse: collapse;
                    margin: 20px 0;
                    background-color: #fff;
                }
                th, td {
                    padding: 10px;
                    text-align: left;
                    border-bottom: 1px solid #ddd;
                }
                th {
                    background-color: #f2f2f2;
                    font-weight: bold;
                }
                tr:hover {
                    background-color: #f9f9f9;
                }
            </style>
        </head>
        <body>
        <h3>List of Unpaid Invoices</h3>
        <table border="1" cellspacing="0" cellpadding="5">
            <tr>
                <th>Invoice</th>
                <th>Date</th>
                <th>Due Date</th>
                <th>Outstanding Amount</th>
            </tr>
    """
    for invoice in unpaid_invoices:
        report_html += f"""
            <tr>
                <td>{invoice['name']}</td>
                <td>{invoice['posting_date']}</td>
                <td>{invoice['due_date']}</td>
                <td>{invoice['outstanding_amount']}</td>
            </tr>
        """
    report_html += """
        </table>
        </body>
        </html>
    """
    return report_html

def create_pdf_attachment(html, customer_name):
    frappe.logger().info(f"Creating PDF attachment for customer: {customer_name}")
    pdf_data = get_pdf(html)
    file_doc = save_file(f"Unpaid_Invoices_Report_{customer_name}.pdf", pdf_data, "Customer", customer_name, is_private=True)
#    file_doc.file_url = f"/private/files/Unpaid_Invoices_Report_{customer_name}.pdf"  # Adjust the file URL if necessary
    return file_doc  # Return the file document

def send_email(customer_name, customer_email, report_content, pdf_attachment):
    subject = f"Unpaid Invoices Report for {customer_name}"
    message = f"""
<p>Hi {customer_name},</p>

<p>I hope you’re well.</p>

<p>Here is a copy of your statement showing the remaining unpaid invoice(s). Please ignore this if the attached list is empty.</p>

<p>Please feel free to contact us with any questions.</p>

<p>Kind regards,</p>

<p>Team Eco2Bureau</p>

"""

    pdf_file_name = "Sales Invoice - {docname}.pdf"

    frappe.logger().info(f"Sending email to {customer_email}")

    email_args = {
    "recipients": [customer_email],
    "subject": subject,
    "message": message,
    "attachments": [{
        'fname': "Sales Invoice - {docname}.pdf",
        'fcontent': pdf_attachment.get_content()
    }],
    "reference_doctype": "Sales Invoice",
    "reference_name": docname,
    "cc": [ ],
    "sender": "accounting@eco2.ca",
    "bcc": ["oo@eco2.ca"],
    }   

    frappe.sendmail(**email_args)

@frappe.whitelist()
def create_pdf_attachment_and_send_email(html, customer_name, customer_email, report_content):
    try:
        # Generate PDF data from HTML content (assuming you have get_pdf function)
        pdf_data = get_pdf(html)

        # Save PDF file as a document in ERPNext
        file_doc = frappe.get_doc({
            "doctype": "File",
            "file_name": f"Unpaid_Invoices_Report_{customer_name}.pdf",
            "attached_to_doctype": "Customer",
            "attached_to_name": customer_name,
            "is_private": 1,
            "content": pdf_data
        })
        file_doc.save(ignore_permissions=True)

        # Prepare email arguments
        email_args = {
            "recipients": [customer_email],
            "subject": f"Unpaid Invoices Report for {customer_name}",
            "message": f"""Hi {customer_name}, I hope you’re well.\n
Here is a copy of your statement showing the remaining unpaid invoice(s).\n
Please feel free to contact us with any question.\n
Kind regards,\n
\n
Team Eco2Bureau\n
\n
Eco2Bureau\n
www.eco2.ca\n
1(514)745-6430""",
            "attachments": [{
                'fname': file_doc.file_name,
                'fcontent': pdf_data
            }],
            "reference_doctype": "Customer",
            "reference_name": customer_name,
            "cc": [],
            "sender": "accounting@eco2.ca",
            "bcc": ["oo@eco2.ca", "nahomaraya8@gmail.com"]
        }

        # Send email using frappe.sendmail
        frappe.sendmail(**email_args)

        return {"message": "Email sent successfully with PDF attachment."}

    except Exception as e:
        frappe.log_error(f"Error creating PDF and sending email: {e}")
        return frappe.utils.response.report_error(_("Error"), _("Failed to create PDF and send email."))

@frappe.whitelist()
def send_unpaid_invoices_report():
    customers = frappe.get_all("Customer", fields=["name", "customer_name", "email_id"])

    for customer in customers:
        try:
            response = frappe.get_attr("emails.unpaid_invoices.get_unpaid_invoices")(
                customer_name=customer.name
            )

            if not response or not response.get("unpaid_invoices"):
                continue

            unpaid_invoices = response["unpaid_invoices"]
            customer_email = response.get("customer_email") or customer.get("email_id")
            customer_name = response.get("customer_name") or customer.customer_name

            report_content = frappe.get_attr("emails.unpaid_invoices.generate_report_content_api")(
                unpaid_invoices=frappe.as_json(unpaid_invoices)
            )

            report_html = frappe.get_attr("emails.unpaid_invoices.generate_report_html_api")(
                unpaid_invoices=frappe.as_json(unpaid_invoices)
            )

            frappe.get_attr("emails.unpaid_invoices.create_pdf_attachment_and_send_email")(
                html=report_html,
                customer_name=customer_name,
                customer_email=customer_email,
                report_content=report_content
            )

            frappe.logger().info(f"[{today()}] Sent unpaid invoices report to {customer_name} ({customer_email})")

        except Exception as e:
            frappe.logger().error(f"Failed for customer {customer.name}: {str(e)}")


