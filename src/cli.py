import argparse
from tabulate import tabulate
from db import get_conn, healthcheck

ALLOWED_SORT = {"id", "full_name", "hire_date", "salary"}

def make_order_by(sort_field: str) -> str:
    if sort_field not in ALLOWED_SORT:
        sort_field = "id"
    return f" ORDER BY {sort_field} "

def list_employees(args):
    where = []
    params = []

    if args.position:
        where.append("position = %s")
        params.append(args.position)
    if args.min_salary is not None:
        where.append("salary >= %s")
        params.append(args.min_salary)
    if args.max_salary is not None:
        where.append("salary <= %s")
        params.append(args.max_salary)

    sql = "SELECT id, full_name, position, hire_date, salary FROM employees"
    if where:
        sql += " WHERE " + " AND ".join(where)
    sql += make_order_by(args.sort)
    sql += " LIMIT %s"
    params.append(args.limit)

    with get_conn() as conn:
        with conn.cursor() as cur:
            cur.execute(sql, params)
            rows = cur.fetchall()

    headers = ["ID", "Full Name", "Position", "Hire Date", "Salary"]
    print(tabulate(rows, headers=headers, tablefmt="github"))

def tree_employees(_):
    query = """
    WITH RECURSIVE org AS (
      SELECT id, full_name, position, manager_id, 1 AS lvl
      FROM employees
      WHERE manager_id IS NULL
      UNION ALL
      SELECT e.id, e.full_name, e.position, e.manager_id, org.lvl + 1
      FROM employees e
      JOIN org ON e.manager_id = org.id
    )
    SELECT id, full_name, position, lvl
    FROM org
    ORDER BY lvl, id;
    """
    with get_conn() as conn:
        with conn.cursor() as cur:
            cur.execute(query)
            rows = cur.fetchall()

    for row in rows:
        emp_id, full_name, position, lvl = row
        indent = "  " * (lvl - 1)
        print(f"{indent}{full_name} ({position})")

def build_parser():
    parser = argparse.ArgumentParser(prog="employees")
    sub = parser.add_subparsers(dest="cmd", required=True)

    sub.add_parser("init-db")

    seed = sub.add_parser("seed")
    seed.add_argument("--n", type=int, default=50000)

    lst = sub.add_parser("list")
    lst.add_argument("--sort", default="id")
    lst.add_argument("--position")
    lst.add_argument("--min-salary", type=int)
    lst.add_argument("--max-salary", type=int)
    lst.add_argument("--limit", type=int, default=50)

    sub.add_parser("tree")

    return parser

def main():
    parser = build_parser()
    args = parser.parse_args()

    if not healthcheck():
        print("Ошибка подключения к БД. Проверьте настройки.")
        return

    if args.cmd == "init-db":
        from pathlib import Path
        from db import get_conn
        schema_path = Path(__file__).parent / "schema.sql"
        with open(schema_path, "r", encoding="utf-8") as f:
            ddl = f.read()
        with get_conn() as conn:
            with conn.cursor() as cur:
                cur.execute(ddl)
            conn.commit()
        print("Схема БД успешно создана.")

    elif args.cmd == "seed":
        import seed
        seed.seed(n=args.n)

    elif args.cmd == "list":
        list_employees(args)

    elif args.cmd == "tree":
        tree_employees(args)

if __name__ == "__main__":
    main()
