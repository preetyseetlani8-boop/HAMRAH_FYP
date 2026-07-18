from app.database import SessionLocal
from app.models import User, Vehicle

db = SessionLocal()

print("=== USERS ===")
for u in db.query(User).order_by(User.id).all():
    print(f"  ID={u.id}: {u.first_name} {u.last_name} | driver={u.is_driver} passenger={u.is_passenger}")

print()
print("=== VEHICLES ===")
vehicles = db.query(Vehicle).order_by(Vehicle.id).all()
if vehicles:
    for v in vehicles:
        print(f"  ID={v.id}: user_id={v.user_id} | {v.mode_of_transport} | {v.vehicle_number}")
else:
    print("  (empty)")

db.close()
