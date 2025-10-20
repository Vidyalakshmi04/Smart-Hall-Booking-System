import streamlit as st
from sqlalchemy import create_engine, Column, Integer, String, Date, ForeignKey
from sqlalchemy.orm import declarative_base, sessionmaker, relationship
from datetime import datetime

# ------------------ DATABASE SETUP ------------------
Base = declarative_base()

class Staff(Base):
    __tablename__ = 'staff'
    staff_id = Column(Integer, primary_key=True)
    name = Column(String, nullable=False, unique=True)
    booking_count = Column(Integer, default=0)
    bookings = relationship('BookingSlot', back_populates='staff')

class BookingSlot(Base):
    __tablename__ = 'bookings'
    booking_id = Column(Integer, primary_key=True)
    staff_id = Column(Integer, ForeignKey('staff.staff_id'), nullable=False)
    slot_date = Column(Date, nullable=False)
    slot_number = Column(Integer, nullable=False)
    staff = relationship('Staff', back_populates='bookings')

engine = create_engine('sqlite:///booking_system.db')
Base.metadata.create_all(engine)
Session = sessionmaker(bind=engine)

# ------------------ STREAMLIT CONFIG ------------------
st.set_page_config(page_title="Smart Booking System", page_icon="🗓️", layout="centered")

st.title("🧠 AI-Driven Staff Booking System")
st.write("Easily manage staff and time slot bookings with smart conflict handling.")

menu = st.sidebar.selectbox("Menu", ["Staff Booking", "Admin Dashboard"])

# ------------------ STAFF BOOKING PAGE ------------------
if menu == "Staff Booking":
    st.header("📅 Request a Booking")
    session = Session()

    staff_id = st.number_input("Enter your Staff ID:", min_value=1, step=1)
    slot_number = st.selectbox("Select Slot Number:", [1, 2, 3, 4, 5, 6])
    slot_date = st.date_input("Select Date:")

    # ✅ Custom colored button using HTML styling
    st.markdown("""
        <style>
            div.stButton > button:first-child {
                background-color: #3B82F6;
                color: white;
                border-radius: 10px;
                height: 2.5em;
                width: 100%;
                font-size: 16px;
                border: none;
            }
            div.stButton > button:first-child:hover {
                background-color: #2563EB;
                color: white;
            }
        </style>
    """, unsafe_allow_html=True)

    if st.button("Request Booking"):
        staff = session.get(Staff, staff_id)
        if not staff:
            st.error("❌ Staff not found. Please contact admin.")
        else:
            existing = session.query(BookingSlot).filter_by(
                staff_id=staff_id, slot_date=slot_date, slot_number=slot_number
            ).first()

            if existing:
                st.warning("⚠️ Slot already booked for this date.")
            else:
                conflicts = session.query(BookingSlot).filter_by(
                    slot_date=slot_date, slot_number=slot_number
                ).all()

                chosen_staff = staff
                if conflicts:
                    conflict_ids = [b.staff_id for b in conflicts]
                    conflict_staff = [session.get(Staff, sid) for sid in conflict_ids]
                    conflict_staff_sorted = sorted(conflict_staff, key=lambda s: (s.booking_count >= 3, s.booking_count))

                    if staff in conflict_staff_sorted:
                        if staff.booking_count >= 3:
                            chosen_staff = conflict_staff_sorted[0]
                        else:
                            chosen_staff = staff
                    else:
                        chosen_staff = staff

                    if chosen_staff.staff_id != staff.staff_id:
                        st.warning(f"⚠️ Conflict detected. Booking confirmed for staff ID {chosen_staff.staff_id} with fewer bookings.")
                        session.close()
                    else:
                        new_booking = BookingSlot(staff_id=staff.staff_id, slot_date=slot_date, slot_number=slot_number)
                        session.add(new_booking)
                        staff.booking_count += 1
                        session.commit()
                        st.success(f"✅ Booking confirmed for {staff.name} on {slot_date} (Slot {slot_number}).")
                        session.close()
                else:
                    new_booking = BookingSlot(staff_id=staff.staff_id, slot_date=slot_date, slot_number=slot_number)
                    session.add(new_booking)
                    staff.booking_count += 1
                    session.commit()
                    st.success(f"✅ Booking confirmed for {staff.name} on {slot_date} (Slot {slot_number}).")
                    session.close()

# ------------------ ADMIN DASHBOARD ------------------
elif menu == "Admin Dashboard":
    st.header("🧑‍💼 Admin Dashboard")
        # ✅ Custom colored button using HTML styling
    st.markdown("""
        <style>
            div.stButton > button:first-child {
                background-color: #3B82F6;
                color: white;
                border-radius: 10px;
                height: 2.5em;
                width: 100%;
                font-size: 16px;
                border: none;
            }
            div.stButton > button:first-child:hover {
                background-color: #2563EB;
                color: white;
            }
        </style>
    """, unsafe_allow_html=True)

    password = st.text_input("Enter Admin Password:", type="password")

    if password == "admin123":
        st.success("✅ Password verified!")

        if st.button("Proceed to Admin Panel"):
            st.session_state["admin_access"] = True
            

        if st.session_state.get("admin_access", False):
            session = Session()
            st.markdown("---")
            st.subheader("🛠️ Admin Control Panel")

            # --- Define actions in a list of dicts ---
            actions = [
                {"Action": "Add Staff", "Description": "Add new staff members to the system", "Key": "add_staff"},
                {"Action": "Show Database", "Description": "View all staff and booking records", "Key": "show_db"},
                {"Action": "Clear Data", "Description": "Delete all staff and booking records permanently", "Key": "clear_data"},
            ]

            # --- Display as a table ---
            
            for act in actions:
                cols = st.columns([2, 4, 2])
                cols[0].write(f"**{act['Action']}**")
                cols[1].write(act['Description'])
                if cols[2].button(f"Proceed", key=act['Key']):
                    st.session_state["admin_action"] = act["Key"]

            st.markdown("---")

            # --- Perform the selected admin action ---
            if st.session_state.get("admin_action") == "add_staff":
                st.subheader("👥 Add New Staff")
                staff_id = st.number_input("Enter Staff ID:", min_value=1, step=1)
                staff_name = st.text_input("Enter Staff Name:")
                if st.button("Save Staff"):
                    if session.query(Staff).filter(Staff.staff_id == staff_id).first():
                        st.warning("⚠️ Staff ID already exists.")
                    else:
                        new_staff = Staff(staff_id=staff_id, name=staff_name)
                        session.add(new_staff)
                        session.commit()
                        st.success(f"✅ New staff added: {staff_name} (ID: {staff_id})")

            elif st.session_state.get("admin_action") == "show_db":
                st.subheader("📊 Current Database Records")
                staff_list = session.query(Staff).all()
                booking_list = session.query(BookingSlot).all()

                if not staff_list:
                    st.info("No staff records found.")
                else:
                    st.write("### 👩‍🏫 Staff List")
                    st.dataframe(
                        [{"Staff ID": s.staff_id, "Name": s.name, "Total Bookings": s.booking_count} for s in staff_list]
                    )

                if booking_list:
                    st.write("### 🗓️ Booking List")
                    st.dataframe(
                        [
                            {"Booking ID": b.booking_id, "Staff": session.get(Staff, b.staff_id).name,
                             "Slot Number": b.slot_number, "Date": b.slot_date}
                            for b in booking_list
                        ]
                    )

            elif st.session_state.get("admin_action") == "clear_data":
                st.subheader("⚠️ Clear All Records")
                st.error("This will delete all staff and booking data permanently.")
                if st.button("Confirm Clear Database"):
                    session.query(BookingSlot).delete()
                    session.query(Staff).delete()
                    session.commit()
                    st.success("✅ All staff and booking records cleared.")

            session.close()

    elif password:
        st.error("❌ Incorrect password.")

