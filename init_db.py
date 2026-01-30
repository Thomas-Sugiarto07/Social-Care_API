from app.db.database import SessionLocal, engine, Base
from app.models import User, Role, UserRole, CheckIn, EmergencyContact, Notification, AuditLog, EscalationRule
from app.core.security import get_password_hash

def init_db():
    # Create all tables
    Base.metadata.create_all(bind=engine)
    
    db = SessionLocal()
    
    try:
        # Create default roles
        roles_data = [
            {"name": "USER", "description": "Regular user"},
            {"name": "EMERGENCY_CONTACT", "description": "Emergency contact person"},
            {"name": "ADMIN", "description": "System administrator"}
        ]
        
        for role_data in roles_data:
            existing_role = db.query(Role).filter(Role.name == role_data["name"]).first()
            if not existing_role:
                role = Role(**role_data)
                db.add(role)
        
        # Create default escalation rule
        existing_rule = db.query(EscalationRule).first()
        if not existing_rule:
            rule = EscalationRule(
                name="Default Rule",
                max_delay_hours=6,
                max_missed_days=2,
                is_active=True
            )
            db.add(rule)
        
        # Create admin user
        admin_email = "admin@socialcare.com"
        existing_admin = db.query(User).filter(User.email == admin_email).first()
        if not existing_admin:
            admin = User(
                email=admin_email,
                hashed_password=get_password_hash("admin123"),
                full_name="System Administrator",
                is_active=True,
                is_living_alone=False
            )
            db.add(admin)
            db.commit()
            db.refresh(admin)
            
            # Assign admin role
            admin_role = db.query(Role).filter(Role.name == "ADMIN").first()
            if admin_role:
                user_role = UserRole(user_id=admin.id, role_id=admin_role.id)
                db.add(user_role)
        
        db.commit()
        print("Database initialized successfully!")
        print(f"Admin user created: {admin_email} / admin123")
        
    except Exception as e:
        print(f"Error initializing database: {e}")
        db.rollback()
    finally:
        db.close()

if __name__ == "__main__":
    init_db()