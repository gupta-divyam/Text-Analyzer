import json
from pathlib import Path

file = Path(__file__).with_name("books.json")


def save(books):
    file.write_text(json.dumps(books, indent=2, ensure_ascii=False), encoding="utf-8")


def show(books):
    if not books:
        print("No books found.")

    for b in books:
        status = "Available"
        if b["borrower"]:
            status = "Borrowed by " + b["borrower"]
        print(f'{b["id"]}. {b["title"]} by {b["author"]} - {status}')


def ask(msg):
    while True:
        x = input(msg).strip()
        if x:
            return x
        print("Please enter a value.")


def add(books):
    b = {
        "id": max((x["id"] for x in books), default=0) + 1,
        "title": ask("Title: "),
        "author": ask("Author: "),
        "borrower": ""
    }

    books.append(b)
    save(books)
    print(f'Added book #{b["id"]}.')


def search(books):
    q = ask("Title or author: ").casefold()
    found = []

    for b in books:
        if q in b["title"].casefold() or q in b["author"].casefold():
            found.append(b)

    show(found)


def loan(books, take):
    bid = input("Book ID: ").strip()

    for b in books:
        if str(b["id"]) != bid:
            continue

        if take:
            if b["borrower"]:
                print("This book is already borrowed.")
                return
            b["borrower"] = ask("Borrower's name: ")
        else:
            if not b["borrower"]:
                print("This book is already available.")
                return
            b["borrower"] = ""

        save(books)
        show([b])
        return

    print("Book ID not found.")


def valid(books):
    if not isinstance(books, list):
        return False

    ids = set()

    for b in books:
        if not isinstance(b, dict):
            return False

        bid = b.get("id")

        if type(bid) is not int or bid < 1 or bid in ids:
            return False

        ids.add(bid)

        for k in ("title", "author", "borrower"):
            if not isinstance(b.get(k), str):
                return False

    return True


def main():
    books = []

    if file.exists():
        books = json.loads(file.read_text(encoding="utf-8"))

        if not valid(books):
            print("Invalid catalog in books.json. Check book fields and IDs.")
            return

    while True:
        print("\nLibrary Book Manager")
        print("1. Add book\n2. List books\n3. Search\n4. Borrow\n5. Return\n6. Exit")

        ch = input("Choose 1-6: ").strip()

        if ch == "1":
            add(books)
        elif ch == "2":
            show(books)
        elif ch == "3":
            search(books)
        elif ch == "4":
            loan(books, True)
        elif ch == "5":
            loan(books, False)
        elif ch == "6":
            break
        else:
            print("Please choose a number from 1 to 6.")


if __name__ == "__main__":
    try:
        main()
    except EOFError:
        print()
    except (json.JSONDecodeError, UnicodeDecodeError):
        print("Invalid JSON in books.json. Check the file before restarting.")
    except OSError as e:
        print("Could not read or save the catalog:", e)
