import frappe


def create():
    # 1. Create the Ticketed Event DocType (avoid conflict with Frappe core Event)
    if not frappe.db.exists('DocType', 'Ticketed Event'):
        frappe.get_doc({
            'doctype': 'DocType',
            'name': 'Ticketed Event',
            'module': 'Event Platform',
            'custom': 1,
            'naming_rule': 'Expression',
            'autoname': 'EVT-.YYYY.-.#####',
            'fields': [
                {'fieldname': 'title', 'fieldtype': 'Data', 'label': 'Event Title', 'reqd': 1},
                {'fieldname': 'event_date', 'fieldtype': 'Datetime', 'label': 'Date and Time', 'reqd': 1},
                {'fieldname': 'price', 'fieldtype': 'Currency', 'label': 'Ticket Price', 'default': '0'},
                {'fieldname': 'capacity', 'fieldtype': 'Int', 'label': 'Total Capacity'},
                {'fieldname': 'description', 'fieldtype': 'Text Editor', 'label': 'Description'}
            ],
            'permissions': [
                {'role': 'System Manager', 'read': 1, 'write': 1, 'create': 1},
                {'role': 'Guest', 'read': 1}
            ]
        }).insert(ignore_permissions=True)
        print('Created DocType: Ticketed Event')
    else:
        print('Ticketed Event already exists - skipping')

    # 2. Create the Event Registration DocType
    if not frappe.db.exists('DocType', 'Event Registration'):
        frappe.get_doc({
            'doctype': 'DocType',
            'name': 'Event Registration',
            'module': 'Event Platform',
            'custom': 1,
            'naming_rule': 'Expression',
            'autoname': 'TKT-.YYYY.-.#####',
            'fields': [
                {'fieldname': 'event', 'fieldtype': 'Link', 'options': 'Ticketed Event', 'label': 'Event', 'reqd': 1},
                {'fieldname': 'customer_name', 'fieldtype': 'Data', 'label': 'Customer Name', 'reqd': 1},
                {'fieldname': 'customer_email', 'fieldtype': 'Data', 'label': 'Email', 'reqd': 1},
                {'fieldname': 'payment_status', 'fieldtype': 'Select', 'options': 'Pending\nPaid\nFailed', 'default': 'Pending'},
                {'fieldname': 'price', 'fieldtype': 'Currency', 'label': 'Price Paid', 'default': '0'},
                {'fieldname': 'check_in_status', 'fieldtype': 'Select', 'options': 'Registered\nChecked-In', 'default': 'Registered'},
                {'fieldname': 'qr_token', 'fieldtype': 'Data', 'label': 'Secure QR Token', 'read_only': 1}
            ],
            'permissions': [
                {'role': 'System Manager', 'read': 1, 'write': 1, 'create': 1}
            ]
        }).insert(ignore_permissions=True)
        print('Created DocType: Event Registration')
    else:
        print('Event Registration already exists - skipping')

    frappe.db.commit()
    print('DocType setup complete.')


def fix_link():
    import frappe
    frappe.db.sql("UPDATE `tabDocField` SET `options`='Ticketed Event' WHERE `parent`='Event Registration' AND `fieldname`='event'")
    frappe.db.commit()
    print('Fixed Event Registration event field -> Ticketed Event')
