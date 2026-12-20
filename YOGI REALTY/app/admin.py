
from flask import Blueprint, render_template, request, redirect, url_for, flash, Response
from flask_login import login_user, logout_user, login_required, current_user
from sqlalchemy import or_
from app import db
from app.models import Admin, Inquiry, Property, Service, SiteSetting

admin_bp = Blueprint("admin", __name__)


# ---------------- ADMIN LOGIN ----------------

@admin_bp.route("/login", methods=["GET", "POST"])
def login():

    if current_user.is_authenticated:
        return redirect(url_for("admin.dashboard"))

    if request.method == "POST":

        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")

        user = Admin.query.filter_by(username=username).first()

        if user and user.check_password(password):
            login_user(user)
            return redirect(url_for("admin.dashboard"))

        flash("Invalid username or password.", "danger")

    return render_template("admin/login.html")


# ---------------- ADMIN LOGOUT ----------------

@admin_bp.route("/logout", methods=["POST"])
@login_required
def logout():

    logout_user()

    flash("You have been logged out.", "success")

    return redirect(url_for("admin.login"))


# ---------------- DASHBOARD ----------------

@admin_bp.route("/")
@login_required
def dashboard():

    inquiries = Inquiry.query.order_by(
        Inquiry.created_at.desc()
    ).limit(8).all()

    return render_template(
        "admin/dashboard.html",

        inquiry_count=Inquiry.query.count(),

        new_count=Inquiry.query.filter_by(
            status="New"
        ).count(),

        contacted_count=Inquiry.query.filter_by(
            status="Contacted"
        ).count(),

        closed_count=Inquiry.query.filter_by(
            status="Closed"
        ).count(),

        property_count=Property.query.count(),

        service_count=Service.query.count(),

        inquiries=inquiries
    )


# ---------------- INQUIRY MANAGEMENT ----------------

@admin_bp.route("/inquiries")
@login_required
def inquiries():

    search = request.args.get("search", "").strip()
    status = request.args.get("status", "").strip()

    query = Inquiry.query

    if search:
        term = f"%{search}%"

        query = query.filter(
            or_(
                Inquiry.full_name.ilike(term),
                Inquiry.phone.ilike(term),
                Inquiry.email.ilike(term)
            )
        )

    if status in {"New", "Contacted", "Closed"}:
        query = query.filter_by(status=status)

    items = query.order_by(
        Inquiry.created_at.desc()
    ).all()

    return render_template(
        "admin/inquiries.html",
        inquiries=items,
        search=search,
        selected_status=status
    )


@admin_bp.route(
    "/inquiries/<int:inquiry_id>/status",
    methods=["POST"]
)
@login_required
def inquiry_status(inquiry_id):

    item = db.get_or_404(Inquiry, inquiry_id)

    status = request.form.get("status", "")

    if status in {"New", "Contacted", "Closed"}:

        item.status = status

        db.session.commit()

        flash("Inquiry status updated.", "success")

    else:
        flash("Invalid inquiry status.", "danger")

    return redirect(url_for("admin.inquiries"))


# ---------------- PROPERTY MANAGEMENT ----------------

@admin_bp.route("/properties", methods=["GET", "POST"])
@login_required
def properties():

    if request.method == "POST":

        item = Property(
            title=request.form.get("title", "").strip(),
            location=request.form.get("location", "").strip(),
            property_type=request.form.get("property_type", "").strip(),
            description=request.form.get("description", "").strip(),
            image=request.form.get(
                "image", "images/building-1.jpg"
            ).strip(),
            status=request.form.get("status", "Available")
        )

        if all([
            item.title,
            item.location,
            item.property_type,
            item.description
        ]):

            db.session.add(item)
            db.session.commit()

            flash("Property/project added successfully.", "success")

            return redirect(url_for("admin.properties"))

        flash("Please complete all required fields.", "danger")

    search = request.args.get("search", "").strip()

    query = Property.query

    if search:
        term = f"%{search}%"

        query = query.filter(
            or_(
                Property.title.ilike(term),
                Property.location.ilike(term),
                Property.property_type.ilike(term)
            )
        )

    items = query.order_by(
        Property.created_at.desc()
    ).all()

    return render_template(
        "admin/properties.html",
        properties=items,
        search=search
    )


@admin_bp.route(
    "/properties/<int:property_id>/edit",
    methods=["GET", "POST"]
)
@login_required
def edit_property(property_id):

    item = db.get_or_404(Property, property_id)

    if request.method == "POST":

        item.title = request.form.get("title", "").strip()
        item.location = request.form.get("location", "").strip()
        item.property_type = request.form.get("property_type", "").strip()
        item.description = request.form.get("description", "").strip()
        item.image = request.form.get("image", "").strip()
        item.status = request.form.get("status", "Available")

        if all([
            item.title,
            item.location,
            item.property_type,
            item.description
        ]):

            db.session.commit()

            flash("Property updated successfully.", "success")

            return redirect(url_for("admin.properties"))

        flash("Please complete all required fields.", "danger")

    return render_template(
        "admin/edit_property.html",
        property=item
    )


@admin_bp.route(
    "/properties/<int:property_id>/delete",
    methods=["POST"]
)
@login_required
def delete_property(property_id):

    item = db.get_or_404(Property, property_id)

    db.session.delete(item)
    db.session.commit()

    flash("Property/project deleted.", "success")

    return redirect(url_for("admin.properties"))



# ==========================================
# SERVICES MANAGEMENT
# ==========================================

@admin_bp.route("/services", methods=["GET", "POST"])
@login_required
def services():
    if request.method == "POST":
        name = request.form.get("name", "").strip()
        description = request.form.get("description", "").strip()
        icon = request.form.get("icon", "bi-building").strip()

        if name and description:
            item = Service(
                name=name,
                description=description,
                icon=icon or "bi-building",
                is_active=True
            )
            db.session.add(item)
            db.session.commit()

            flash("Service added successfully.", "success")
            return redirect(url_for("admin.services"))

        flash("Please complete all required fields.", "danger")

    items = Service.query.order_by(Service.created_at.desc()).all()

    return render_template(
        "admin/services.html",
        services=items
    )


@admin_bp.route("/services/<int:service_id>/edit", methods=["GET", "POST"])
@login_required
def edit_service(service_id):
    item = db.get_or_404(Service, service_id)

    if request.method == "POST":
        item.name = request.form.get("name", "").strip()
        item.description = request.form.get("description", "").strip()
        item.icon = request.form.get("icon", "bi-building").strip()
        item.is_active = request.form.get("is_active") == "1"

        if item.name and item.description:
            db.session.commit()
            flash("Service updated successfully.", "success")
            return redirect(url_for("admin.services"))

        flash("Please complete all required fields.", "danger")

    return render_template(
        "admin/edit_service.html",
        service=item
    )


@admin_bp.route("/services/<int:service_id>/delete", methods=["POST"])
@login_required
def delete_service(service_id):
    item = db.get_or_404(Service, service_id)

    if item.inquiries:
        flash(
            "This service is linked to customer enquiries and cannot be deleted. Deactivate it instead.",
            "warning"
        )
        return redirect(url_for("admin.services"))

    db.session.delete(item)
    db.session.commit()

    flash("Service deleted successfully.", "success")
    return redirect(url_for("admin.services"))


# ---------------- SITE SETTINGS ----------------

@admin_bp.route("/settings", methods=["GET", "POST"])
@login_required
def settings():
    item = SiteSetting.query.first()
    if item is None:
        item = SiteSetting()
        db.session.add(item)
        db.session.commit()

    if request.method == "POST":
        business_name = request.form.get("business_name", "").strip()
        phone = request.form.get("phone", "").strip()
        email = request.form.get("email", "").strip()
        address = request.form.get("address", "").strip()
        if not business_name or len(business_name) > 120:
            flash("Please enter a valid business name (maximum 120 characters).", "danger")
        elif len(phone) > 30 or len(email) > 160 or len(address) > 255:
            flash("One or more fields exceed the allowed length.", "danger")
        elif email and ("@" not in email or "." not in email.rsplit("@", 1)[-1]):
            flash("Please enter a valid email address.", "danger")
        else:
            item.business_name = business_name
            item.phone = phone
            item.email = email
            item.address = address
            db.session.commit()
            flash("Website settings saved successfully.", "success")
            return redirect(url_for("admin.settings"))

    return render_template("admin/settings.html", settings=item)


# ---------------- DELETE INQUIRY ----------------

@admin_bp.route("/inquiries/<int:inquiry_id>/delete", methods=["POST"])
@login_required
def delete_inquiry(inquiry_id):
    item = db.get_or_404(Inquiry, inquiry_id)
    db.session.delete(item)
    db.session.commit()
    flash("Enquiry deleted successfully.", "success")
    return redirect(url_for("admin.inquiries"))


# ---------------- EXPORT INQUIRIES ----------------

@admin_bp.route("/inquiries/export")
@login_required
def export_inquiries():
    import csv
    from io import StringIO
    output = StringIO()
    writer = csv.writer(output)
    writer.writerow(["ID", "Name", "Phone", "Email", "Service", "Message", "Status", "Created At"])
    for item in Inquiry.query.order_by(Inquiry.created_at.desc()).all():
        writer.writerow([item.id, item.full_name, item.phone, item.email, item.service.name if item.service else "General", item.message, item.status, item.created_at.isoformat()])
    return Response("\ufeff" + output.getvalue(), mimetype="text/csv", headers={"Content-Disposition": "attachment; filename=yogi-realty-enquiries.csv"})
