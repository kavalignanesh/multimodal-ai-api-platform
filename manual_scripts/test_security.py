
from app.services.security import (
    hash_password,
    verify_password,
    create_access_token,
    decode_access_token
)

# Test password hashing
password = "TestPassword123"

hashed = hash_password(password)

print("Password hashing:", hashed != password)

# Test password verification
print(
    "Password verification:",
    verify_password(password, hashed)
)

# Test JWT generation
token = create_access_token({
    "sub": "testuser"
})

print("JWT generated:", bool(token))

# Test JWT decoding
decoded = decode_access_token(token)

print("JWT subject:", decoded["sub"])

print("\nAll security tests completed!")
