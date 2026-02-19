import pymysql

# Твої готові дані для підключення
DB_HOST = "mysql4.joinserver.xyz"
DB_USER = "u475091_7uXzWpa84r"
DB_PASS = "mydAIR!4Okm04L!LkBvQRZEG"
# Чиста назва бази для Python
DB_NAME = "s475091_minecraft_shop" 

try:
    # Підключаємося до бази
    connection = pymysql.connect(
        host=DB_HOST,
        port=3306,
        user=DB_USER,
        password=DB_PASS,
        database=DB_NAME,
        cursorclass=pymysql.cursors.DictCursor
    )

    with connection.cursor() as cursor:
        # Робимо запит до таблиці магазинів, беремо лише 1 запис
        cursor.execute("SELECT * FROM ecs_shopdata LIMIT 1;")
        shop = cursor.fetchone()
        
        print("--- Структура даних магазину ---")
        if shop:
            # Виводимо всі колонки та їхні значення
            for column, value in shop.items():
                print(f"Колонка '{column}' містить: {value}")
        else:
            print("Таблиця порожня! Схоже, ти ще не створив жодного магазину в грі.")
            print("Зайди на сервер, постав скриню і створи магазин, а потім запусти скрипт ще раз.")

except Exception as e:
    print(f"Сталася помилка: {e}")
finally:
    if 'connection' in locals() and connection.open:
        connection.close()
        print("\nЗ'єднання закрито.")