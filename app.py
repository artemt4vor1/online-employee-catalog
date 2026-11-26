from flask import Flask, render_template, request
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy import URL, text, update
from sqlalchemy.exc import SQLAlchemyError
from datetime import datetime
from decimal import Decimal, InvalidOperation

app = Flask(__name__)

# Подключение к MySQL
database_url = URL.create(
    drivername="mysql+pymysql",
    username="root",
    password="1234",
    host="127.0.0.1",
    port=3306,
    database="employees"
)

app.config["SQLALCHEMY_DATABASE_URI"] = database_url.render_as_string(
    hide_password=False
)
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

db = SQLAlchemy(app)

# Модель сотрудника
class Employee(db.Model):
    __tablename__ = "employees"

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    full_name = db.Column(db.String(255), nullable=False)
    position = db.Column(db.String(100), nullable=False)
    hire_date = db.Column(db.Date, nullable=False)
    salary = db.Column(db.Numeric(10, 2), nullable=False)

    manager_id = db.Column(
        db.Integer,
        db.ForeignKey("employees.id"),
        nullable=True
    )

    # Связь начальник-подчинённый
    manager = db.relationship(
        "Employee",
        remote_side=[id],
        backref="subordinates"
    )

# Страница со списком сотрудников
@app.route("/")
@app.route("/employees")
def employees():
    try:
        # Поиск по ФИО
        search = request.args.get("search", "").strip()

        # Разрешённые поля для сортировки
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

        # Получение сотрудников
        query = Employee.query

        # Поиск по полному или частичному ФИО
        if search:
            query = query.filter(
                Employee.full_name.ilike(f"%{search}%")
            )

        # Сортировка
        column = allowed_sort_fields[sort_field]

        if sort_order == "desc":
            query = query.order_by(column.desc())
        else:
            query = query.order_by(column.asc())

        all_employees = query.all()

        return render_template(
            "employees.html",
            employees=all_employees,
            search=search,
            sort_field=sort_field,
            sort_order=sort_order
        )

    except SQLAlchemyError:
        db.session.rollback()
        return "Ошибка базы данных при получении списка сотрудников.", 500

# Изменение начальника сотрудника
@app.route("/change_manager/<int:employee_id>", methods=["POST"])
def change_manager(employee_id):
    try:
        # Получаем ID нового начальника
        manager_id = request.form.get("manager_id", "").strip()

        if manager_id == "":
            new_manager_id = None
        else:
            try:
                new_manager_id = int(manager_id)
            except ValueError:
                return "Некорректный ID начальника.", 400

        # Проверяем существование сотрудника
        employee = db.session.get(Employee, employee_id)

        if employee is None:
            return "Сотрудник не найден.", 404

        # Начальник должен существовать
        if new_manager_id is not None:
            manager = db.session.get(Employee, new_manager_id)

            if manager is None:
                return "Указанный начальник не найден.", 404

            if new_manager_id == employee_id:
                return "Сотрудник не может быть начальником самому себе.", 400

            # Проверяем отсутствие циклических связей
            current_manager = manager

            while current_manager is not None:
                if current_manager.id == employee_id:
                    return "Нельзя создать циклическую связь начальник-подчинённый.", 400

                current_manager = current_manager.manager

        # Прямое обновление записи в базе данных
        statement = (
            update(Employee)
            .where(Employee.id == employee_id)
            .values(manager_id=new_manager_id)
        )

        db.session.execute(statement)
        db.session.commit()

        return "Начальник сотрудника успешно изменён. <a href='/employees'>Вернуться к списку</a>"

    except SQLAlchemyError:
        db.session.rollback()
        return "Ошибка базы данных при изменении начальника.", 500

# Проверка подключения к базе данных
@app.route("/test-db")
def test_db():
    try:
        db.session.execute(text("SELECT 1"))
        return "Подключение к MySQL успешно!"
    except SQLAlchemyError:
        db.session.rollback()
        return "Не удалось подключиться к базе данных.", 500

# Запуск приложения
if __name__ == "__main__":
    app.run(debug=True)