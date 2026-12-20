from flask import Blueprint, render_template, request, redirect, url_for, flash, current_app
from app import db
from app.models import Service, Property, Inquiry, SiteSetting

main_bp = Blueprint("main", __name__)

def settings():
    return SiteSetting.query.first()

@main_bp.route("/")
def home():
    services = Service.query.filter_by(is_active=True).order_by(Service.name).limit(3).all()
    properties = Property.query.order_by(Property.created_at.desc()).limit(3).all()
    return render_template("index.html", services=services, properties=properties, settings=settings())

@main_bp.route("/about")
def about():
    return render_template("about.html", settings=settings())

@main_bp.route("/services")
def services():
    items = Service.query.filter_by(is_active=True).order_by(Service.name).all()
    return render_template("services.html", services=items, settings=settings())

@main_bp.route("/properties")
def properties():
    items = Property.query.order_by(Property.created_at.desc()).all()
    return render_template("properties.html", properties=items, settings=settings())

@main_bp.route("/contact", methods=["GET", "POST"])
def contact():
    items = Service.query.filter_by(is_active=True).order_by(Service.name).all()
    if request.method == "POST":
        name = request.form.get("full_name", "").strip()
        phone = request.form.get("phone", "").strip()
        email = request.form.get("email", "").strip()
        message = request.form.get("message", "").strip()
        service_id = request.form.get("service_id") or None
        if not all([name, phone, email, message]):
            flash("Please complete all required fields.", "danger")
        elif len(name) > 120 or len(email) > 160 or len(message) > 5000:
            flash("Please check the length of the information entered.", "danger")
        else:
            selected_service_id = None
            if service_id:
                try:
                    selected_service_id = int(service_id)
                except (TypeError, ValueError):
                    selected_service_id = -1
                if not Service.query.filter_by(id=selected_service_id, is_active=True).first():
                    flash("Please select a valid service.", "danger")
                    return render_template("contact.html", services=items, settings=settings())
            inquiry = Inquiry(full_name=name, phone=phone, email=email,
                              message=message, service_id=selected_service_id)
            try:
                db.session.add(inquiry)
                db.session.commit()
            except Exception:
                db.session.rollback()
                current_app.logger.exception("Unable to save contact enquiry")
                flash("We could not save your enquiry right now. Please try again or contact us directly.", "danger")
            else:
                flash("Thank you. Your consultation request has been submitted.", "success")
                return redirect(url_for("main.contact"))
    return render_template("contact.html", services=items, settings=settings())
