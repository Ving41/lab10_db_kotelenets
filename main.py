import psycopg2
from faker import Faker
import random
from tabulate import tabulate

# Ініціалізація Faker для української локалізації
fake = Faker('uk_UA')

# Параметри підключення (згідно з твоїм docker-compose.yml)
DB_CONFIG = {
    "dbname": "supply_department",
    "user": "admin",
    "password": "adminpassword",
    "host": "localhost",
    "port": "5432"
}

def run_lab_work():
    try:
        conn = psycopg2.connect(**DB_CONFIG)
        cur = conn.cursor()
        
        print("--- Лабораторна робота №10 ---")
        print("Виконав: Котеленець Микита Олександрович")
        print("Варіант № 4: Відділ поставок\n")

        # 1. Створення таблиць згідно з варіантом 4 [cite: 204, 205, 206, 207]
        cur.execute("""
            DROP TABLE IF EXISTS supplies CASCADE;
            DROP TABLE IF EXISTS materials CASCADE;
            DROP TABLE IF EXISTS suppliers CASCADE;

            CREATE TABLE suppliers (
                supplier_id SERIAL PRIMARY KEY,
                company_name VARCHAR(100) NOT NULL,
                contact_person VARCHAR(100) NOT NULL,
                phone VARCHAR(20) NOT NULL,
                bank_account VARCHAR(50) NOT NULL
            );

            CREATE TABLE materials (
                material_id SERIAL PRIMARY KEY,
                material_name VARCHAR(50) NOT NULL,
                price DECIMAL(10, 2) NOT NULL
            );

            CREATE TABLE supplies (
                supply_id SERIAL PRIMARY KEY,
                supply_date DATE NOT NULL,
                supplier_id INTEGER REFERENCES suppliers(supplier_id),
                material_id INTEGER REFERENCES materials(material_id),
                delivery_days INTEGER CHECK (delivery_days BETWEEN 1 AND 7),
                quantity INTEGER NOT NULL
            );
        """)

        # 2. Заповнення даними [cite: 203]
        # Матеріали: деревина, лак, сталеві деталі [cite: 203]
        materials = [('Деревина', 1250.0), ('Лак', 480.0), ('Сталеві деталі', 920.0)]
        cur.executemany("INSERT INTO materials (material_name, price) VALUES (%s, %s)", materials)

        # 4 постачальника [cite: 203]
        for _ in range(4):
            cur.execute("""
                INSERT INTO suppliers (company_name, contact_person, phone, bank_account) 
                VALUES (%s, %s, %s, %s)""",
                (fake.company(), fake.name(), fake.phone_number(), fake.iban()))

        # 22 поставки [cite: 203]
        for _ in range(22):
            cur.execute("""
                INSERT INTO supplies (supply_date, supplier_id, material_id, delivery_days, quantity) 
                VALUES (%s, %s, %s, %s, %s)""",
                (fake.date_this_year(), random.randint(1, 4), random.randint(1, 3), 
                 random.randint(1, 7), random.randint(5, 150)))

        conn.commit()
        print("[OK] Таблиці створено та заповнено (4 постачальника, 22 поставки).\n")

        # 3. Виконання запитів згідно з завданням [cite: 208, 209, 210, 212, 213]
        
        # Запит 1: Поставки за 3 або менше днів [cite: 209]
        cur.execute("""
            SELECT sp.company_name, m.material_name, s.delivery_days, s.supply_date
            FROM supplies s
            JOIN suppliers sp ON s.supplier_id = sp.supplier_id
            JOIN materials m ON s.material_id = m.material_id
            WHERE s.delivery_days <= 3
            ORDER BY sp.company_name;
        """)
        print("Запит 1: Поставки за 3 або менше днів (сортування за назвою):")
        print(tabulate(cur.fetchall(), headers=['Компанія', 'Матеріал', 'Дні', 'Дата'], tablefmt='psql'))

        # Запит 2: Сума до сплати за кожну поставку [cite: 210]
        cur.execute("""
            SELECT s.supply_id, sp.company_name, (s.quantity * m.price) as total_price
            FROM supplies s
            JOIN suppliers sp ON s.supplier_id = sp.supplier_id
            JOIN materials m ON s.material_id = m.material_id
            LIMIT 10;
        """)
        print("\nЗапит 2: Вартість поставки (обчислювальне поле) - перші 10 записів:")
        print(tabulate(cur.fetchall(), headers=['ID Поставки', 'Постачальник', 'Сума до сплати'], tablefmt='psql'))

        # Запит 3: Загальна кількість кожного матеріалу [cite: 212]
        cur.execute("""
            SELECT m.material_name, SUM(s.quantity) 
            FROM supplies s
            JOIN materials m ON s.material_id = m.material_id
            GROUP BY m.material_name;
        """)
        print("\nЗапит 3: Загальна кількість кожного матеріалу (підсумковий запит):")
        print(tabulate(cur.fetchall(), headers=['Матеріал', 'Загальна кількість'], tablefmt='psql'))

        cur.close()
        conn.close()

    except Exception as e:
        print(f"[ERROR] Помилка: {e}")

if __name__ == "__main__":
    run_lab_work()