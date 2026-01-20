"""
Автоматическое решение проблем с Excel в проекте
"""

import sys
import subprocess
import os
from pathlib import Path

def run_command(cmd):
    """Выполняет команду и возвращает результат"""
    print(f"▶  Выполняю: {cmd}")
    try:
        result = subprocess.run(cmd, shell=True, capture_output=True, text=True)
        if result.returncode == 0:
            print(f"✅ Успешно")
            if result.stdout.strip():
                print(f"   Вывод: {result.stdout.strip()[:100]}...")
            return True
        else:
            print(f"❌ Ошибка: {result.stderr}")
            return False
    except Exception as e:
        print(f"❌ Исключение: {e}")
        return False

def main():
    print("🔧 АВТОМАТИЧЕСКОЕ РЕШЕНИЕ ПРОБЛЕМ С EXCEL")
    print("="*60)
    
    # 1. Проверяем Python
    print("\n1. Проверка Python...")
    python_path = sys.executable
    print(f"   Текущий Python: {python_path}")
    print(f"   Версия: {sys.version}")
    
    # 2. Проверяем и устанавливаем openpyxl
    print("\n2. Проверка openpyxl...")
    try:
        import openpyxl
        print(f"   ✅ openpyxl установлен, версия: {openpyxl.__version__}")
    except ImportError:
        print("   ❌ openpyxl не установлен")
        if run_command(f'"{python_path}" -m pip install openpyxl'):
            print("   ✅ openpyxl установлен")
        else:
            print("   ❌ Не удалось установить openpyxl")
    
    # 3. Проверяем и устанавливаем pandas
    print("\n3. Проверка pandas...")
    try:
        import pandas as pd
        print(f"   ✅ pandas установлен, версия: {pd.__version__}")
    except ImportError:
        print("   ❌ pandas не установлен")
        if run_command(f'"{python_path}" -m pip install pandas'):
            print("   ✅ pandas установлен")
        else:
            print("   ❌ Не удалось установить pandas")
    
    # 4. Создаем виртуальное окружение (если нужно)
    print("\n4. Проверка виртуального окружения...")
    project_dir = Path(__file__).parent
    venv_dir = project_dir / "venv"
    
    if not venv_dir.exists():
        print("   ❌ Виртуальное окружение не найдено")
        choice = input("   Создать виртуальное окружение? (y/n): ")
        if choice.lower() == 'y':
            if run_command(f'"{python_path}" -m venv "{venv_dir}"'):
                print("   ✅ Виртуальное окружение создано")
                print(f"   📁 Папка: {venv_dir}")
                
                # Активационный скрипт
                activate_script = venv_dir / "Scripts" / "activate.ps1"
                if activate_script.exists():
                    print(f"\n   Для активации выполните в PowerShell:")
                    print(f"   {activate_script}")
            else:
                print("   ❌ Не удалось создать виртуальное окружение")
    else:
        print(f"   ✅ Виртуальное окружение найдено: {venv_dir}")
    
    # 5. Инструкция по VSCode
    print("\n5. Инструкция для VSCode:")
    print("   - Нажмите Ctrl+Shift+P")
    print("   - Введите: Python: Select Interpreter")
    print("   - Выберите интерпретатор из папки 'venv'")
    print("   - Перезапустите VSCode (Ctrl+Shift+P → Developer: Reload Window)")
    
    print("\n" + "="*60)
    print("✅ Проверка завершена")
    
    # Тест Excel
    print("\n🧪 Тест работы с Excel...")
    try:
        import pandas as pd
        
        # Простой тест
        test_data = {"Тест": [1, 2, 3], "Результат": ["Успешно", "Работает", "Excel"]}
        df = pd.DataFrame(test_data)
        
        print("   ✅ pandas работает корректно")
        
        # Проверяем openpyxl для Excel
        try:
            df.to_excel("тест_результат.xlsx", index=False)
            print("   ✅ Запись в Excel работает")
            
            # Удаляем тестовый файл
            if os.path.exists("тест_результат.xlsx"):
                os.remove("тест_результат.xlsx")
                
        except Exception as e:
            print(f"   ❌ Ошибка записи в Excel: {e}")
            
    except Exception as e:
        print(f"   ❌ Ошибка тестирования: {e}")
    
    input("\nНажмите Enter для завершения...")

if __name__ == "__main__":
    main()