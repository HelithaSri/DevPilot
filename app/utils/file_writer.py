import os

def write_file(base_path: str, file_path: str, content: str):
    full_path = os.path.join(base_path, file_path)

    os.makedirs(os.path.dirname(full_path), exist_ok=True)

    with open(full_path, "w", encoding="utf-8") as f:
        f.write(content)

    print(f"[FILE CREATED] {full_path}")