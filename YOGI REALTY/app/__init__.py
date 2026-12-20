
from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager
from flask_wtf.csrf import CSRFProtect
from config import Config

db = SQLAlchemy()
login_manager = LoginManager()
csrf = CSRFProtect()


def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)

    db.init_app(app)
    login_manager.init_app(app)
    csrf.init_app(app)

    login_manager.login_view = "admin.login"
    login_manager.login_message = "Please log in to access the admin panel."
    login_manager.login_message_category = "warning"

    from app.main import main_bp
    from app.admin import admin_bp

    app.register_blueprint(main_bp)
    app.register_blueprint(admin_bp, url_prefix="/admin")

    with app.app_context():
        db.create_all()

        from app.models import Service, SiteSetting

        if SiteSetting.query.count() == 0:
            db.session.add(SiteSetting(
                business_name="Yogi Realty",
                phone="",
                email="",
                address="Ahmedabad, Gujarat, India"
            ))

        if Service.query.count() == 0:
            defaults = [
                ("RERA Registration Support",
                 "Guidance with project registration documentation and filing coordination.",
                 "bi-file-earmark-check"),
                ("RERA Compliance Auditing",
                 "Review of project disclosures, compliance records and filing schedules.",
                 "bi-shield-check"),
                ("Quarterly Compliance",
                 "Support for periodic updates, records and project progress disclosures.",
                 "bi-calendar-check"),
                ("Real Estate Advisory",
                 "Practical assistance for developers, agents and property stakeholders.",
                 "bi-buildings"),
                ("Documentation Support",
                 "Organising property and project documentation for review and submission.",
                 "bi-folder-check"),
                ("Dispute & Representation Support",
                 "Coordination and documentation support for property-related matters.",
                 "bi-people")
            ]

            for name, description, icon in defaults:
                db.session.add(Service(
                    name=name,
                    description=description,
                    icon=icon
                ))

        db.session.commit()

    return app
