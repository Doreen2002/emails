import frappe

def send_unpaid_invoices_report_customer():
    customers = frappe.get_all('Customer', fields=['name', 'email_id'])  # Adjust fields as needed

    for customer in customers:
        customer_name = customer.get('name')
        customer_email = customer.get('email_id')

        # Fetch unpaid invoices directly
        get_unpaid_invoices = frappe.get_attr('emails.unpaid_invoices.get_unpaid_invoices')
        response = get_unpaid_invoices(customer_name=customer_name)

        if response.get('unpaid_invoices'):
            unpaid_invoices = response['unpaid_invoices']

            # Generate report content
            generate_report_content = frappe.get_attr('emails.unpaid_invoices.generate_report_content_api')
            report_content_response = generate_report_content(unpaid_invoices=unpaid_invoices)

            # Generate report HTML
            generate_report_html = frappe.get_attr('emails.unpaid_invoices.generate_report_html_api')
            report_html_response = generate_report_html(unpaid_invoices=unpaid_invoices)

            # Create PDF attachment
            create_pdf_attachment = frappe.get_attr('emails.unpaid_invoices.create_pdf_attachment_api')
            pdf_attachment_response = create_pdf_attachment(
                html=report_html_response.get('message'),
                customer_name=customer_name
            )

            # Send email with attachment
            send_email = frappe.get_attr('emails.unpaid_invoices.create_pdf_attachment_and_send_email')
            send_email(
                html=report_html_response.get('message'),
                customer_name=customer_name,
                customer_email=customer_email,
                report_content=report_content_response.get('message')
            )
