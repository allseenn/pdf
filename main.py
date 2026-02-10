import sys
import zipfile
import os
import tempfile
import shutil
from bs4 import BeautifulSoup

def remove_text_from_html(html_content, text_to_remove):
    """Удаляет указанный текст из HTML-контента"""
    soup = BeautifulSoup(html_content, 'html.parser')
    
    # Ищем текст во всех элементах
    for element in soup.find_all(text=True):
        if text_to_remove in element:
            # Заменяем текст на пустую строку
            new_text = element.replace(text_to_remove, '')
            element.replace_with(new_text)
    
    return str(soup)

def remove_text_from_epub(input_path, output_path, text_to_remove):
    """
    Удаляет указанный текст из EPUB файла.
    EPUB представляет собой ZIP-архив с HTML/XHTML файлами.
    """
    try:
        # Создаем временную директорию для работы
        with tempfile.TemporaryDirectory() as temp_dir:
            # Распаковываем EPUB
            with zipfile.ZipFile(input_path, 'r') as epub_zip:
                epub_zip.extractall(temp_dir)
            
            # Обрабатываем все HTML/XHTML файлы
            processed_files = 0
            
            for root, dirs, files in os.walk(temp_dir):
                for file in files:
                    if file.endswith(('.html', '.xhtml', '.htm')):
                        file_path = os.path.join(root, file)
                        
                        try:
                            with open(file_path, 'r', encoding='utf-8') as f:
                                content = f.read()
                            
                            new_content = remove_text_from_html(content, text_to_remove)
                            
                            with open(file_path, 'w', encoding='utf-8') as f:
                                f.write(new_content)
                            
                            processed_files += 1
                        except Exception as e:
                            print(f"Предупреждение: не удалось обработать {file}: {e}")
            
            # Создаем новый EPUB
            with zipfile.ZipFile(output_path, 'w', zipfile.ZIP_DEFLATED) as new_epub:
                for root, dirs, files in os.walk(temp_dir):
                    for file in files:
                        file_path = os.path.join(root, file)
                        arcname = os.path.relpath(file_path, temp_dir)
                        new_epub.write(file_path, arcname)
            
            print(f"Текст '{text_to_remove}' удален из {processed_files} файлов EPUB.")
            print(f"Результат сохранен в {output_path}")
    
    except Exception as e:
        print(f"Ошибка при обработке EPUB: {e}")
        sys.exit(1)

if __name__ == "__main__":
    if len(sys.argv) < 3:
        print("Использование: python remove_text_epub.py <input.epub> <text_to_remove>")
        sys.exit(1)
    
    input_epub = sys.argv[1]
    text_to_delete = sys.argv[2]
    output_epub = "output_" + input_epub
    
    remove_text_from_epub(input_epub, output_epub, text_to_delete)
