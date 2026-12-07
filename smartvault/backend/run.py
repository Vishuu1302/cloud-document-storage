from app import create_app
from app.extensions import db
from app.models import User
app=create_app()
with app.app_context():
    db.create_all()
    import os
    email=os.getenv("ADMIN_EMAIL","")
    password=os.getenv("ADMIN_PASSWORD","")
    if email and password and not User.query.filter_by(email=email).first():
        u=User(name="SmartVault Admin",email=email,role="admin"); u.set_password(password); db.session.add(u); db.session.commit()
if __name__=="__main__": app.run(host="0.0.0.0",port=5000)
