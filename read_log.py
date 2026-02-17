
import os

def read_log_head(filepath, n_lines=100):
    if not os.path.exists(filepath):
        print(f"File not found: {filepath}")
        return

    try:
        with open(filepath, 'r', encoding='utf-8', errors='ignore') as f:
            for i in range(n_lines):
                line = f.readline()
                if not line:
                    break
                print(line, end="")
    except Exception as e:
        print(f"Error reading file: {e}")

if __name__ == "__main__":
    read_log_head("backend/debug_run.txt")
