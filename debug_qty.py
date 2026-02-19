import base64, struct

b64 = "rO0ABXNyABpvcmcuYnVra2l0LnV0aWwuaW8uV3JhcHBlcvJQR+zxEm8FAgABTAADbWFwdAAPTGphdmEvdXRpbC9NYXA7eHBzcgA1Y29tLmdvb2dsZS5jb21tb24uY29sbGVjdC5JbW11dGFibGVNYXAkU2VyaWFsaXplZEZvcm0AAAAAAAAAAAIAAkwABGtleXN0ABJMamF2YS9sYW5nL09iamVjdDtMAAZ2YWx1ZXNxAH4ABHhwdXIAE1tMamF2YS5sYW5nLk9iamVjdDuQzlifEHMpbAIAAHhwAAAABHQAAj09dAABdnQABHR5cGV0AARtZXRhdXEAfgAGAAAABHQAHm9yZy5idWtraXQuaW52ZW50b3J5Lkl0ZW1TdGFja3NyABFqYXZhLmxhbmcuSW50ZWdlchLioKT3gYc4AgABSQAFdmFsdWV4cgAQamF2YS5sYW5nLk51bWJlcoaslR0LlOCLAgAAeHAAAA50dAAPRElBTU9ORF9QSUNLQVhFc3EAfgAAc3EAfgADdXEAfgAGAAAABHEAfgAIdAAJbWV0YS10eXBldAAIZW5jaGFudHN0AAtyZXBhaXItY29zdHVxAH4ABgAAAAR0AAhJdGVtTWV0YXQAClVOU1BFQ0lGSUNzcgA3Y29tLmdvb2dsZS5jb21tb24uY29sbGVjdC5JbW11dGFibGVCaU1hcCRTZXJpYWxpemVkRm9ybQAAAAAAAAAAAgAAeHEAfgADdXEAfgAGAAAAAXQACURJR19TUEVFRHVxAH4ABgAAAAFzcQB+AA4AAAABcQB+ACA="

d = base64.b64decode(b64)
t = d.decode('latin1', errors='ignore')

# The top-level ImmutableMap keys are: ==, v, type, meta
# The values are: org.bukkit.inventory.ItemStack, Integer(amount), DIAMOND_PICKAXE, [meta map]
# Let's verify by looking at the keys and values arrays

# Keys: ["==", "v", "type", "meta"]  
# Values: ["org.bukkit.inventory.ItemStack", Integer(3700?), "DIAMOND_PICKAXE", ...]

# The Integer at position with value 3700 (0x0e74) - let's check what 0x0e74 means
print(f"0x0e74 = {0x0e74}")  # This should be the "v" field value

# Actually wait - 0x0e74 is 3700, but the "v" field in Bukkit ItemStack is the amount (stack count)
# For a pickaxe, the amount should be 1. Let me look more carefully at the first Integer

# Find the first sr (class definition) for Integer
idx = t.find('java.lang.Integer')
print(f"Integer class defined at position: {idx}")

# The Integer's value field comes after class metadata
# Let's look at bytes around where the first Integer value is stored
# From the sr definition, the format is:
# sr\x00\x11java.lang.Integer...I\x00\x05valuexr\x00\x10java.lang.Number...xp[4 bytes = value]
val_idx = t.find('valuexr')
if val_idx != -1:
    # After 'valuexr\x00\x10java.lang.Number...\x00\x00xp', the actual int value follows
    xp_idx = t.find('xp', val_idx + 20)  # find the 'xp' marker after Number class
    if xp_idx != -1:
        val = struct.unpack('>i', d[xp_idx+2:xp_idx+6])[0]
        print(f"First Integer value (after xp at {xp_idx}): {val}")
        print(f"  hex: {d[xp_idx+2:xp_idx+6].hex()}")
        print(f"  This is likely the 'v' (amount) field")
