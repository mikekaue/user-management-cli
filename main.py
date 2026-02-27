import json
import os
from datetime import datetime


DATA_PATH = os.path.join("data", "users.json")


def show_menu() -> None:
    print("=" * 30)
    print("User Management CLI")
    print("=" * 30)
    print("1. Create user")
    print("2. List users")
    print("3. Find user")
    print("4. Update user")
    print("5. Delete user")
    print("0. Exit")
    print("-" * 30)


def load_users() -> list[dict]:
    # Ensure folder exists
    os.makedirs(os.path.dirname(DATA_PATH), exist_ok=True)

    if not os.path.exists(DATA_PATH):
        # Create empty file
        with open(DATA_PATH, "w", encoding="utf-8") as f:
            json.dump([], f, ensure_ascii=False, indent=2)
        return []

    try:
        with open(DATA_PATH, "r", encoding="utf-8") as f:
            data = json.load(f)
            return data if isinstance(data, list) else []
    except (json.JSONDecodeError, OSError):
        return []


def save_users(users: list[dict]) -> None:
    os.makedirs(os.path.dirname(DATA_PATH), exist_ok=True)
    with open(DATA_PATH, "w", encoding="utf-8") as f:
        json.dump(users, f, ensure_ascii=False, indent=2)


def get_next_id(users: list[dict]) -> int:
    if not users:
        return 1
    return max(u.get("id", 0) for u in users) + 1


def find_user_by_id(users: list[dict], user_id: int) -> dict | None:
    for user in users:
        if user.get("id") == user_id:
            return user
    return None


def email_exists(users: list[dict], email: str, ignore_user_id: int | None = None) -> bool:
    email_lower = email.strip().lower()
    for u in users:
        if ignore_user_id is not None and u.get("id") == ignore_user_id:
            continue
        if str(u.get("email", "")).strip().lower() == email_lower:
            return True
    return False


def prompt_int(prompt: str, allow_empty: bool = False) -> int | None:
    while True:
        value = input(prompt).strip()
        if allow_empty and value == "":
            return None
        try:
            return int(value)
        except ValueError:
            print("Please enter a valid number.")


def print_user(user: dict) -> None:
    age = user.get("age")
    age_text = str(age) if age is not None else "-"
    print(f"ID: {user.get('id')} | Name: {user.get('name')} | Email: {user.get('email')} | Age: {age_text}")


def main() -> None:
    users = load_users()
    next_id = get_next_id(users)

    while True:
        show_menu()
        option = input("Select an option: ").strip()

        if option == "0":
            print("Goodbye!")
            break

        elif option == "1":  # Create user
            name = input("Enter user name: ").strip()
            email = input("Enter user email: ").strip()

            if not name:
                print("Name cannot be empty.")
                continue
            if not email or "@" not in email:
                print("Please enter a valid email.")
                continue
            if email_exists(users, email):
                print("Email already exists.")
                continue

            age = prompt_int("Enter user age (optional, press Enter to skip): ", allow_empty=True)

            user = {
                "id": next_id,
                "name": name,
                "email": email,
                "age": age,
                "created_at": datetime.utcnow().isoformat(timespec="seconds") + "Z",
            }
            users.append(user)
            next_id += 1
            save_users(users)
            print("User created successfully!")

        elif option == "2":  # List users
            if not users:
                print("No users found.")
            else:
                print("Users:")
                for user in users:
                    print_user(user)

        elif option == "3":  # Find user
            user_id = prompt_int("Enter user ID: ")
            found = find_user_by_id(users, user_id)
            if found:
                print("User found:")
                print_user(found)
            else:
                print("User not found.")

        elif option == "4":  # Update user
            user_id = prompt_int("Enter user ID to update: ")
            found = find_user_by_id(users, user_id)

            if not found:
                print("User not found.")
                continue

            print("Current data:")
            print_user(found)

            new_name = input(f"Enter new name (leave empty to keep '{found['name']}'): ").strip()
            new_email = input(f"Enter new email (leave empty to keep '{found['email']}'): ").strip()
            new_age_raw = input(
                f"Enter new age (leave empty to keep '{found.get('age') if found.get('age') is not None else '-'}'): "
            ).strip()

            if new_name:
                found["name"] = new_name

            if new_email:
                if "@" not in new_email:
                    print("Invalid email. Update cancelled.")
                    continue
                if email_exists(users, new_email, ignore_user_id=found["id"]):
                    print("Email already exists. Update cancelled.")
                    continue
                found["email"] = new_email

            if new_age_raw != "":
                try:
                    found["age"] = int(new_age_raw)
                except ValueError:
                    print("Invalid age. Update cancelled.")
                    continue

            save_users(users)
            print("User updated successfully!")

        elif option == "5":  # Delete user
            user_id = prompt_int("Enter user ID to delete: ")
            found = find_user_by_id(users, user_id)

            if not found:
                print("User not found.")
                continue

            print("User to delete:")
            print_user(found)

            confirm = input("Type 'yes' to confirm deletion: ").strip().lower()
            if confirm == "yes":
                users = [u for u in users if u.get("id") != user_id]
                save_users(users)
                print("User deleted successfully!")
            else:
                print("Deletion cancelled.")

        else:
            print("Invalid option. Please try again.")


if __name__ == "__main__":
    main()