from sqlalchemy import create_engine, Column, Integer, String, Date, ForeignKey
from sqlalchemy.orm import declarative_base, sessionmaker, relationship
from datetime import datetime

Base = declarative_base()

class Staff(Base):
    __tablename__ = 'staff'
    staff_id = Column(Integer, primary_key=True)
    name = Column(String, nullable=False, unique=True)
    booking_count = Column(Integer, default=0)  # Track total booked slots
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

def show_database():
    session = Session()
    print("\nDatabase Contents:")

    staff_list = session.query(Staff).all()
    for staff in staff_list:
        print(f"ID: {staff.staff_id}, Name: {staff.name}, Total Booked Count: {staff.booking_count}")

    booking_list = session.query(BookingSlot).all()
    for booking in booking_list:
        staff = session.get(Staff, booking.staff_id)  # Updated to use Session.get()
        print(f"Booking ID: {booking.booking_id}, Staff: {staff.name}, Slot Number: {booking.slot_number}, Date: {booking.slot_date}")

    session.close()



def add_staff():
    session = Session()
    staff_id = int(input("Enter new staff ID: "))
    staff_name = input("Enter new staff name: ")
    
    if session.query(Staff).filter(Staff.staff_id == staff_id).first():
        print("Staff ID already exists.")
        session.close()
        return

    new_staff = Staff(staff_id=staff_id, name=staff_name)
    session.add(new_staff)
    session.commit()
    print(f"New staff added: {staff_name} with ID {staff_id}")
    session.close()

def format_staff_data():
    """Clear all staff and booking details."""
    session = Session()
    
    session.query(BookingSlot).delete()  # Clear all bookings
    session.query(Staff).delete()  # Clear all staff
    session.commit()
    session.close()
    
    print("All staff and booking details have been cleared.")

def request_booking():
    session = Session()

    staff_id = int(input("Enter your staff ID: "))
    slot_number = int(input("Enter slot number (1-6): "))
    slot_date_str = input("Enter the date (YYYY-MM-DD): ")
    
    # Parse the date input
    try:
        slot_date = datetime.strptime(slot_date_str, '%Y-%m-%d').date()
    except ValueError:
        print("Invalid date format. Please use YYYY-MM-DD.")
        session.close()
        return

    # Fetch staff object inside the function to ensure it's updated
    requesting_staff = session.get(Staff, staff_id)
    if not requesting_staff:
        print("Staff not found.")
        session.close()
        return

    # Check if the slot number is valid
    if slot_number not in range(1, 7):
        print("Invalid slot number. Please enter a number between 1 and 6.")
        session.close()
        return

    # Check for existing booking
    existing_booking = session.query(BookingSlot).filter_by(staff_id=requesting_staff.staff_id, slot_date=slot_date, slot_number=slot_number).first()
    if existing_booking:
        print("Slot already booked for this date and time.")
        session.close()
        return

    # Check for booking conflicts
    conflicting_bookings = session.query(BookingSlot).filter_by(slot_date=slot_date, slot_number=slot_number).all()

    if conflicting_bookings:
        # Extract staff IDs from conflicting bookings
        conflicting_staff_ids = [booking.staff_id for booking in conflicting_bookings]
        conflicting_staff = [session.get(Staff, staff_id) for staff_id in conflicting_staff_ids]

        # Sort conflicting staff by their booking counts, with priority to those with fewer bookings
        conflicting_staff_sorted = sorted(conflicting_staff, key=lambda s: (s.booking_count >= 3, s.booking_count))

        # Check if the requesting staff member is in the list of conflicting staff
        if requesting_staff in conflicting_staff_sorted:
            # If requesting staff has fewer bookings than those with 3 or more, give priority
            if requesting_staff.booking_count >= 3:
                # Prioritize staff with fewer bookings if both have 3 or more bookings
                chosen_staff = conflicting_staff_sorted[0]
            else:
                # Otherwise, follow first-come, first-served rule
                chosen_staff = requesting_staff
        else:
            # If the requesting staff is not in the list of conflicting bookings, prioritize them
            chosen_staff = requesting_staff

        # If the chosen staff is not the requesting staff, inform about conflict resolution
        if chosen_staff.staff_id != requesting_staff.staff_id:
            print(f"Conflict detected. Booking confirmed for staff ID {chosen_staff.staff_id} with fewer bookings.")
            session.close()
            return

    # Create a new booking
    new_booking = BookingSlot(staff_id=requesting_staff.staff_id, slot_date=slot_date, slot_number=slot_number)
    session.add(new_booking)
    
    # Increment booking count
    requesting_staff.booking_count += 1
    
    # Commit the transaction
    session.commit()
    print(f"Booking confirmed for {requesting_staff.name} on {slot_date} for slot {slot_number}.")
    session.close()



def book_slot(staff_id, slot_number, slot_date):
    session = Session()

    # Fetch staff object inside the function to ensure it's updated
    staff = session.get(Staff, staff_id)
    if not staff:
        print("Staff not found.")
        session.close()
        return

    # Check existing booking
    existing_booking = session.query(BookingSlot).filter_by(staff_id=staff.staff_id, slot_date=slot_date, slot_number=slot_number).first()
    if existing_booking:
        print("Slot already booked for this date and time.")
        session.close()
        return

    # Create a new booking
    new_booking = BookingSlot(staff_id=staff.staff_id, slot_date=slot_date, slot_number=slot_number)
    session.add(new_booking)
    
    # Increment booking count and print debug info
    print(f"Before incrementing, {staff.name}'s booking count: {staff.booking_count}")
    staff.booking_count += 1
    print(f"After incrementing, {staff.name}'s booking count: {staff.booking_count}")
    
    # Commit the transaction
    session.commit()
    print(f"Booking confirmed for {staff.name} on {slot_date} for slot {slot_number}.")
    session.close()

def admin_menu():
    while True:
        print("\nAdmin Menu:")
        print("1. Add new staff")
        print("2. Show database")
        print("3. Format (clear) all staff records")
        print("4. Exit to main menu")
        choice = input("Enter your choice (1/2/3/4): ")
        if choice == '1':
            add_staff()
        elif choice == '2':
            show_database()
        elif choice == '3':
            confirm = input("Are you sure you want to clear all staff records? (y/n): ")
            if confirm.lower() == 'y':
                format_staff_data()
            else:
                print("Operation canceled.")
        elif choice == '4':
            break
        else:
            print("Invalid choice. Please enter 1, 2, 3, or 4.")


def main_menu():
    while True:
        print("\nMain Menu:")
        print("1. Request booking")
        print("2. Admin menu (Admin Only)")
        print("3. Exit")
        choice = input("Enter your choice (1/2/3): ")
        if choice == '1':
            request_booking()
        elif choice == '2':
            admin_password = input("Enter admin password: ")
            if admin_password == 'admin123':  # Example hardcoded password for simplicity
                admin_menu()
            else:
                print("Incorrect password. Access denied.")
        elif choice == '3':
            break
        else:
            print("Invalid choice. Please enter 1, 2, or 3.")

if __name__ == '__main__':
    main_menu()
