from app import create_app, db
from app.models import JournalEntry, User

app = create_app({"SQLALCHEMY_DATABASE_URI": "sqlite:///instance/reflective.db"})

with app.app_context():
    db.drop_all()
    db.create_all()

    alice = User(username="alice", email="alice@example.com", password="secret123")
    bob = User(username="bob", email="bob@example.com", password="secret456")
    db.session.add_all([alice, bob])
    db.session.commit()

    entries = [
        JournalEntry(title="Morning Reflection", content="I felt calm and focused today.", mood="calm", category="reflection", user_id=alice.id),
        JournalEntry(title="Workout Plan", content="A short run and mobility session after work.", mood="energized", category="fitness", user_id=alice.id),
        JournalEntry(title="Ideas", content="I want to structure the week around deep work blocks.", mood="motivated", category="planning", user_id=bob.id),
    ]
    db.session.add_all(entries)
    db.session.commit()

    print("Seeded demo users and journal entries.")
