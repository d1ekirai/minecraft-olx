import pymysql
import base64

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

try:
    conn = get_db_connection()
    with conn.cursor() as cursor:
        # Search for the shop at the specific location from screenshot
        # Location format in DB might be string "W:world,X:17.0,Y:63.0,Z:-26.0" or similar
        cursor.execute("SELECT item, location FROM ecs_shopdata WHERE location LIKE '%X:17.0,Y:63.0,Z:-26.0%'")
        row = cursor.fetchone()
        
        if row:
            print(f"Found item for location {row['location']}")
            print(f"Base64: {row['item']}")
            
            # Try to decode it with current logic
            raw_data = base64.b64decode(row['item'])
            
            import re
            def decode_item(base64_string):
                try:
                    decoded_bytes = base64.b64decode(base64_string)
                    decoded_text = decoded_bytes.decode('latin1', errors='ignore')
                    # print(f"Full text: ... skipping due to encoding errors ...")
                    matches = re.findall(r'[A-Z_]{3,}', decoded_text)
                    print(f"Matches: {matches}")
                    
                    # Search for potential enchantments
                    known_enchants = [
                        'DIG_SPEED', 'DURABILITY', 'DAMAGE_ALL', 'DAMAGE_ARTHROPODS', 'DAMAGE_UNDEAD',
                        'KNOCKBACK', 'FIRE_ASPECT', 'LOOT_BONUS_MOBS', 'SILK_TOUCH', 'LOOT_BONUS_BLOCKS',
                        'ARROW_DAMAGE', 'ARROW_KNOCKBACK', 'ARROW_FIRE', 'ARROW_INFINITE', 'LUCK', 'LURE',
                        'PROTECTION_ENVIRONMENTAL', 'PROTECTION_EXPLOSIONS', 'PROTECTION_FALL', 'PROTECTION_FIRE',
                        'PROTECTION_PROJECTILE', 'OXYGEN', 'WATER_WORKER', 'THORNS', 'DEPTH_STRIDER',
                        'FROST_WALKER', 'BINDING_CURSE', 'MENDING', 'VANISHING_CURSE', 'SWEEPING_EDGE'
                    ]
                    for match in matches:
                        if match in known_enchants:
                            # Find the position of the match
                            pos = decoded_text.find(match)
                            if pos != -1:
                                print(f"Enchantment: {match}")
                                # Look for the integer value
                                # Skip 6 bytes (assumed header for uq/sq ref)
                                start_val = pos + len(match) + 6
                                end_val = start_val + 4
                                if end_val <= len(decoded_bytes):
                                    val_bytes = decoded_bytes[start_val:end_val]
                                    import struct
                                    level = struct.unpack('>I', val_bytes)[0]
                                    print(f"Level extraction (offset+6): {level}")
                                else:
                                    print("Buffer end reached")
                    return "UNKNOWN_ITEM"
                except Exception as e:
                    return f"ERROR: {e}"

            print(f"Decoded Result: {decode_item(row['item'])}")
        else:
            print("Shop not found at coordinates.")
            
            # Fallback: List last 5 shops to find it
            cursor.execute("SELECT item, location FROM ecs_shopdata LIMIT 5")
            for r in cursor.fetchall():
                 print(f"Loc: {r['location']}")

except Exception as e:
    print(e)
finally:
    conn.close()
