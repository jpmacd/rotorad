import secrets, string
from faker import Faker
from os import getenv

fake = Faker()

num_digits = getenv("PASSWORD_DIGITS", 4)


def generate_password():
    return f"{fake.word().capitalize()}{''.join(secrets.choice(string.digits) for _ in range(int(num_digits)))}"
