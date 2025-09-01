import tkinter as tk
from tkinter import ttk, filedialog, messagebox
import subprocess
import os
import json

class ProgramManager(tk.Tk):
    def __init__(self):
        super().__init__()

        self.title("Menedżer Programów")
        self.geometry("800x600")

        self.db_file = "program_manager/programs.json"
        self.programs = self.load_programs()

        self.create_widgets()
        self.refresh_program_list()

    def create_widgets(self):
        # Main frame
        main_frame = ttk.Frame(self, padding="10")
        main_frame.pack(fill=tk.BOTH, expand=True)

        # Program list
        self.program_list = tk.Listbox(main_frame)
        self.program_list.pack(pady=10, fill=tk.BOTH, expand=True)
        self.program_list.bind("<Double-1>", self.run_program)

        # Buttons frame
        buttons_frame = ttk.Frame(main_frame)
        buttons_frame.pack(fill=tk.X, pady=5)

        # Add button
        add_button = ttk.Button(buttons_frame, text="Dodaj", command=self.add_program_window)
        add_button.pack(side=tk.LEFT, padx=5)

        # Edit button
        edit_button = ttk.Button(buttons_frame, text="Edytuj", command=self.edit_program_window)
        edit_button.pack(side=tk.LEFT, padx=5)

        # Delete button
        delete_button = ttk.Button(buttons_frame, text="Usuń", command=self.delete_program)
        delete_button.pack(side=tk.LEFT, padx=5)

        # Run button
        run_button = ttk.Button(buttons_frame, text="Uruchom", command=self.run_program)
        run_button.pack(side=tk.RIGHT, padx=5)

    def load_programs(self):
        if os.path.exists(self.db_file):
            try:
                with open(self.db_file, 'r') as f:
                    return json.load(f)
            except json.JSONDecodeError:
                return [] # Return empty list if file is corrupted or empty
        return []

    def save_programs(self):
        with open(self.db_file, 'w') as f:
            json.dump(self.programs, f, indent=4)

    def refresh_program_list(self):
        self.program_list.delete(0, tk.END)
        for program in self.programs:
            self.program_list.insert(tk.END, program["name"])

    def add_program_window(self):
        self.add_window = tk.Toplevel(self)
        self.add_window.title("Dodaj Program")

        frame = ttk.Frame(self.add_window, padding="10")
        frame.pack(fill=tk.BOTH, expand=True)

        ttk.Label(frame, text="Nazwa Programu:").grid(row=0, column=0, sticky=tk.W, pady=2)
        self.name_entry = ttk.Entry(frame, width=40)
        self.name_entry.grid(row=0, column=1, pady=2)

        ttk.Label(frame, text="Ścieżka do pliku .py:").grid(row=1, column=0, sticky=tk.W, pady=2)
        self.path_entry = ttk.Entry(frame, width=40)
        self.path_entry.grid(row=1, column=1, pady=2)

        browse_button = ttk.Button(frame, text="Przeglądaj...", command=self.browse_file)
        browse_button.grid(row=1, column=2, padx=5, pady=2)

        save_button = ttk.Button(frame, text="Zapisz", command=self.save_new_program)
        save_button.grid(row=2, columnspan=3, pady=10)

    def browse_file(self):
        filepath = filedialog.askopenfilename(
            title="Wybierz plik",
            filetypes=(("Pliki Python", "*.py"), ("Wszystkie pliki", "*.*"))
        )
        if filepath:
            self.path_entry.delete(0, tk.END)
            self.path_entry.insert(0, filepath)

            program_name = os.path.splitext(os.path.basename(filepath))[0]
            self.name_entry.delete(0, tk.END)
            self.name_entry.insert(0, program_name)


    def save_new_program(self):
        name = self.name_entry.get()
        path = self.path_entry.get()

        if name and path:
            if os.path.exists(path) and path.endswith('.py'):
                self.programs.append({"name": name, "path": path})
                self.save_programs()
                self.refresh_program_list()
                self.add_window.destroy()
            else:
                messagebox.showerror("Błąd", "Podana ścieżka jest nieprawidłowa lub plik nie jest skryptem Pythona (.py).")
        else:
            messagebox.showerror("Błąd", "Wszystkie pola muszą być wypełnione.")

    def edit_program_window(self):
        selected_index = self.program_list.curselection()
        if not selected_index:
            messagebox.showinfo("Informacja", "Wybierz program do edycji.")
            return

        selected_index = selected_index[0]
        program_to_edit = self.programs[selected_index]

        self.edit_window = tk.Toplevel(self)
        self.edit_window.title("Edytuj Program")

        frame = ttk.Frame(self.edit_window, padding="10")
        frame.pack(fill=tk.BOTH, expand=True)

        ttk.Label(frame, text="Nazwa Programu:").grid(row=0, column=0, sticky=tk.W, pady=2)
        self.edit_name_entry = ttk.Entry(frame, width=40)
        self.edit_name_entry.grid(row=0, column=1, pady=2)
        self.edit_name_entry.insert(0, program_to_edit["name"])

        ttk.Label(frame, text="Ścieżka do pliku .py:").grid(row=1, column=0, sticky=tk.W, pady=2)
        self.edit_path_entry = ttk.Entry(frame, width=40)
        self.edit_path_entry.grid(row=1, column=1, pady=2)
        self.edit_path_entry.insert(0, program_to_edit["path"])

        browse_button = ttk.Button(frame, text="Przeglądaj...", command=self.browse_edit_file)
        browse_button.grid(row=1, column=2, padx=5, pady=2)

        save_button = ttk.Button(frame, text="Zapisz", command=lambda: self.save_edited_program(selected_index))
        save_button.grid(row=2, columnspan=3, pady=10)

    def browse_edit_file(self):
        filepath = filedialog.askopenfilename(
            title="Wybierz plik",
            filetypes=(("Pliki Python", "*.py"), ("Wszystkie pliki", "*.*"))
        )
        if filepath:
            self.edit_path_entry.delete(0, tk.END)
            self.edit_path_entry.insert(0, filepath)

            program_name = os.path.splitext(os.path.basename(filepath))[0]
            self.edit_name_entry.delete(0, tk.END)
            self.edit_name_entry.insert(0, program_name)

    def save_edited_program(self, index):
        name = self.edit_name_entry.get()
        path = self.edit_path_entry.get()

        if name and path:
            if os.path.exists(path) and path.endswith('.py'):
                self.programs[index] = {"name": name, "path": path}
                self.save_programs()
                self.refresh_program_list()
                self.edit_window.destroy()
            else:
                messagebox.showerror("Błąd", "Podana ścieżka jest nieprawidłowa lub plik nie jest skryptem Pythona (.py).")
        else:
            messagebox.showerror("Błąd", "Wszystkie pola muszą być wypełnione.")

    def delete_program(self):
        selected_index = self.program_list.curselection()
        if not selected_index:
            messagebox.showinfo("Informacja", "Wybierz program do usunięcia.")
            return

        if messagebox.askyesno("Potwierdzenie", "Czy na pewno chcesz usunąć wybrany program?"):
            del self.programs[selected_index[0]]
            self.save_programs()
            self.refresh_program_list()

    def run_program(self, event=None):
        selected_index = self.program_list.curselection()
        if not selected_index:
            messagebox.showinfo("Informacja", "Wybierz program do uruchomienia.")
            return

        program_path = self.programs[selected_index[0]]["path"]
        try:
            subprocess.Popen(["python", program_path])
        except Exception as e:
            messagebox.showerror("Błąd", f"Nie udało się uruchomić programu: {e}")


if __name__ == "__main__":
    app = ProgramManager()
    app.mainloop()
