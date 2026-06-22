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

def create_demo_events():
    # Clear redis locks
    try:
        frappe.cache().delete_keys("document_lock:*")
        print("Cleared redis document locks!")
    except Exception as e:
        print("Failed to clear redis locks:", e)

    # Recreate the demo events with correct fields
    demo_events = [
        {
            "title": "BizAxl Global Tech Summit 2026",
            "conductor": "BizAxl Innovation Lab (Featuring Dr. Aris Thorne)",
            "location": "Tech Hub Hall A, Bangalore",
            "event_date": "2026-08-15 09:30:00",
            "starts_on": "2026-08-15 09:30:00",
            "ends_on": "2026-08-15 17:30:00",
            "price": 1500,
            "capacity": 100,
            "description": """
<div class="space-y-4">
  <p class="text-zinc-600 text-16 mb-4">Join us for the ultimate technology conference featuring world-class speakers, interactive panels, and networking opportunities designed for modern engineers and tech leaders.</p>
  <div class="bg-zinc-50 border border-zinc-100 rounded-xl p-6 mb-6">
    <h3 class="font-bold text-[#05133C] text-18 mb-3">Event Highlights & Panel:</h3>
    <ul class="list-disc list-inside text-sm text-zinc-600 space-y-2">
      <li><strong>Lead Conductor & Keynote:</strong> Dr. Aris Thorne (Chief AI Scientist, BizAxl Innovation Lab)</li>
      <li><strong>Guest Panelist:</strong> Sophia Patel (Head of Product, FutureWeb)</li>
      <li><strong>Topics Covered:</strong> Generative AI, Edge Computing, Decentralized Networks, and Web 3.0</li>
      <li><strong>Inclusions:</strong> Full-day access pass, delegate kit, lunch, and networking dinner voucher.</li>
    </ul>
  </div>
  <p class="text-xs text-zinc-400"><em>Note: Registration closes 48 hours before the event starts. Please arrive 30 minutes early for check-in.</em></p>
</div>
"""
        },
        {
            "title": "Echoes in the Valley — Live Concert",
            "conductor": "Neon Lights Band & DJ Sarah",
            "location": "Starlight Amphitheater, Pune",
            "event_date": "2026-09-05 18:00:00",
            "starts_on": "2026-09-05 18:00:00",
            "ends_on": "2026-09-05 22:00:00",
            "price": 2500,
            "capacity": 250,
            "description": """
<div class="space-y-4">
  <p class="text-zinc-600 text-16 mb-4">Prepare for a night of electrifying rhythm, acoustic melodies, and stunning light shows under the open starry sky. An unforgettable experience for music lovers.</p>
  <div class="bg-zinc-50 border border-zinc-100 rounded-xl p-6 mb-6">
    <h3 class="font-bold text-[#05133C] text-18 mb-3">Artist Lineup & Details:</h3>
    <ul class="list-disc list-inside text-sm text-zinc-600 space-y-2">
      <li><strong>Headlining Act:</strong> The Neon Lights Band (Performing their platinum album 'Echoes')</li>
      <li><strong>Opening Set:</strong> DJ Sarah (Electronic Ambient Loops)</li>
      <li><strong>Vocalists:</strong> Marcus Vance & Kiara Smith</li>
      <li><strong>Event Features:</strong> Curated gourmet food trucks, interactive light installations, and official merchandise booths.</li>
    </ul>
  </div>
  <p class="text-xs text-zinc-400"><em>Age Limit: Open to all ages. Children under 8 get free entry without a seat allocation.</em></p>
</div>
"""
        },
        {
            "title": "Rohan Joshi Unfiltered",
            "conductor": "Rohan Joshi (Standup Comedian)",
            "location": "The Joke Factory, Mumbai",
            "event_date": "2026-07-30 20:00:00",
            "starts_on": "2026-07-30 20:00:00",
            "ends_on": "2026-07-30 21:30:00",
            "price": 799,
            "capacity": 80,
            "description": """
<div class="space-y-4">
  <p class="text-zinc-600 text-16 mb-4">Catch the veteran comedian live as he breaks down modern-day existential crises, social media absurdity, and aging in his brand-new, highly anticipated standup hour.</p>
  <div class="bg-zinc-50 border border-zinc-100 rounded-xl p-6 mb-6">
    <h3 class="font-bold text-[#05133C] text-18 mb-3">Show Information:</h3>
    <ul class="list-disc list-inside text-sm text-zinc-600 space-y-2">
      <li><strong>Performer:</strong> Rohan Joshi (Co-founder, AIB & Comedy Icon)</li>
      <li><strong>Opening Act:</strong> Aishwarya Mohanraj (15-minute special set)</li>
      <li><strong>Duration:</strong> 90 minutes of absolute, non-stop laughter.</li>
      <li><strong>Warning:</strong> Strong language, adult themes. Strictly 18+ only.</li>
    </ul>
  </div>
  <p class="text-xs text-zinc-400"><em>Photography or recording of the show is strictly prohibited. Doors close exactly at 20:00.</em></p>
</div>
"""
        },
        {
            "title": "Canvas of Shadows — Art & Reading",
            "conductor": "Arundhati Roy (Author) & Priya Nair (Artist)",
            "location": "Gallery D'Art, Delhi",
            "event_date": "2026-10-12 11:00:00",
            "starts_on": "2026-10-12 11:00:00",
            "ends_on": "2026-10-12 15:00:00",
            "price": 0,
            "capacity": 50,
            "description": """
<div class="space-y-4">
  <p class="text-zinc-600 text-16 mb-4">An exclusive afternoon combining visual abstract art with a live reading session and interactive Q&A of the year's most anticipated novel.</p>
  <div class="bg-zinc-50 border border-zinc-100 rounded-xl p-6 mb-6">
    <h3 class="font-bold text-[#05133C] text-18 mb-3">Featured Authors & Artists:</h3>
    <ul class="list-disc list-inside text-sm text-zinc-600 space-y-2">
      <li><strong>Author / Guest:</strong> Arundhati Roy (Reading from her upcoming book 'Shadows of the City')</li>
      <li><strong>Exhibition Artist:</strong> Priya Nair (Presenting 25 oil-on-canvas abstract paintings)</li>
      <li><strong>Schedule:</strong> 11:00 Art Exhibition Opens | 13:00 Book Reading & Discussion | 14:00 Book Signing</li>
      <li><strong>Entry:</strong> Free registration but mandatory ticket pass due to limited seats.</li>
    </ul>
  </div>
  <p class="text-xs text-zinc-400"><em>Complimentary coffee and snacks will be served during the networking session.</em></p>
</div>
"""
        }
    ]

    for de in demo_events:
        try:
            # Delete existing events with the same title to prevent duplicate build-up
            events = frappe.get_all("Event", filters={"title": de["title"]})
            for e in events:
                frappe.delete_doc("Event", e.name, force=True)
            
            # Setup fields
            event_doc = {
                "doctype": "Event",
                "title": de["title"],
                "subject": de["title"],
                "starts_on": de["starts_on"],
                "ends_on": de["ends_on"],
                "conductor": de["conductor"],
                "location": de["location"],
                "event_date": de["event_date"],
                "price": de["price"],
                "capacity": de["capacity"],
                "description": de["description"],
                "event_type": "Public",
                "status": "Open"
            }
            frappe.get_doc(event_doc).insert(ignore_permissions=True)
            print(f"Created demo event: {de['title']}")
        except Exception as e:
            print(f"Error creating event {de['title']}: {e}")

    frappe.db.commit()
    print("Demo events database seed completed successfully!")


