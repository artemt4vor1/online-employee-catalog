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

# Всего 50 000 сотрудников
LEVEL_COUNTS = [1, 20, 100, 500, 49379]

def get_level_counts(n):
    if n < len(LEVELS):
        raise ValueError("Для пяти уровней иерархии нужно минимум 5 сотрудников.")

    remaining = n - 1
    weights = LEVEL_COUNTS[1:]
    total_weight = sum(weights)

    counts = [1]
    allocated = 0

    for weight in weights[:-1]:
        count = round(remaining * weight / total_weight)
        counts.append(max(1, count))
        allocated += counts[-1]

    counts.append(remaining - allocated)

    if counts[-1] < 1:
        raise ValueError("Недостаточно сотрудников для создания пяти уровней.")

    return counts

def generate_hire_date():
    start = date(2010, 1, 1)
    end = date.today()
    delta_days = (end - start).days

    return start + timedelta(days=random.randint(0, delta_days))

def generate_salary(level_index: int) -> int:
    base_salary = 550_000 - (level_index * 120_000)
    variance = random.randint(-15_000, 15_000)

    return max(30_000, base_salary + variance)

def seed(n=50000):
    if n < 5:
        raise ValueError("Количество сотрудников должно быть не меньше 5.")

    level_counts = get_level_counts(n)
    employees_by_level = [[] for _ in LEVELS]

    print("Начинаем генерацию данных...")

    with get_conn() as conn:
        with conn.cursor() as cur:

            for lvl_idx, count in enumerate(level_counts):
                position = LEVELS[lvl_idx]

                print(
                    f"[Уровень {lvl_idx}] "
                    f"Генерируем {count} сотрудников ({position})..."
                )

                for _ in range(count):
                    emp_name = person.full_name()
                    emp_salary = generate_salary(lvl_idx)
                    emp_hire_date = generate_hire_date()

                    if lvl_idx == 0:
                        manager_id = None
                    else:
                        manager_id = random.choice(
                            employees_by_level[lvl_idx - 1]
                        )

                    cur.execute(
                        """
                        INSERT INTO employees
                        (full_name, position, hire_date, salary, manager_id)
                        VALUES (%s, %s, %s, %s, %s)
                        """,
                        (
                            emp_name,
                            position,
                            emp_hire_date,
                            emp_salary,
                            manager_id
                        )
                    )

                    employees_by_level[lvl_idx].append(cur.lastrowid)

                print(f"[Уровень {lvl_idx}] Готово.")

            conn.commit()

    print(f"Успешно сгенерировано {n} сотрудников.")

if __name__ == "__main__":
    seed()