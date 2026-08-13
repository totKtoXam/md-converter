import os
import sys
import threading
import tkinter as tk
from tkinter import ttk, filedialog, messagebox
import windnd
import winreg
from markitdown import MarkItDown

class MarkItDownApp:
    def __init__(self, root):
        self.root = root
        self.root.title("MarkItDown - Drag & Drop Converter")
        self.root.geometry("660x650")
        self.root.minsize(620, 600)
        self.root.configure(bg="#1E1E2E")

        self.markitdown = MarkItDown()
        self.is_converting = False
        self.last_output_dir = None

        self.save_as_var = tk.BooleanVar(value=False)
        self.save_mode_var = tk.StringVar(value="source")
        self.custom_save_dir = ""

        self._build_ui()
        self._setup_drag_and_drop()

        if len(sys.argv) > 1:
            initial_files = [os.path.abspath(f) for f in sys.argv[1:] if os.path.exists(f)]
            if initial_files:
                self.root.after(300, lambda: self.process_files(initial_files))

    def _build_ui(self):
        # Header
        header_frame = tk.Frame(self.root, bg="#1E1E2E")
        header_frame.pack(fill="x", padx=20, pady=(15, 10))

        title_lbl = tk.Label(header_frame, text="MarkItDown Converter", font=("Segoe UI", 18, "bold"), fg="#CDD6F4", bg="#1E1E2E")
        title_lbl.pack(anchor="w")

        subtitle_lbl = tk.Label(header_frame, text="Конвертация любых файлов (PDF, Word, Excel, PPTX, HTML, Audio, Изображения) в Markdown", font=("Segoe UI", 9), fg="#BAC2DE", bg="#1E1E2E")
        subtitle_lbl.pack(anchor="w", pady=(2, 0))

        # Drop Zone Card
        self.drop_frame = tk.Frame(self.root, bg="#2A2A3D", highlightbackground="#89B4FA", highlightthickness=2, bd=0)
        self.drop_frame.pack(fill="x", padx=20, pady=10, ipady=15)

        self.drop_icon = tk.Label(self.drop_frame, text="📄 ➔ 📝", font=("Segoe UI Emoji", 28), fg="#89B4FA", bg="#2A2A3D")
        self.drop_icon.pack(pady=(10, 5))

        self.drop_lbl = tk.Label(self.drop_frame, text="Перетащите файлы сюда", font=("Segoe UI", 13, "bold"), fg="#CDD6F4", bg="#2A2A3D")
        self.drop_lbl.pack()

        self.or_lbl = tk.Label(self.drop_frame, text="или нажмите кнопку ниже", font=("Segoe UI", 9), fg="#A6ADC8", bg="#2A2A3D")
        self.or_lbl.pack(pady=(2, 10))

        self.select_btn = tk.Button(self.drop_frame, text="🔍 Выбрать файлы...", font=("Segoe UI", 10, "bold"), fg="#1E1E2E", bg="#89B4FA", activebackground="#B4BEFE", activeforeground="#1E1E2E", bd=0, padx=16, pady=8, cursor="hand2", command=self._on_select_files)
        self.select_btn.pack(pady=(0, 10))

        # Settings
        settings_frame = tk.Frame(self.root, bg="#1E1E2E")
        settings_frame.pack(fill="x", padx=20, pady=5)

        tk.Checkbutton(
            settings_frame, text="Спрашивать путь при сохранении (Save As)", 
            variable=self.save_as_var, bg="#1E1E2E", fg="#BAC2DE",
            selectcolor="#313244", activebackground="#1E1E2E", activeforeground="#CDD6F4"
        ).pack(anchor="w")

        save_path_frame = tk.Frame(settings_frame, bg="#1E1E2E")
        save_path_frame.pack(fill="x", pady=(8, 0))
        tk.Label(save_path_frame, text="По умолчанию:", bg="#1E1E2E", fg="#BAC2DE").pack(side="left")

        tk.Radiobutton(save_path_frame, text="Рядом с файлом", variable=self.save_mode_var, value="source", bg="#1E1E2E", fg="#CDD6F4", selectcolor="#313244", command=self._on_save_mode_change).pack(side="left", padx=5)
        tk.Radiobutton(save_path_frame, text="Своя папка", variable=self.save_mode_var, value="custom", bg="#1E1E2E", fg="#CDD6F4", selectcolor="#313244", command=self._on_save_mode_change).pack(side="left", padx=5)

        self.custom_folder_btn = tk.Button(save_path_frame, text="Изменить...", font=("Segoe UI", 8), bg="#313244", fg="#CDD6F4", bd=0, padx=8, cursor="hand2", command=self._pick_custom_folder, state="disabled")
        self.custom_folder_btn.pack(side="left", padx=5)

        self.custom_path_lbl = tk.Label(save_path_frame, text="", bg="#1E1E2E", fg="#A6E3A1", font=("Segoe UI", 8))
        self.custom_path_lbl.pack(side="left", padx=5)

        # Context Menu
        ctx_frame = tk.Frame(settings_frame, bg="#1E1E2E")
        ctx_frame.pack(fill="x", pady=(8, 0))
        self.ctx_btn = tk.Button(ctx_frame, text="Добавить в контекстное меню Windows", font=("Segoe UI", 9, "bold"), bg="#89DCEB", fg="#1E1E2E", bd=0, padx=8, pady=4, cursor="hand2", command=self._toggle_context_menu)
        self.ctx_btn.pack(side="left")
        self.has_context_menu = False
        self._check_context_menu()

        # Status & Progress Frame
        status_frame = tk.Frame(self.root, bg="#1E1E2E")
        status_frame.pack(fill="both", expand=True, padx=20, pady=(10, 15))

        self.status_lbl = tk.Label(status_frame, text="Готов к работе", font=("Segoe UI", 10, "bold"), fg="#A6E3A1", bg="#1E1E2E")
        self.status_lbl.pack(anchor="w", pady=(0, 4))

        # Log Text Box
        log_container = tk.Frame(status_frame, bg="#181825", bd=1, relief="solid")
        log_container.pack(fill="both", expand=True)
        self.log_text = tk.Text(log_container, bg="#181825", fg="#CDD6F4", insertbackground="#CDD6F4", font=("Consolas", 9), bd=0, wrap="word", state="disabled")
        self.log_text.pack(side="left", fill="both", expand=True, padx=8, pady=8)
        scrollbar = tk.Scrollbar(log_container, command=self.log_text.yview, bg="#181825")
        scrollbar.pack(side="right", fill="y")
        self.log_text.config(yscrollcommand=scrollbar.set)

        # Footer Actions
        footer = tk.Frame(self.root, bg="#1E1E2E")
        footer.pack(fill="x", padx=20, pady=(0, 15))

        self.open_folder_btn = tk.Button(footer, text="📂 Открыть папку с результатом", font=("Segoe UI", 9, "bold"), fg="#CDD6F4", bg="#313244", activebackground="#45475A", activeforeground="#CDD6F4", bd=0, padx=12, pady=6, cursor="hand2", state="disabled", command=self._on_open_folder)
        self.open_folder_btn.pack(side="right")

    def _on_save_mode_change(self):
        if self.save_mode_var.get() == "custom":
            self.custom_folder_btn.config(state="normal")
            if not self.custom_save_dir:
                self._pick_custom_folder()
        else:
            self.custom_folder_btn.config(state="disabled")

    def _pick_custom_folder(self):
        folder = filedialog.askdirectory(title="Выберите папку для сохранения файлов")
        if folder:
            self.custom_save_dir = folder
            display_path = folder if len(folder) < 30 else folder[:10] + "..." + folder[-15:]
            self.custom_path_lbl.config(text=display_path)
        elif not self.custom_save_dir:
            self.save_mode_var.set("source")
            self.custom_folder_btn.config(state="disabled")

    def _check_context_menu(self):
        try:
            key = winreg.OpenKey(winreg.HKEY_CURRENT_USER, r"Software\Classes\*\shell\MarkItDown")
            winreg.CloseKey(key)
            self.ctx_btn.config(text="Удалить из контекстного меню", bg="#F38BA8", fg="#1E1E2E")
            self.has_context_menu = True
        except FileNotFoundError:
            self.ctx_btn.config(text="Добавить в контекстное меню Windows", bg="#89DCEB", fg="#1E1E2E")
            self.has_context_menu = False

    def _toggle_context_menu(self):
        try:
            if self.has_context_menu:
                winreg.DeleteKey(winreg.HKEY_CURRENT_USER, r"Software\Classes\*\shell\MarkItDown\command")
                winreg.DeleteKey(winreg.HKEY_CURRENT_USER, r"Software\Classes\*\shell\MarkItDown")
                messagebox.showinfo("Успех", "Пункт удален из контекстного меню!")
            else:
                exe_path = os.path.abspath(sys.argv[0])
                if getattr(sys, 'frozen', False):
                    exe_path = sys.executable

                key = winreg.CreateKey(winreg.HKEY_CURRENT_USER, r"Software\Classes\*\shell\MarkItDown")
                winreg.SetValue(key, "", winreg.REG_SZ, "Convert to Markdown (MarkItDown)")
                winreg.SetValueEx(key, "Icon", 0, winreg.REG_SZ, exe_path)
                
                cmd_key = winreg.CreateKey(key, "command")
                winreg.SetValue(cmd_key, "", winreg.REG_SZ, f'"{exe_path}" "%1"')
                
                winreg.CloseKey(cmd_key)
                winreg.CloseKey(key)
                messagebox.showinfo("Успех", "Пункт добавлен в контекстное меню!")
        except Exception as e:
            messagebox.showerror("Ошибка", f"Не удалось изменить реестр:\n{e}")
        
        self._check_context_menu()

    def _setup_drag_and_drop(self):
        try:
            windnd.hook_dropfiles(self.root, func=self._on_windnd_drop)
        except Exception as e:
            self.log(f"Предупреждение Drag-and-Drop: {e}")

    def _on_windnd_drop(self, file_paths):
        decoded_paths = []
        for p in file_paths:
            if isinstance(p, bytes):
                try: p = p.decode('utf-8')
                except UnicodeDecodeError: p = p.decode('mbcs', errors='ignore')
            decoded_paths.append(p)
        self.process_files(decoded_paths)

    def _on_select_files(self):
        if self.is_converting: return
        files = filedialog.askopenfilenames(
            title="Выберите файлы для конвертации в Markdown",
            filetypes=[("Все поддерживаемые файлы", "*.pdf *.docx *.xlsx *.pptx *.html *.htm *.txt *.csv *.json *.xml *.mp3 *.wav *.m4a *.png *.jpg *.jpeg"), ("Все файлы", "*.*")]
        )
        if files: self.process_files(files)

    def log(self, message, fg="#CDD6F4"):
        self.log_text.config(state="normal")
        self.log_text.insert("end", message + "\n")
        self.log_text.see("end")
        self.log_text.config(state="disabled")

    def process_files(self, files):
        if self.is_converting:
            messagebox.showwarning("Внимание", "Процесс конвертации уже запущен!")
            return

        valid_files = [f for f in files if os.path.isfile(f)]
        if not valid_files: return

        file_destinations = {}
        if self.save_as_var.get():
            if len(valid_files) == 1:
                src = valid_files[0]
                base_name, _ = os.path.splitext(os.path.basename(src))
                dest = filedialog.asksaveasfilename(
                    title="Сохранить как...",
                    initialfile=f"{base_name}.md",
                    defaultextension=".md",
                    filetypes=[("Markdown", "*.md"), ("All files", "*.*")]
                )
                if not dest: return
                file_destinations[src] = dest
            else:
                folder = filedialog.askdirectory(title="Выберите папку для сохранения всех конвертированных файлов")
                if not folder: return
                for src in valid_files:
                    base_name, _ = os.path.splitext(os.path.basename(src))
                    file_destinations[src] = os.path.join(folder, f"{base_name}.md")
        else:
            for src in valid_files:
                base_name, _ = os.path.splitext(os.path.basename(src))
                if self.save_mode_var.get() == "custom" and self.custom_save_dir:
                    file_destinations[src] = os.path.join(self.custom_save_dir, f"{base_name}.md")
                else:
                    file_destinations[src] = os.path.join(os.path.dirname(src), f"{base_name}.md")

        self.is_converting = True
        self.select_btn.config(state="disabled")
        self.open_folder_btn.config(state="disabled")
        self.status_lbl.config(text="Обработка файлов...", fg="#89B4FA")

        threading.Thread(target=self._worker_convert, args=(file_destinations,), daemon=True).start()

    def _worker_convert(self, file_destinations):
        total = len(file_destinations)
        success_count = 0

        self.log(f"--- Начало конвертации ({total} файлов) ---")

        for idx, (src_path, out_md_path) in enumerate(file_destinations.items(), start=1):
            file_name = os.path.basename(src_path)
            self.root.after(0, self.status_lbl.config, {"text": f"[{idx}/{total}] Конвертация {file_name}...", "fg": "#F9E2AF"})
            self.root.after(0, self.log, f"[{idx}/{total}] Конвертируем: {file_name}")

            try:
                result = self.markitdown.convert(src_path)
                content = result.text_content if hasattr(result, 'text_content') else str(result)
                
                with open(out_md_path, "w", encoding="utf-8") as f:
                    f.write(content)

                success_count += 1
                self.last_output_dir = os.path.dirname(out_md_path)
                self.root.after(0, self.log, f"   ✓ Готово -> {os.path.basename(out_md_path)}")

            except Exception as e:
                self.root.after(0, self.log, f"   ✗ Ошибка при конвертации {file_name}: {e}")

        self.root.after(0, self._on_conversion_finished, success_count, total)

    def _on_conversion_finished(self, success_count, total):
        self.is_converting = False
        self.select_btn.config(state="normal")
        
        if self.last_output_dir and os.path.exists(self.last_output_dir):
            self.open_folder_btn.config(state="normal")

        if success_count == total:
            msg = f"Успешно обработано {success_count} из {total} файлов!"
            self.status_lbl.config(text=msg, fg="#A6E3A1")
            self.log(f"--- Завершено: {msg} ---\n")
        else:
            msg = f"Обработано {success_count} из {total} файлов."
            self.status_lbl.config(text=msg, fg="#F9E2AF")
            self.log(f"--- Завершено с предупреждениями: {msg} ---\n")

    def _on_open_folder(self):
        if self.last_output_dir and os.path.exists(self.last_output_dir):
            os.startfile(self.last_output_dir)

if __name__ == "__main__":
    root = tk.Tk()
    app = MarkItDownApp(root)
    root.mainloop()
