import os
from decimal import Decimal, InvalidOperation

from flask import Flask, render_template, request, flash, redirect, url_for
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy import URL, text, update
from sqlalchemy.exc import SQLAlchemyError

app = Flask(__name__)

app.config["SECRET_KEY"] = os.getenv(
    "SECRET_KEY",
    "development-secret-key"
)

database_url = URL.create(
    drivername="mysql+pymysql",
    username=os.getenv("DB_USER", "root"),
    password=os.getenv("DB_PASSWORD", ""),
    host=os.getenv("DB_HOST", "127.0.0.1"),
    port=int(os.getenv("DB_PORT", "3306")),
    database=os.getenv("DB_NAME", "employees")
)

app.config["SQLALCHEMY_DATABASE_URI"] = database_url.render_as_string(
    hide_password=False
)
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

db = SQLAlchemy(app)

class Employee(db.Model):
    __tablename__ = "employees"

    id = db.Column(db.BigInteger, primary_key=True, autoincrement=True)
    full_name = db.Column(db.String(255), nullable=False)
    position = db.Column(db.String(100), nullable=False)
    hire_date = db.Column(db.Date, nullable=False)
    salary = db.Column(db.Numeric(10, 2), nullable=False)

    manager_id = db.Column(
        db.BigInteger,
        db.ForeignKey("employees.id"),
        nullable=True
    )

    manager = db.relationship(
        "Employee",
        remote_side=[id],
        backref="subordinates"
    )

@app.route("/")
@app.route("/employees")
def employees():
    try:
        search = request.args.get("search", "").strip()

        allowed_sort_fields = {
            "id": Employee.id,
            "full_name": Employee.full_name,
            "position": Employee.position,
            "hire_date": Employee.hire_date,
            "salary": Employee.salary,
            "manager_id": Employee.manager_id
        }

        sort_field = request.args.get("sort", "id")
        sort_order = request.args.get("order", "asc")

        if sort_field not in allowed_sort_fields:
            sort_field = "id"

        if sort_order not in ("asc", "desc"):
            sort_order = "asc"

        page = request.args.get("page", 1, type=int)
        page = max(page, 1)

        query = Employee.query

        if search:
            query = query.filter(
                Employee.full_name.ilike(f"%{search}%")
            )

        column = allowed_sort_fields[sort_field]

        if sort_order == "desc":
            query = query.order_by(column.desc())
        else:
            query = query.order_by(column.asc())

        pagination = query.paginate(
            page=page,
            per_page=20,
            error_out=False
        )

        all_employees = Employee.query.order_by(Employee.full_name.asc()).all()

        return render_template(
            "employees.html",
            employees=pagination.items,
            all_employees=all_employees,
            pagination=pagination,
            search=search,
            sort_field=sort_field,
            sort_order=sort_order,
        )

    except SQLAlchemyError:
        db.session.rollback()
        flash("Ошибка базы данных при получении списка сотрудников.", "error")
        return render_template(
            "employees.html",
            employees=[],
            pagination=None,
            search="",
            sort_field="id",
            sort_order="asc"
        ), 500

@app.route("/change_manager/<int:employee_id>", methods=["POST"])
def change_manager(employee_id):
    try:
        manager_id = request.form.get("manager_id", "").strip()

        if manager_id == "":
            new_manager_id = None
        else:
            try:
                new_manager_id = int(manager_id)
            except ValueError:
                flash("Некорректный ID начальника.", "error")
                return redirect(url_for("employees"))

        employee = db.session.get(Employee, employee_id)

        if employee is None:
            flash("Сотрудник не найден.", "error")
            return redirect(url_for("employees"))

        if new_manager_id is not None:
            manager = db.session.get(Employee, new_manager_id)
            if manager is None:
                flash("Указанный начальник не найден.", "error")
                return redirect(url_for("employees"))

            if new_manager_id == employee_id:
                flash(
                    "Сотрудник не может быть начальником самому себе.",
                    "error"
                )
                return redirect(url_for("employees"))

            current_manager = manager

            while current_manager is not None:
                if current_manager.id == employee_id:
                    flash(
                        "Нельзя создать циклическую связь начальник-подчинённый.",
                        "error"
                    )
                    return redirect(url_for("employees"))

                current_manager = current_manager.manager

        statement = (
            update(Employee)
            .where(Employee.id == employee_id)
            .values(manager_id=new_manager_id)
        )

        db.session.execute(statement)
        db.session.commit()

        flash("Начальник сотрудника успешно изменён.", "success")
        return redirect(url_for("employees"))

    except SQLAlchemyError:
        db.session.rollback()
        flash("Ошибка базы данных при изменении начальника.", "error")
        return redirect(url_for("employees"))

@app.route("/test-db")
def test_db():
    try:
        db.session.execute(text("SELECT 1"))
        return "Подключение к MySQL успешно!"
    except SQLAlchemyError:
        db.session.rollback()
        return "Не удалось подключиться к базе данных.", 500

if __name__ == "__main__":
    app.run(debug=True)