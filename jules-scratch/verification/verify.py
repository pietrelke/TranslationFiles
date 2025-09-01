import subprocess
import time
import mss
import os

def main():
    # Create a dummy hello.py to be loaded
    if not os.path.exists("program_manager"):
        os.makedirs("program_manager")

    with open("program_manager/hello.py", "w") as f:
        f.write("""
import tkinter as tk
root = tk.Tk()
root.title("Hello")
tk.Label(root, text="Hello from the script!").pack()
root.mainloop()
""")

    # Create a dummy programs.json to be loaded
    with open("program_manager/programs.json", "w") as f:
        f.write("""
[
    {
        "name": "Hello Test",
        "path": "program_manager/hello.py"
    }
]
""")

    # Run the application
    process = subprocess.Popen(["python", "program_manager/main.py"])

    # Wait for the window to appear
    time.sleep(3)

    # Take a screenshot
    with mss.mss() as sct:
        sct.shot(output="jules-scratch/verification/verification.png")

    # Terminate the process
    process.terminate()
    process.wait()

if __name__ == "__main__":
    main()
