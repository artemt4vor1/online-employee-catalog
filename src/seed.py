import random
from datetime import date, timedelta
from mimesis import Person, Datetime
from mimesis.locales import Locale
from db import get_conn

person = Person(Locale.RU)
dt = Datetime(Locale.RU)

LEVELS = [
    "CEO",
    "Manager",
    "Team Lead",
    "Senior Developer",
    "Developer"
]

# Всего 50 000 сотрудников
LEVEL_COUNTS = [1, 20, 100, 500, 48779]

def generate_hire_date():
    start = date(2010, 1, 1)
    end = date.today()
    delta_days = (end - start).days
    random_days = random.randint(0, delta_days)
    return start + timedelta(days=random_days)

def generate_salary(level_index: int) -> int:
    base_salary = 550_000 - (level_index * 120_000)
    variance = random.randint(-15_000, 15_000)
    final_salary = max(30_000, base_salary + variance)
    return final_salary

def seed(n=50000):
    employees_by_level = [[] for _ in LEVELS]
    print("Начинаем генерацию данных...")

    with get_conn() as conn:
        with conn.cursor() as cur:
            # Создаём CEO (уровень 0)
            ceo_name = person.full_name()
            ceo_salary = generate_salary(0)
            ceo_date = generate_hire_date()

            cur.execute(
                "INSERT INTO employees (full_name, position, hire_date, salary, manager_id) "
                "VALUES (%s, %s, %s, %s, NULL) RETURNING id;",
                (ceo_name, LEVELS[0], ceo_date, ceo_salary)
            )
            ceo_id = cur.fetchone()[0]
            employees_by_level[0].append(ceo_id)
            print(f"[Уровень 0] Создан CEO: {ceo_name}")

            # Генерируем остальные уровни
            for lvl_idx in range(1, len(LEVELS)):
                count = LEVEL_COUNTS[lvl_idx]
                position = LEVELS[lvl_idx]
                print(f"[Уровень {lvl_idx}] Генерируем {count} сотрудников ({position})...")

                for _ in range(count):
                    emp_name = person.full_name()
                    emp_salary = generate_salary(lvl_idx)
                    emp_hire_date = generate_hire_date()
                    manager_id = random.choice(employees_by_level[lvl_idx - 1])

                    cur.execute(
                        "INSERT INTO employees (full_name, position, hire_date, salary, manager_id) "
                        "VALUES (%s, %s, %s, %s, %s) RETURNING id;",
                        (emp_name, position, emp_hire_date, emp_salary, manager_id)
                    )
                    emp_id = cur.fetchone()[0]
                    employees_by_level[lvl_idx].append(emp_id)

                print(f"[Уровень {lvl_idx}] Готово.")

            conn.commit()

    print(f"✅ Успешно сгенерировано {n} сотрудников с 5 уровнями иерархии!")

if __name__ == "__main__":
    seed()
