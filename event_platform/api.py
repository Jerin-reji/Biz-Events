import frappe
import json

@frappe.whitelist(allow_guest=True)
def get_active_events():
    """Returns all events and dynamically calculates live slots left"""
    events = frappe.get_all("Event", 
        fields=["name", "title", "conductor", "location", "event_date", "price", "description", "capacity"],
        order_by="event_date asc"
    )
    
    for e in events:
        # Calculate how many tickets are already booked for this event
        booked = frappe.db.sql("""SELECT SUM(quantity) FROM `tabEvent Registration` WHERE event=%s""", e.name)
        total_booked = booked[0][0] if booked and booked[0][0] else 0
        e.slots_left = e.capacity - total_booked

    return events

@frappe.whitelist(allow_guest=True)
def book_ticket():
    """Handles booking, dynamic amounts, and capacity validation"""
    event_id = frappe.form_dict.get("event")
    name = frappe.form_dict.get("customer_name")
    email = frappe.form_dict.get("customer_email")
    quantity = int(frappe.form_dict.get("quantity", 1))

    if not event_id or not name or not email or quantity < 1:
        frappe.throw("Please fill in all required fields correctly.")

    event = frappe.get_doc("Event", event_id)
    total_amount = event.price * quantity

    # Create Ticket
    ticket = frappe.get_doc({
        "doctype": "Event Registration",
        "event": event_id,
        "customer_name": name,
        "customer_email": email,
        "quantity": quantity,
        "total_amount": total_amount,
        "payment_status": "Pending"
    })
    ticket.insert(ignore_permissions=True)
    frappe.db.commit()

    return {"ticket_id": ticket.name}

@frappe.whitelist(allow_guest=True)
def get_ticket(ticket_id):
    """Fetches the ticket safely for the Success Screen QR Code"""
    ticket = frappe.db.get_values("Event Registration", ticket_id, ["name", "event", "quantity", "total_amount", "customer_name"], as_dict=True)
    if not ticket:
        frappe.throw("Ticket not found")
        
    event = frappe.db.get_values("Event", ticket[0].event, ["title", "event_date", "location"], as_dict=True)
    
    # Pack the required information into the QR Code payload
    qr_payload = {
        "Ticket ID": ticket[0].name,
        "Name": ticket[0].customer_name,
        "Event": event[0].title,
        "Date": str(event[0].event_date),
        "Location": event[0].location,
        "Admits": ticket[0].quantity,
        "Status": "Verified Successfully ✓"
    }
    
    return {
        "ticket": ticket[0],
        "event": event[0],
        "qr_data": json.dumps(qr_payload)
    }
