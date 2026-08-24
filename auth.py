import json
import os
import hashlib


USERS_FILE = "users.json"


def hash_password(password):
    return hashlib.sha256(
        password.encode("utf-8")
    ).hexdigest()


def load_users():

    if not os.path.exists(USERS_FILE):
        return {"users": []}

    try:
        with open(
            USERS_FILE,
            "r",
            encoding="utf-8"
        ) as file:

            return json.load(file)

    except Exception:
        return {"users": []}


def save_users(data):

    with open(
        USERS_FILE,
        "w",
        encoding="utf-8"
    ) as file:

        json.dump(
            data,
            file,
            ensure_ascii=False,
            indent=4
        )


def register_user(
    name,
    email,
    password,
    role
):

    data = load_users()

    email = email.strip().lower()

    for user in data["users"]:

        if user["email"] == email:

            return False, "Email already registered."

    new_user = {
        "name": name.strip(),
        "email": email,
        "password": hash_password(password),
        "role": role
    }

    data["users"].append(new_user)

    save_users(data)

    return True, "Registration successful."


def login_user(
    email,
    password
):

    data = load_users()

    email = email.strip().lower()

    password_hash = hash_password(
        password
    )

    for user in data["users"]:

        if (
            user["email"] == email
            and
            user["password"] == password_hash
        ):

            return True, user

    return False, None