import os
import re

# Папка, где скрипт ищет файлы ('.' — текущая папка)
#folder_path = './Homeworks'
folder_path = './DevOps_Lectures'

# Регулярка ищет ![[имя_файла|размер]] или ![[имя_файла]]
pattern = re.compile(r'!\[\[([^\]|]+?)(?:\|(\d+))?\]\]')

def replace_image(match):
    file_path = match.group(1)
    size = match.group(2)

    # Заменяем пробелы в имени файла на %20
    encoded_path = file_path.replace(' ', '%20')

    # Формируем alt-текст. Если есть размер, добавляем его (для Obsidian)
    if size:
        alt_text = f"Скриншот|{size}"
    else:
        alt_text = "Скриншот"

    # Путь: предполагаем, что картинки лежат в папке Pictures рядом с лекциями
    new_link = f"![{alt_text}](../DevOps_Lectures/Pictures/{encoded_path})"
    return new_link

count_files = 0
count_links = 0

for root, dirs, files in os.walk(folder_path):
    # Пропускаем служебные папки
    if '.obsidian' in root or '.git' in root:
        continue

    for file in files:
        if file.endswith('.md') or file.endswith('.txt'):
            file_path = os.path.join(root, file)

            try:
                # Читаем файл с явным указанием кодировки UTF-8
                with open(file_path, 'r', encoding='utf-8') as f:
                    content = f.read()

                matches = pattern.findall(content)
                if matches:
                    new_content = pattern.sub(replace_image, content)

                    if new_content != content:
                        # Записываем обратно в UTF-8
                        with open(file_path, 'w', encoding='utf-8') as f:
                            f.write(new_content)
                        count_files += 1
                        count_links += len(matches)
                        print(f'Исправлен: {file_path} (изменено {len(matches)} ссылок)')
            except Exception as e:
                print(f"Ошибка при чтении файла {file_path}: {e}")

print(f"\nГотово! Обработано файлов: {count_files}. Исправлено ссылок: {count_links}.")