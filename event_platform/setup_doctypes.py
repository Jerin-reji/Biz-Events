import frappe

def create():
    # Delete the old DocTypes if they exist
    if frappe.db.exists("DocType", "Event Registration"):
        frappe.delete_doc("DocType", "Event Registration", force=True)
        print("Deleted DocType: Event Registration")
        
    if frappe.db.exists("DocType", "Ticketed Event"):
        frappe.delete_doc("DocType", "Ticketed Event", force=True)
        print("Deleted DocType: Ticketed Event")

    if frappe.db.exists("DocType", "Event"):
        frappe.delete_doc("DocType", "Event", force=True)
        print("Deleted DocType: Event")

    # 1. Update/Create the Event DocType
    if not frappe.db.exists("DocType", "Event"):
        frappe.get_doc({
            "doctype": "DocType",
            "name": "Event",
            "module": "Event Platform",
            "custom": 1,
            "naming_rule": "Expression",
            "autoname": "EVT-.YYYY.-.#####",
            "fields": [
                {"fieldname": "title", "fieldtype": "Data", "label": "Event Title", "reqd": 1},
                {"fieldname": "conductor", "fieldtype": "Data", "label": "Conducted By", "default": "BizAxl Team"},
                {"fieldname": "location", "fieldtype": "Data", "label": "Venue / Location", "reqd": 1},
                {"fieldname": "event_date", "fieldtype": "Datetime", "label": "Date & Time", "reqd": 1},
                {"fieldname": "price", "fieldtype": "Currency", "label": "Ticket Price", "default": "0"},
                {"fieldname": "capacity", "fieldtype": "Int", "label": "Total Capacity"},
                {"fieldname": "description", "fieldtype": "Text Editor", "label": "Description"},
                
                # Standard fields required by Event python controller
                {"fieldname": "subject", "fieldtype": "Small Text", "label": "Subject"},
                {"fieldname": "starts_on", "fieldtype": "Datetime", "label": "Starts on"},
                {"fieldname": "ends_on", "fieldtype": "Datetime", "label": "Ends on"},
                {"fieldname": "repeat_this_event", "fieldtype": "Check", "label": "Repeat this Event"},
                {"fieldname": "repeat_on", "fieldtype": "Select", "label": "Repeat On", "options": "\nDaily\nWeekly\nMonthly\nYearly"},
                {"fieldname": "sync_with_google_calendar", "fieldtype": "Check", "label": "Sync with Google Calendar"},
                {"fieldname": "google_calendar", "fieldtype": "Link", "options": "Google Calendar", "label": "Google Calendar"},
                {"fieldname": "add_video_conferencing", "fieldtype": "Check", "label": "Add Video Conferencing"},
                {"fieldname": "event_participants", "fieldtype": "Table", "options": "Event Participants", "label": "Event Participants"},
                {"fieldname": "event_type", "fieldtype": "Select", "options": "Private\nPublic", "default": "Public", "label": "Event Type"},
                {"fieldname": "status", "fieldtype": "Select", "options": "Open\nCompleted\nClosed\nCancelled", "default": "Open", "label": "Status"}
            ],
            "permissions": [{"role": "System Manager", "read": 1, "write": 1, "create": 1}, {"role": "Guest", "read": 1}]
        }).insert(ignore_permissions=True)
        print("Created DocType: Event")

    # 2. Update the Event Registration DocType
    if not frappe.db.exists("DocType", "Event Registration"):
        frappe.get_doc({
            "doctype": "DocType",
            "name": "Event Registration",
            "module": "Event Platform",
            "custom": 1,
            "naming_rule": "Expression",
            "autoname": "TKT-.YYYY.-.#####",
            "fields": [
                {"fieldname": "event", "fieldtype": "Link", "options": "Event", "label": "Event", "reqd": 1},
                {"fieldname": "customer_name", "fieldtype": "Data", "label": "Customer Name", "reqd": 1},
                {"fieldname": "customer_email", "fieldtype": "Data", "label": "Email", "reqd": 1},
                {"fieldname": "quantity", "fieldtype": "Int", "label": "Number of People", "default": "1", "reqd": 1},
                {"fieldname": "total_amount", "fieldtype": "Currency", "label": "Total Amount", "read_only": 1},
                {"fieldname": "payment_status", "fieldtype": "Select", "options": "Pending\nPaid\nFailed", "default": "Pending"},
                {"fieldname": "check_in_status", "fieldtype": "Select", "options": "Registered\nChecked-In", "default": "Registered"}
            ],
            "permissions": [{"role": "System Manager", "read": 1, "write": 1, "create": 1}]
        }).insert(ignore_permissions=True)
        print("Created DocType: Event Registration")

    frappe.db.commit()

def create_demo_event():
    # Clear redis locks
    try:
        frappe.cache().delete_keys("document_lock:*")
        print("Cleared redis document locks!")
    except Exception as e:
        print("Failed to clear redis locks:", e)

    # Recreate the demo event with correct fields
    try:
        # Delete ALL events with the summit title to prevent duplicates
        events = frappe.get_all("Event", filters={"title": "BizAxl Global Tech Summit 2026"})
        for e in events:
            frappe.delete_doc("Event", e.name, force=True)
        
        frappe.get_doc({
            "doctype": "Event",
            "title": "BizAxl Global Tech Summit 2026",
            "subject": "BizAxl Global Tech Summit 2026",
            "starts_on": "2026-08-15 09:30:00",
            "conductor": "BizAxl Innovation Lab",
            "location": "Tech Hub Hall A, Bangalore",
            "event_date": "2026-08-15 09:30:00",
            "price": 1500,
            "capacity": 100,
            "description": "<p>Join us for the ultimate technology conference featuring world-class speakers, interactive workshops, and networking opportunities.</p>"
        }).insert(ignore_permissions=True)
        frappe.db.commit()
        print("Created demo event successfully!")
    except Exception as e:
        print("Error creating demo event:", e)
