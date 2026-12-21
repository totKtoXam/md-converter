# MarkItDown Converter

Удобная утилита для Windows с графическим интерфейсом для конвертации различных форматов файлов в Markdown (используя под капотом библиотеку [`markitdown`](https://github.com/microsoft/markitdown) от Microsoft).

## 🚀 Особенности

* **Поддержка множества форматов**: конвертация PDF, Word (`.docx`), Excel (`.xlsx`), PowerPoint (`.pptx`), HTML, аудио и изображений в Markdown.
* **Drag & Drop**: перетащите один или несколько файлов в окно программы для мгновенной конвертации.
* **Контекстное меню Windows**: встроенная кнопка позволяет добавить программу в контекстное меню Windows 10/11 (пункт «Convert to Markdown (MarkItDown)») и конвертировать файлы по правому клику мыши.
* **Гибкое сохранение**:
  * сохранение результата рядом с исходным файлом (по умолчанию);
  * сохранение в выбранную пользователем папку;
  * опция «Спрашивать путь при сохранении» (Save As) для каждого файла.

## 📥 Установка и запуск

У вас есть два пути: использовать готовый `.exe` файл (рекомендуется) или запустить проект из исходного кода.

### Вариант 1: Использование готового `.exe` (Скачать)

Самый простой способ — скачать скомпилированную версию из раздела Releases:
👉 **[Скачать MarkItDownConverter.exe (v1.0.0)](https://github.com/totKtoXam/md-converter/releases/latest)**

Программа портативна и не требует установки Python. Просто скачайте `.exe` файл и запустите его.

> **Внимание**: Иногда Windows Defender может ругаться на файлы, скомпилированные через PyInstaller. Если `.exe` блокируется защитником, нажмите «Подробнее → Выполнить в любом случае» или добавьте папку с программой в исключения антивируса.

### Вариант 2: Запуск из исходников (Python)

1. Убедитесь, что у вас установлена ОС Windows и Python 3.10+.
2. Клонируйте репозиторий:
   ```bash
   git clone https://github.com/totKtoXam/md-converter.git
   cd md-converter
   ```
3. Установите зависимости:
   ```bash
   pip install -r requirements.txt
   ```
4. Запустите приложение:
   ```bash
   python app.py
   ```

## 🛠 Как скомпилировать `.exe` самостоятельно

Если вы хотите собрать `.exe` файл из исходников (например, чтобы поделиться им с коллегами), выполните следующие шаги:

1. Установите PyInstaller:
   ```bash
   pip install pyinstaller
   ```
2. Соберите проект специальной командой (важно исключить лишние тяжелые модули и явно собрать нужные для `markitdown`):
   ```bash
   pyinstaller --noconfirm --clean --onefile --noconsole --name "MarkItDownConverter" --exclude-module matplotlib --exclude-module scipy --exclude-module PyQt5 --exclude-module PyQt6 --exclude-module PySide2 --exclude-module PySide6 --exclude-module IPython --exclude-module jupyter --exclude-module notebook --exclude-module tornado --exclude-module zmq --exclude-module pytest --exclude-module bokeh --exclude-module seaborn --exclude-module plotly --exclude-module sqlite3 --collect-all markitdown --collect-all windnd --collect-all magika --collect-all mammoth --collect-all pydub --collect-all speech_recognition app.py
   ```
3. Готовый файл появится в папке `dist/`.

## ⚙️ Интеграция с контекстным меню

1. Запустите программу.
2. Нажмите кнопку **«Добавить в контекстное меню Windows»**.
3. Теперь при клике правой кнопкой мыши по любому файлу в Проводнике вы увидите пункт **Convert to Markdown (MarkItDown)**.
4. Вы можете удалить интеграцию в любой момент, нажав на ту же кнопку (которая поменяет цвет на красный).

## 📄 Лицензия

Распространяется под лицензией [MIT License](LICENSE).
