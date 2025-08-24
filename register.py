from pyrogram import Client
import random
import string

api_id = 24381750
api_hash = "459f00f86700b5e09946318581c700f4"


def generate_password():
    letters = string.ascii_letters
    return ''.join(random.choice(letters) for _ in range(6))

password = generate_password()

while True:
    password = generate_password()
    app = Client(
        f"session{password}",
        api_id=api_id,
        api_hash=api_hash
    )
    app.run()
    app.stop()


