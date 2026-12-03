"""
Medicines CRUD Blueprint.
Manages pharmacy inventory, stock alerts, unit prices (INR), and expiry dates.
"""

from flask import Blueprint, flash, redirect, render_template, request, url_for
from mysql.connector import Error
from db import execute_query, friendly_db_error, query_all, query_one
from validators import parse_date, parse_non_negative_float, parse_non_negative_int

medicines_bp = Blueprint("medicines", __name__)


def _extract_medicine_form(form):
    """Validate and normalize medicine inventory form fields."""
    errors = []
    medicine_name = (form.get("medicine_name") or "").strip()
    category = (form.get("category") or "").strip()
    manufacturer = (form.get("manufacturer") or "").strip()

    if len(medicine_name) < 2:
        errors.append("Medicine name is required.")
    if not category:
        errors.append("Category is required.")
    if not manufacturer:
        errors.append("Manufacturer name is required.")

    unit_price, err = parse_non_negative_float(form.get("unit_price"), label="Unit price", allow_zero=False)
    if err:
        errors.append(err)

    stock_qty, err = parse_non_negative_int(form.get("stock_qty"), label="Stock quantity", allow_zero=True)
    if err:
        errors.append(err)

    expiry_date, err = parse_date(form.get("expiry_date"), label="Expiry date")
    if err:
        errors.append(err)

    return {
        "medicine_name": medicine_name,
        "category": category,
        "manufacturer": manufacturer,
        "unit_price": unit_price if unit_price is not None else form.get("unit_price"),
        "stock_qty": stock_qty if stock_qty is not None else form.get("stock_qty"),
        "expiry_date": expiry_date.isoformat() if expiry_date else (form.get("expiry_date") or ""),
    }, errors


@medicines_bp.route("/")
def list_medicines():
    """List medicines with search by name/manufacturer, category filter, and low-stock filter."""
    q = (request.args.get("q") or "").strip()
    category = (request.args.get("category") or "").strip()
    stock_filter = (request.args.get("stock") or "").strip()

    sql = "SELECT * FROM medicine WHERE 1=1"
    params = []

    if q:
        sql += " AND (medicine_name LIKE %s OR manufacturer LIKE %s)"
        params.extend([f"%{q}%", f"%{q}%"])
    if category:
        sql += " AND category = %s"
        params.append(category)
    if stock_filter == "low":
        sql += " AND stock_qty < 150"

    sql += " ORDER BY medicine_name ASC"
    medicines = query_all(sql, tuple(params))
    categories = [r["category"] for r in query_all("SELECT DISTINCT category FROM medicine ORDER BY category")]

    return render_template(
        "medicines/list.html",
        medicines=medicines,
        categories=categories,
        q=q,
        category=category,
        stock_filter=stock_filter,
    )


@medicines_bp.route("/add", methods=["GET", "POST"])
def add_medicine():
    """Add a new medicine to pharmacy inventory."""
    if request.method == "POST":
        data, errors = _extract_medicine_form(request.form)
        if errors:
            for msg in errors:
                flash(msg, "danger")
            return render_template("medicines/form.html", mode="add", med=data)

        try:
            execute_query(
                """
                INSERT INTO medicine (medicine_name, category, manufacturer, unit_price, stock_qty, expiry_date)
                VALUES (%s, %s, %s, %s, %s, %s)
                """,
                (
                    data["medicine_name"],
                    data["category"],
                    data["manufacturer"],
                    data["unit_price"],
                    data["stock_qty"],
                    data["expiry_date"],
                ),
            )
            flash(f"Medicine '{data['medicine_name']}' added to inventory.", "success")
            return redirect(url_for("medicines.list_medicines"))
        except Error as err:
            flash(friendly_db_error(err), "danger")
            return render_template("medicines/form.html", mode="add", med=data)

    return render_template("medicines/form.html", mode="add", med={"stock_qty": 100})


@medicines_bp.route("/<int:medicine_id>/edit", methods=["GET", "POST"])
def edit_medicine(medicine_id):
    """Edit an existing medicine's details or stock."""
    existing = query_one("SELECT * FROM medicine WHERE medicine_id = %s", (medicine_id,))
    if not existing:
        flash("Medicine not found.", "warning")
        return redirect(url_for("medicines.list_medicines"))

    if request.method == "POST":
        data, errors = _extract_medicine_form(request.form)
        data["medicine_id"] = medicine_id
        if errors:
            for msg in errors:
                flash(msg, "danger")
            return render_template("medicines/form.html", mode="edit", med=data)

        try:
            execute_query(
                """
                UPDATE medicine
                SET medicine_name = %s, category = %s, manufacturer = %s,
                    unit_price = %s, stock_qty = %s, expiry_date = %s
                WHERE medicine_id = %s
                """,
                (
                    data["medicine_name"],
                    data["category"],
                    data["manufacturer"],
                    data["unit_price"],
                    data["stock_qty"],
                    data["expiry_date"],
                    medicine_id,
                ),
            )
            flash("Medicine updated successfully.", "success")
            return redirect(url_for("medicines.list_medicines"))
        except Error as err:
            flash(friendly_db_error(err), "danger")
            return render_template("medicines/form.html", mode="edit", med=data)

    if existing.get("expiry_date"):
        existing["expiry_date"] = existing["expiry_date"].isoformat()
    return render_template("medicines/form.html", mode="edit", med=existing)


@medicines_bp.route("/<int:medicine_id>/delete", methods=["POST"])
def delete_medicine(medicine_id):
    """Delete a medicine (gracefully fails if referenced in prescriptions)."""
    try:
        affected = execute_query("DELETE FROM medicine WHERE medicine_id = %s", (medicine_id,))
        flash("Medicine removed." if affected else "Medicine not found.", "success" if affected else "warning")
    except Error as err:
        flash(friendly_db_error(err), "danger")
    return redirect(url_for("medicines.list_medicines"))
