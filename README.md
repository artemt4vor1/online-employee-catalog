\# Online Employee Catalog



Веб-приложение для управления каталогом сотрудников компании с пятиуровневой иерархией.



\## Возможности



\- Просмотр списка сотрудников.

\- Поиск сотрудников по ФИО.

\- Сортировка по различным полям.

\- Пагинация списка сотрудников.

\- Изменение непосредственного начальника сотрудника.

\- Проверка подключения к базе данных.

\- Генерация тестовых данных.

\- Просмотр организационной структуры через CLI.

\- Фильтрация сотрудников по должности и зарплате.



\## Технологии



\- Python

\- Flask

\- Flask-SQLAlchemy

\- MySQL 8.0+

\- PyMySQL

\- Mimesis



\## Установка



Клонируйте репозиторий:



```bash

git clone <URL-репозитория>

cd online-employee-catalog

```



Создайте виртуальное окружение:



```bash

python -m venv .venv

```



Активируйте его.



Windows PowerShell:



```powershell

.venv\\Scripts\\Activate.ps1

```



Установите зависимости:



```bash

pip install -r requirements.txt

```



\## Настройка базы данных



Создайте базу данных MySQL с именем `employees`.



Перед запуском приложения задайте переменные окружения.



Windows PowerShell:



```powershell

$env:DB_HOST="127.0.0.1"

$env:DB_PORT="3306"

$env:DB_NAME="employees"

$env:DB_USER="root"

$env:DB_PASSWORD="your_password"

$env:SECRET_KEY="your_secret_key"

```



Вместо `your_password` укажите пароль пользователя MySQL.



\## Инициализация базы данных



```bash

python src/cli.py init-db

```



\## Генерация сотрудников



Для генерации 50 000 сотрудников:



```bash

python src/cli.py seed

```



Для генерации заданного количества:



```bash

python src/cli.py seed --n 1000

```



\## Запуск веб-приложения



```bash

python app.py

```



После запуска приложение доступно по адресу:



http://127.0.0.1:5000



Проверка подключения к базе данных:



http://127.0.0.1:5000/test-db



\## CLI-команды



Просмотр сотрудников:



```bash

python src/cli.py list

```



Сортировка:



```bash

python src/cli.py list --sort salary

```



Фильтрация по должности:



```bash

python src/cli.py list --position Developer

```



Фильтрация по зарплате:



```bash

python src/cli.py list --min-salary 100000 --max-salary 300000

```



Ограничение количества записей:



```bash

python src/cli.py list --limit 20

```



Просмотр организационной структуры:



```bash

python src/cli.py tree

```



Ограничение количества сотрудников в дереве:



```bash

python src/cli.py tree --limit 50

```



\## Структура проекта



```text

online-employee-catalog/

├── src/

│   ├── cli.py

│   ├── db.py

│   ├── schema.sql

│   └── seed.py

├── templates/

│   └── employees.html

├── .gitignore

├── app.py

├── README.md

└── requirements.txt

```

