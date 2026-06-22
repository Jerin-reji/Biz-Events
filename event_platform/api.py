import frappe
from datetime import datetime

def calculate_dynamic_price(event):
    base_price = float(event.price or 0)
    if base_price <= 0:
        return 0.0

    current_price = base_price
    
    # 1. Capacity-based surge pricing (+10% at 50% filled, +25% at 80% filled)
    if event.capacity:
        registered_count = frappe.db.count('Event Registration', {'event': event.name})
        fill_ratio = float(registered_count) / float(event.capacity)
        if fill_ratio >= 0.8:
            current_price *= 1.25
        elif fill_ratio >= 0.5:
            current_price *= 1.10

    # 2. Time-based urgency pricing (+15% if event starts in less than 3 days)
    if event.event_date:
        event_time = frappe.utils.get_datetime(event.event_date)
        now_time = datetime.now()
        time_left = event_time - now_time
        days_left = time_left.days
        if 0 <= days_left <= 3:
            current_price *= 1.15

    return round(current_price, 2)


@frappe.whitelist(allow_guest=True)
def get_active_events():
    events = frappe.get_all(
        'Ticketed Event',
        fields=['name', 'title', 'event_date', 'price', 'description', 'capacity'],
        order_by='event_date asc'
    )
    for event in events:
        event['dynamic_price'] = calculate_dynamic_price(event)
    return events


@frappe.whitelist(allow_guest=True)
def book_ticket():
    event_id = frappe.form_dict.get('event')
    name = frappe.form_dict.get('customer_name')
    email = frappe.form_dict.get('customer_email')

    if not event_id or not name or not email:
        frappe.throw('Please fill in all required fields.')

    event = frappe.get_doc('Ticketed Event', event_id)
    
    # Verify capacity
    if event.capacity:
        registered_count = frappe.db.count('Event Registration', {'event': event_id})
        if registered_count >= event.capacity:
            frappe.throw('Sorry, this event is fully booked!')

    # Calculate current dynamic price for this transaction
    final_price = calculate_dynamic_price(event)

    qr_token = frappe.generate_hash(length=16)

    ticket = frappe.get_doc({
        'doctype': 'Event Registration',
        'event': event_id,
        'customer_name': name,
        'customer_email': email,
        'payment_status': 'Pending',
        'price': final_price,
        'qr_token': qr_token
    })
    ticket.insert(ignore_permissions=True)
    frappe.db.commit()

    return {
        'ticket_id': ticket.name,
        'qr_token': qr_token,
        'price': final_price
    }
