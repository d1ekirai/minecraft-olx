from fastapi import FastAPI
import pymysql
import base64
import re
from fastapi import FastAPI
from fastapi.responses import HTMLResponse # <--- ДОДАЙ ЦЕЙ РЯДОК
import pymysql
# ... інші імпорти залишаються
app = FastAPI(title="Minecraft OLX API")

import json
import os

DB_HOST = "mysql4.joinserver.xyz"
DB_USER = "u475091_7uXzWpa84r"
DB_PASS = "mydAIR!4Okm04L!LkBvQRZEG"
DB_NAME = "s475091_minecraft_shop" 

def get_db_connection():
    return pymysql.connect(
        host=DB_HOST,
        port=3306,
        user=DB_USER,
        password=DB_PASS,
        database=DB_NAME,
        cursorclass=pymysql.cursors.DictCursor
    )

def load_user_cache():
    """Reads usercache.json to map UUIDs to Names"""
    cache_path = "usercache.json"
    if not os.path.exists(cache_path):
        return {}
    try:
        with open(cache_path, "r", encoding="utf-8") as f:
            data = json.load(f)
            # Standard Minecraft usercache is a list of objects
            return {entry["uuid"]: entry["name"] for entry in data}
    except Exception as e:
        print(f"Error loading usercache: {e}")
        return {}

# --- МАГІЧНІ ФУНКЦІЇ ---

def decode_item(base64_string):
    """Витягує назву предмета із зашифрованого рядка Java"""
    try:
        # Декодуємо Base64
        decoded_bytes = base64.b64decode(base64_string)
        # Перетворюємо на текст, ігноруючи технічні символи
        decoded_text = decoded_bytes.decode('latin1', errors='ignore')
        
        # Шукаємо слова великими літерами з підкресленнями (напр. DIAMOND_SWORD)
        # Прибираємо \b, бо в Java серіалізації текст може бути склеєний з іншими байтами
        matches = re.findall(r'[A-Z_]{3,}', decoded_text)
        
        # Ігноруємо системні слова Java/Bukkit
        ignore_list = ['SRG', 'ORG', 'BUKKIT', 'INVENTORY', 'ITEMSTACK', 'META', 'JAVA', 'LANG', 'UNSPECIFIC']
        for match in matches:
            if match not in ignore_list:
                return match # Повертаємо знайдену назву!
                
        return "UNKNOWN_ITEM"
    except:
        return "UNKNOWN_ITEM"

def get_enchantments(base64_string):
    """Витягує список зачарувань з предмета з рівнями"""
    import struct
    
    known_enchants = {
        'DIG_SPEED': 'Efficiency',
        'DURABILITY': 'Unbreaking', 
        'DAMAGE_ALL': 'Sharpness',
        'DAMAGE_ARTHROPODS': 'Bane of Arthropods',
        'DAMAGE_UNDEAD': 'Smite',
        'KNOCKBACK': 'Knockback',
        'FIRE_ASPECT': 'Fire Aspect',
        'LOOT_BONUS_MOBS': 'Looting',
        'SILK_TOUCH': 'Silk Touch',
        'LOOT_BONUS_BLOCKS': 'Fortune',
        'ARROW_DAMAGE': 'Power',
        'ARROW_KNOCKBACK': 'Punch',
        'ARROW_FIRE': 'Flame',
        'ARROW_INFINITE': 'Infinity',
        'LUCK': 'Luck of the Sea',
        'LURE': 'Lure',
        'PROTECTION_ENVIRONMENTAL': 'Protection',
        'PROTECTION_EXPLOSIONS': 'Blast Protection',
        'PROTECTION_FALL': 'Feather Falling',
        'PROTECTION_FIRE': 'Fire Protection',
        'PROTECTION_PROJECTILE': 'Projectile Protection',
        'OXYGEN': 'Respiration',
        'WATER_WORKER': 'Aqua Affinity',
        'THORNS': 'Thorns',
        'DEPTH_STRIDER': 'Depth Strider',
        'FROST_WALKER': 'Frost Walker',
        'BINDING_CURSE': 'Curse of Binding',
        'MENDING': 'Mending',
        'VANISHING_CURSE': 'Curse of Vanishing',
        'SWEEPING_EDGE': 'Sweeping Edge',
        'LOYALTY': 'Loyalty',
        'IMPALING': 'Impaling',
        'RIPTIDE': 'Riptide',
        'CHANNELING': 'Channeling',
        'MULTISHOT': 'Multishot',
        'QUICK_CHARGE': 'Quick Charge',
        'PIERCING': 'Piercing',
        'SOUL_SPEED': 'Soul Speed',
        'SWIFT_SNEAK': 'Swift Sneak'
    }
    
    try:
        decoded_bytes = base64.b64decode(base64_string)
        decoded_text = decoded_bytes.decode('latin1', errors='ignore')
        
        # Знаходимо ВСІ слова
        all_matches = re.findall(r'[A-Z_]{3,}', decoded_text)
        
        # Фільтруємо лише зачарування (зберігаємо порядок)
        enchant_names = []
        for match in all_matches:
            if match in known_enchants and match not in enchant_names:
                enchant_names.append(match)
        
        if not enchant_names:
            return []
        
        # Знаходимо позицію ОСТАННЬОГО зачарування в тексті
        last_enchant = enchant_names[-1]
        last_pos = decoded_text.rfind(last_enchant) + len(last_enchant)
        
        # Після останнього ключа йде values array з Integer об'єктами
        # Шукаємо всі java.lang.Integer значення (патерн: sq\x00~ або q\x00~)
        remaining = decoded_bytes[last_pos:]
        levels = []
        i = 0
        while i < len(remaining) - 4:
            # sq (0x73 0x71) = new object with class reference
            if remaining[i] == 0x73 and remaining[i+1] == 0x71:
                # sq\x00~\x00\xNN = 6 bytes header, then 4 bytes int value
                if i + 10 <= len(remaining):
                    try:
                        val = struct.unpack('>i', remaining[i+6:i+10])[0]
                        if 1 <= val <= 255:
                            levels.append(val)
                    except:
                        pass
                i += 10
            else:
                i += 1
        
        # Збираємо результат: зачарування + рівень (по індексу)
        result = []
        for idx, ench in enumerate(enchant_names):
            level = levels[idx] if idx < len(levels) else 1
            result.append({
                "name": known_enchants[ench],
                "level": level
            })
        
        return result
    except:
        return []

def parse_location(loc_string):
    """Робить з рядка 'W:world,X:23.0,Y:63.0,Z:-15.0' зручний словник"""
    try:
        parts = loc_string.split(',')
        return {
            "world": parts[0].split(':')[1],
            "x": int(float(parts[1].split(':')[1])),
            "y": int(float(parts[2].split(':')[1])),
            "z": int(float(parts[3].split(':')[1]))
        }
    except:
        return loc_string

# --- AUTHENTICATION & SESSIONS ---
from pydantic import BaseModel
import hashlib
import secrets
from typing import Optional

# Simple in-memory session storage (token -> username)
SESSIONS = {}

class UserCreate(BaseModel):
    username: str
    password: str

class UserLogin(BaseModel):
    username: str
    password: str

def hash_password(password: str) -> str:
    """Simple SHA256 hash with fixed salt (for demo purposes)"""
    salt = "minecraft_shop_secret_salt"
    return hashlib.sha256((password + salt).encode()).hexdigest()

@app.post("/api/register")
def register(user: UserCreate):
    try:
        connection = get_db_connection()
        hashed_pw = hash_password(user.password)
        
        with connection.cursor() as cursor:
            # Check if user exists
            cursor.execute("SELECT id FROM web_users WHERE username = %s", (user.username,))
            if cursor.fetchone():
                return {"status": "error", "message": "Username already taken"}
            
            # Create user
            cursor.execute("INSERT INTO web_users (username, password_hash) VALUES (%s, %s)", (user.username, hashed_pw))
            connection.commit()
            
        return {"status": "success", "message": "Account created successfully"}
    except Exception as e:
        return {"status": "error", "message": str(e)}
    finally:
        if 'connection' in locals() and connection.open:
            connection.close()

@app.post("/api/login")
def login(user: UserLogin):
    try:
        connection = get_db_connection()
        hashed_pw = hash_password(user.password)
        
        with connection.cursor() as cursor:
            cursor.execute("SELECT id, username FROM web_users WHERE username = %s AND password_hash = %s", (user.username, hashed_pw))
            db_user = cursor.fetchone()
            
            if db_user:
                # Generate simple token
                token = secrets.token_hex(16)
                SESSIONS[token] = db_user["username"]
                return {"status": "success", "token": token, "username": db_user["username"]}
            else:
                return {"status": "error", "message": "Invalid credentials"}
    except Exception as e:
        return {"status": "error", "message": str(e)}
    finally:
        if 'connection' in locals() and connection.open:
            connection.close()

@app.get("/api/me")
def get_current_user(token: str):
    username = SESSIONS.get(token)
    if not username:
        return {"status": "error", "message": "Invalid token"}
    
    # Optional: Fetch user's shops
    return {"status": "success", "username": username}

@app.post("/api/logout")
def logout(token: str):
    if token in SESSIONS:
        del SESSIONS[token]
    return {"status": "success"}

# --- НАШІ ВЕБ-ШЛЯХИ ---

@app.get("/api/shops")
def get_all_shops():
    try:
        connection = get_db_connection()
        
        # Load local cache
        uuid_map = load_user_cache()
        
        with connection.cursor() as cursor:
            cursor.execute("SELECT location, owner, item, buyPrice, sellPrice FROM ecs_shopdata;")
            raw_shops = cursor.fetchall()
            
            clean_shops = []
            for shop in raw_shops:
                # Збираємо красиву "картку" товару
                clean_shop = {
                    "owner_uuid": shop["owner"],
                    "owner_name": uuid_map.get(shop["owner"], None), # <--- Add name from cache
                    "item_name": decode_item(shop["item"]),
                    "enchants": get_enchantments(shop["item"]), # <--- Add enchantments
                    "buy_price": shop["buyPrice"],
                    "sell_price": shop["sellPrice"],
                    "location": parse_location(shop["location"])
                }
                clean_shops.append(clean_shop)
                
            return {"status": "success", "total_shops": len(clean_shops), "shops": clean_shops}
    except Exception as e:
        return {"status": "error", "message": str(e)}
    finally:
        if 'connection' in locals() and connection.open:
            connection.close()

def normalize_uuid(uuid_str: str) -> str:
    """Нормалізує UUID у формат з дефісами"""
    clean = uuid_str.replace("-", "").lower()
    if len(clean) == 32:
        return f"{clean[:8]}-{clean[8:12]}-{clean[12:16]}-{clean[16:20]}-{clean[20:]}"
    return uuid_str

@app.get("/api/balance/{uuid}")
def get_player_balance(uuid: str):
    """Читає баланс гравця з Essentials userdata"""
    import yaml
    
    # Пробуємо обидва формати UUID
    dashed_uuid = normalize_uuid(uuid)
    
    userdata_path = os.path.join("Essentials", "userdata", f"{dashed_uuid}.yml")
    
    # Якщо не знайшли — шукаємо за cleaned UUID серед усіх файлів
    if not os.path.exists(userdata_path):
        clean_target = uuid.replace("-", "").lower()
        userdata_dir = os.path.join("Essentials", "userdata")
        if os.path.exists(userdata_dir):
            for fname in os.listdir(userdata_dir):
                if fname.endswith(".yml"):
                    file_uuid_clean = fname.replace(".yml", "").replace("-", "").lower()
                    if file_uuid_clean == clean_target:
                        userdata_path = os.path.join(userdata_dir, fname)
                        break
    
    try:
        if os.path.exists(userdata_path):
            with open(userdata_path, "r", encoding="utf-8") as f:
                data = yaml.safe_load(f)
            
            money = data.get("money", "0")
            last_name = data.get("last-account-name", None)
            
            return {
                "status": "success",
                "uuid": dashed_uuid,
                "balance": float(money),
                "last_name": last_name
            }
        else:
            return {"status": "error", "message": "Player not found"}
    except Exception as e:
        return {"status": "error", "message": str(e)}

# --- RCON Config ---
RCON_HOST = "s22.joinserver.xyz"
RCON_PORT = 25575
RCON_PASSWORD = "7771488999"  # Встановити пароль в server.properties -> rcon.password

def send_rcon_command(command: str):
    """Відправляє команду на сервер через RCON"""
    try:
        from mcrcon import MCRcon
        with MCRcon(RCON_HOST, RCON_PASSWORD, port=RCON_PORT) as mcr:
            response = mcr.command(command)
            return response
    except Exception as e:
        print(f"RCON Error: {e}")
        return None

# --- Notification API ---
from pydantic import BaseModel

class NotifyRequest(BaseModel):
    seller_uuid: str
    buyer_name: str
    item_name: str
    item_display_name: str = ""

@app.post("/api/notify")
def send_notification(req: NotifyRequest):
    """Відправляє сповіщення продавцю"""
    try:
        # Нормалізуємо UUID продавця
        seller_uuid = normalize_uuid(req.seller_uuid)
        
        connection = get_db_connection()

        with connection.cursor() as cursor:
            cursor.execute(
                "INSERT INTO notifications (seller_uuid, buyer_name, item_name) VALUES (%s, %s, %s)",
                (seller_uuid, req.buyer_name, req.item_name)
            )
            connection.commit()
        connection.close()

        # Спроба надіслати повідомлення в гру через RCON
        display = req.item_display_name or req.item_name
        seller_name = None
        # Шукаємо ім'я продавця в Essentials
        userdata_path = os.path.join("Essentials", "userdata", f"{seller_uuid}.yml")
        
        # Якщо не знайшли за прямим шляхом, шукаємо перебором (на випадок якщо нормалізація не допомогла)
        if not os.path.exists(userdata_path):
            clean_target = req.seller_uuid.replace("-", "").lower()
            userdata_dir = os.path.join("Essentials", "userdata")
            if os.path.exists(userdata_dir):
                for fname in os.listdir(userdata_dir):
                    if fname.endswith(".yml"):
                        file_uuid_clean = fname.replace(".yml", "").replace("-", "").lower()
                        if file_uuid_clean == clean_target:
                            userdata_path = os.path.join(userdata_dir, fname)
                            break

        if os.path.exists(userdata_path):
            import yaml
            with open(userdata_path, "r", encoding="utf-8") as f:
                data = yaml.safe_load(f)
            seller_name = data.get("last-account-name")
        
        if seller_name and RCON_PASSWORD:
            msg = f"§e[Маркет] §f{req.buyer_name} §aхоче купити §f{display}§a! Перевір свій магазин."
            send_rcon_command(f'tell {seller_name} {msg}')
        
        return {"status": "success", "message": "Сповіщення відправлено!"}
    except Exception as e:
        return {"status": "error", "message": str(e)}

@app.get("/api/notifications/{uuid}")
def get_notifications(uuid: str):
    """Отримати сповіщення для гравця"""
    try:
        target_uuid = normalize_uuid(uuid)
        
        connection = get_db_connection()

        with connection.cursor() as cursor:
            cursor.execute(
                "SELECT id, buyer_name, item_name, created_at, is_read FROM notifications WHERE seller_uuid = %s ORDER BY created_at DESC LIMIT 50",
                (target_uuid,)
            )
            notifs = cursor.fetchall()
            # Convert datetime to string
            for n in notifs:
                n['created_at'] = str(n['created_at'])
        connection.close()
        
        unread = sum(1 for n in notifs if not n['is_read'])
        return {"status": "success", "notifications": notifs, "unread": unread}
    except Exception as e:
        return {"status": "error", "message": str(e)}

@app.post("/api/notifications/read/{uuid}")
def mark_notifications_read(uuid: str):
    """Позначити сповіщення як прочитані"""
    try:
        target_uuid = normalize_uuid(uuid)
        
        connection = get_db_connection()

        with connection.cursor() as cursor:
            cursor.execute("UPDATE notifications SET is_read = 1 WHERE seller_uuid = %s", (target_uuid,))
            connection.commit()
        connection.close()
        return {"status": "success"}
    except Exception as e:
        return {"status": "error", "message": str(e)}

# Заміни стару функцію read_root() на цю:
@app.get("/", response_class=HTMLResponse)
def read_root():
    try:
        with open("index.html", "r", encoding="utf-8") as f:
            return f.read()
    except Exception as e:
        return f"<h1>Помилка</h1><p>Не вдалося знайти файл index.html. Перевір, чи він у тій самій папці!</p>"

@app.get("/profile", response_class=HTMLResponse)
def read_profile():
    try:
        with open("profile.html", "r", encoding="utf-8") as f:
            return f.read()
    except Exception as e:
        return f"<h1>Помилка</h1><p>Не вдалося знайти файл profile.html.</p>"