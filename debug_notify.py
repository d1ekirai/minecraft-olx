
import pymysql
import os
import yaml
from mcrcon import MCRcon

DB_HOST = "mysql4.joinserver.xyz"
DB_USER = "u475091_7uXzWpa84r"
DB_PASSWORD = "mydAIR!4Okm04L!LkBvQRZEG"
DB_NAME = "s475091_minecraft_shop"
DB_PORT = 3306

RCON_HOST = "s22.joinserver.xyz"
RCON_PORT = 25575
RCON_PASSWORD = "7771488999"

def normalize_uuid(uuid_str: str) -> str:
    clean = uuid_str.replace("-", "").lower()
    if len(clean) == 32:
        return f"{clean[:8]}-{clean[8:12]}-{clean[12:16]}-{clean[16:20]}-{clean[20:]}"
    return uuid_str

def test_notify():
    print("--- Testing Database ---")
    try:
        connection = pymysql.connect(
            host=DB_HOST, user=DB_USER, password=DB_PASSWORD,
            database=DB_NAME, port=DB_PORT
        )
        print("DB Connected!")
        with connection.cursor() as cursor:
            # Test insert with dummy data
            seller_uuid = "eeb20f89-7606-3833-866d-356de7028d66" # A valid UUID from previous check
            cursor.execute(
                "INSERT INTO notifications (seller_uuid, buyer_name, item_name) VALUES (%s, %s, %s)",
                (seller_uuid, "DebugUser", "DebugItem")
            )
            connection.commit()
        connection.close()
        print("DB Insert Success!")
    except Exception as e:
        print(f"DB Error: {e}")

    print("\n--- Testing RCON ---")
    try:
        with MCRcon(RCON_HOST, RCON_PASSWORD, port=RCON_PORT) as mcr:
            resp = mcr.command("list")
            print(f"RCON Connected! Response: {resp}")
    except Exception as e:
        print(f"RCON Error: {e}")

if __name__ == "__main__":
    test_notify()
