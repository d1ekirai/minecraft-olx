import pymysql

DB_HOST = "mysql4.joinserver.xyz"
DB_USER = "u475091_7uXzWpa84r"
DB_PASS = "mydAIR!4Okm04L!LkBvQRZEG"
DB_NAME = "s475091_minecraft_shop" 

try:
    connection = pymysql.connect(
        host=DB_HOST,
        port=3306,
        user=DB_USER,
        password=DB_PASS,
        database=DB_NAME,
        cursorclass=pymysql.cursors.DictCursor
    )

    with connection.cursor() as cursor:
        cursor.execute("DESCRIBE ecs_playerdata;")
        columns = cursor.fetchall()
        print("Columns in ecs_playerdata:")
        for col in columns:
            print(col)

except Exception as e:
    print(f"Error: {e}")
finally:
    if 'connection' in locals() and connection.open:
        connection.close()
