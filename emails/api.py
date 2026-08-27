# emails/api.py

import frappe
from frappe.core.doctype.communication.email import make
from frappe.utils.pdf import get_pdf
from frappe import _


@frappe.whitelist(allow_guest=False)
def create_purchase_order():
    item_code = frappe.form_dict.get("item_code")
    qty = float(frappe.form_dict.get("qty", 0))
    warehouse = frappe.form_dict.get("warehouse")

    if not item_code or qty <= 0:
        frappe.throw(_("Invalid item or quantity."))

    # Fetch preferred supplier
    supplier = frappe.db.get_value("Item Supplier", {"parent": item_code}, "supplier")
    if not supplier:
        frappe.throw(_("No supplier found for this item."))

    # Create Purchase Order doc
    po = frappe.new_doc("Purchase Order")
    po.supplier = supplier
    po.schedule_date = frappe.utils.nowdate()
    po.append("items", {
        "item_code": item_code,
        "qty": qty,
        "warehouse": warehouse,
        "schedule_date": frappe.utils.nowdate()
    })
    po.insert(ignore_permissions=True)

    frappe.msgprint(f"Purchase Order <a href='/app/purchase-order/{po.name}'>{po.name}</a> created.")
    frappe.response["type"] = "redirect"
    frappe.response["location"] = f"/app/purchase-order/{po.name}"

@frappe.whitelist()
def send_invoice_notifications(docname):
    # Get the Sales Invoice document
    sales_invoice = frappe.get_doc("Sales Invoice", docname)
    for recipient in sales_invoice.custom_invoice_recipients_:
        if recipient.email:
            # Skip sending email to accounting@coresales.ca
            if recipient.email == "accounting@coresales.ca" or recipient.email == "omar@test.com":
                continue
                
            # Prepare the print format HTML
            print_format_html = """
    <div id="header-html" class="hidden-pdf">
       <div id="variables" style="display:none;">
          <span id="margin-top">1mm</span>
          <span id="margin-left">1mm</span>
          <span id="margin-right">1mm</span>
          <span id="margin-bottom">1mm</span>
       </div>
    </div>
    <div class="row">
      {% if doc.company == 'Distingo Home Staging' %}
        <div class="col-xs-6 img-with-text" style="padding-right: 20px;">
            <img src="/files/DHS_ Horizontal Logo_Color (8.5x3).png" style="width: 50%;">
            <p>
                4470 Chemin des Cageux #404 <br>
                Laval, QC H7W 2S7 <br>
                Phone: 514-771-8578 <br>
                Email: info@distingohomestaging.ca <br>
                <br> <!-- Add some extra space here -->
            </p>
        </div>
    {% else %}
        <div class="col-xs-6 img-with-text">
            <img src="/files/logo.jpg" style="width: 50%;">
            <p>
                6672 rue Metivier
                Montreal, QC H4K 2L1 <br>
                Phone: (514)745-6430 <br>
                Email: info@eco2.ca <br>
            </p>
        </div>
    {% endif %}

       <div class="col-xs-6">
          <p align="right" style="font-size:25px;"> {{ _("Sales Invoice") }} </p>
          <table align="right" style="border: 1px solid black">
             <tr>
                <td class="textcolor">{{ _("Invoice") }}#</td>
                <td align="right">{{doc.name}}</td>
             </tr>
             <tr>
                <td class="textcolor">{{ _("Date") }} </td>
                <td align="right">{{ doc.get_formatted("posting_date") }}</td>
             </tr>
          </table>
       </div>
    </div>

    <table style="width:  100%;margin-top:30px">
       <tr>
          <td style="width: 20%;" class="textcolor"> {{ _("Customer") }} </td>
          <td style="width: 30%;"> {{doc.customer}}</td>
       </tr>
       <tr>
          <td style="width: 20%;" class="textcolor"> {{ _("Billing Address") }} </td>
          {% if doc.customer_address %}
          {%  set billing = frappe.get_doc("Address", doc.customer_address) %}
          {% endif %}
          <td style="width: 30%;">
             {% if billing  %}
             {{ billing.address_line1 or '' }}<br>{% if billing.address_line2 %} {{ billing.address_line2 or '' }}<br>{% endif %}{{ billing.city or '' }} {{ billing.state  or ''}} {{ billing.pincode or '' }} <br/>{{ billing.country  or ''}}
             {% endif %}
          </td>
          {% if doc.shipping_address_name %}
          {%  set shipping = frappe.get_doc("Address", doc.shipping_address_name) %}
          {% else %}
          {%  set shipping = billing %}
          {% endif %}
          <td style="width: 20%;" class="textcolor"> {{ _("Shipping Address") }}</td>
          <td style="width: 30%;">
             {% if shipping %}
             {{ shipping.address_line1 or '' }}<br>{% if shipping.address_line2 %} {{ shipping.address_line2 or '' }}<br>{% endif %}{{ shipping.city or '' }} {{ shipping.state  or ''}} {{ shipping.pincode or '' }}<br/>{{ shipping.country or '' }}
             {% endif %}
          </td>
       </tr>
        <tr>
              <td style="width: 20%;" class="textcolor"> {{ _("Customer's PO") }}</td>
              <td style="width: 30%;"> {{ doc.po_no or ''}} </td>
       </tr>
    </table>
    <br/>
    <div>
    <div>
    <div>
       <table class="table table-bordered">
           {% if doc.company == 'Distingo Home Staging' %}
            <tr>
             <th  class="border" style="text-align:left;width: 20%;"> {{ _("SERVICE") }}</th>
             <th  class="border" style="text-align:left;width: 28%;"> {{ _("DESCRIPTION") }}</th>
             <th  class="border" style="text-align:right;width: 12%;"> {{_("QUANTITÉ ") }}</th>
             <th  class="border" style="text-align:right;width: 15%;"> {{_("PRIX UNITAIRE") }}</th>
             <th  class="border" style="text-align:right;width: 25%;"> {{ _("SOUS TOTAL") }}</th>
          </tr>
          {% endif %}
          <tr>
             <th  class="border" style="text-align:left;width: 20%;"> {{ _("Product") }}</th>
             <th  class="border" style="text-align:left;width: 28%;"> {{ _("Description") }}</th>
             <th  class="border" style="text-align:right;width: 12%;"> {{_("Quantity") }}</th>
             <th  class="border" style="text-align:right;width: 15%;"> {{_("Unit Price") }}</th>
             <th  class="border" style="text-align:right;width: 25%;"> {{ _("Sub Total") }}</th>
          </tr>
          {% for row in doc.items %}
          <tr>
             <td class="border" style="text-align:left;"> {{ _(row.item_code) }}</td>
             <td class="border" style="text-align:left;">{{ _(row.description)}} </td>
             <td class="border" style="text-align:right;"> {{ _(row.qty) }} {{ _(row.uom) }} </td>
             <td class="border" style="text-align:right;"> {{ frappe.format_value( "%.2f"|format(row.rate), row.meta.get_field('rate'), row)}} </td>
             <td class="border" style="text-align:right;"> {{ frappe.format_value( "%.2f"|format(row.amount), row.meta.get_field('amount'), row)}} </td>
          </tr>
          {% endfor %}
       </table>
    </div>
    <br/>
    <div style="width:100%; height: 120px">
       <table align="right">
          <tr>
             <td class="textcolor">{{ _("Sub Total") }}</td>
             <td class="border" align="right">{{ frappe.format_value( "%.2f"|format(doc.net_total), doc.meta.get_field('net_total')) }}</td>
          </tr>
          {% for tax in doc.taxes %}
          <tr>
             <td class="textcolor"> {{ _(tax.account_head.split('-')[0]) }}</td>
             <td class="border" align="right">{{ frappe.format_value( "%.2f"|format(tax.tax_amount), tax.meta.get_field('tax_amount'))}} </td>
          </tr>
          {% endfor %}
          <!--<tr>-->
          <!--   <td class="textcolor">Taxes</td>-->
          <!--   <td class="border" align="right"> {{ frappe.format_value( "%.2f"|format(doc.total_taxes_and_charges), doc.meta.get_field('total_taxes_and_charges'))}} </td>-->
          <!--</tr>-->
          <tr>
             <td class="textcolor"style="font-size:large">{{ _("Total") }}</td>
             <td class="border" align="right"style="font-size:large"> {{ frappe.format_value( "%.2f"|format(doc.grand_total), doc.meta.get_field('grand_total'))}}</td>
          </tr>
       </table>
       </br>
    </div>
    <div class="text-center">
       {{doc.terms or ''}}
    </div>
    <br/>
    <div class="text-center">
       {{ _(frappe.get_doc('Greeting Setting').sales_invoice_message or '')}}
    </div>
    <br/>
    <br/>
    <p class="text-center">
       GST: 861257186 <br/>
       PST: 1032821665
    </p>
    """
            context = {
                'doc': sales_invoice
            }
            print_format_html = frappe.render_template(print_format_html, context)

            # Prepare the Jinja HTML message
            jinja_html = """
            {% if doc.customer_language == 'en' %}
            <p>Hi {{ contact_person }},</p>

            <p>I hope you’re well. We want to thank you for your trust in Eco2Bureau.</p>

            <p>Please see attached invoice number {{ doc.name }}, due on {{ doc.due_date }}.</p>

            <p>Don’t hesitate to reach out if you have any questions.</p>

            <p>Kind regards,</p>

            <p>Team Eco2Bureau</p>

            <p>
              Eco2Bureau<br>
              <a href="https://www.eco2.ca">www.eco2.ca</a><br>
              1(514)745-6430
            </p>
            {% else %}
            <p>Bonjour {{ contact_person }},</p>

            <p>J'espère que vous allez bien. Nous tenons à vous remercier pour la confiance que vous avez accordée à Eco2Bureau.</p>

            <p>Vous trouverez ci-joint la facture numéro {{ doc.name }}, payable le {{ doc.due_date }}.</p>

            <p>N'hésitez pas à nous contacter si vous avez des questions.</p>

            <p>Nous vous prions d'agréer, Madame, Monsieur, l'expression de nos salutations distinguées,</p>

            <p>L'équipe Eco2Bureau</p>

            <p>
              Eco2Bureau<br>
              <a href="https://www.eco2.ca">www.eco2.ca</a><br>
              1(514)745-6430
            </p>
            {% endif %}
            """

            # Render the Jinja HTML template with the document and recipient context
            message = frappe.render_template(jinja_html, {
                "doc": sales_invoice,
                "contact_person": recipient.contact_person
            })

            # Generate PDF of the Sales Invoice
            pdf_content = get_pdf(print_format_html)
            file_name = f"Sales Invoice - {docname}.pdf"
            pdf_file = frappe.get_doc({
                "doctype": "File",
                "file_name": file_name,
                "content": pdf_content,
                "is_private": 1
            })

            pdf_file.save(ignore_permissions=True)

            # Create the attachment dictionary
            attachment = {
                "fname": file_name,
                "fcontent": pdf_content
            }

            # Send email to the recipient
            email_args = {
                "recipients": [recipient.email],
                "subject": "Eco2Bureau - Invoice/Facture",
                "message": message,
                "attachments": [attachment],
                "reference_doctype": "Sales Invoice",
                "reference_name": docname,
                "bcc": ["oo@eco2.ca"],
            }

            frappe.sendmail(**email_args)
    
    return _("Emails sent successfully.")

@frappe.whitelist()
def get_customer_contacts(customer):
    contacts = frappe.get_all('Contact', filters={'link_name': customer}, fields=['name', 'first_name', 'last_name', 'email_id', 'phone'])
    return contacts

@frappe.whitelist()
def send_unpaid_invoices_report(customer_name=None):
    frappe.logger().info("Executing send_unpaid_invoices_report")
    filters = {"outstanding_amount": [">", 0]}
    if customer_name:
        filters["customer"] = customer_name

    customers = frappe.get_all("Sales Invoice", filters=filters, fields=["customer"], distinct=True)

    for customer in customers:
        customer_name = customer["customer"]
        unpaid_invoices = frappe.get_all("Sales Invoice", filters={"customer": customer_name, "outstanding_amount": [">", 0]}, fields=["name", "posting_date", "due_date", "outstanding_amount"])
        
        if not unpaid_invoices:
            continue

        report_content = generate_report_content(unpaid_invoices)
        customer_email = frappe.get_value("Customer", customer_name, "email_id")
        
        if customer_email:
            try:
                send_email(customer_name, customer_email, report_content)
            except Exception as e:
                frappe.logger().error(f"Error sending unpaid invoices report to {customer_email}: {e}")
    return "Unpaid invoices report sent."

def generate_report_content(unpaid_invoices):
    report_content = "List of Unpaid Invoices:\n\n"
    for invoice in unpaid_invoices:
        report_content += f"Invoice: {invoice['name']}, Date: {invoice['posting_date']}, Due Date: {invoice['due_date']}, Outstanding Amount: {invoice['outstanding_amount']}\n"
    return report_content

def send_email(customer_name, customer_email, report_content):
    subject = f"Unpaid Invoices Report for {customer_name}"
    message = f"""Hi {customer_name}, I hope you’re well.\n
Here is a copy of your statement showing the remaining unpaid invoice(s).\n
Please feel free to contact us with any question.\n
Kind regards,\n
\n
Team Eco2Bureau\n
\n
Eco2Bureau\n
www.eco2.ca\n
1(514)745-6430"""

    frappe.logger().info(f"Sending email to {customer_email}")
    make(subject=subject,sender="accounting@eco2.ca", recipients=[customer_email], content=report_content + "\n\n" + message, doctype="Sales Invoice")

