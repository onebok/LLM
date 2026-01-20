"""
Тестирование работы с Excel
"""

print("Тестирование Excel импорта...")

# 1. Проверяем openpyxl
try:
    import openpyxl
    print(f"✅ openpyxl установлен, версия: {openpyxl.__version__}")
except ImportError as e:
    print(f"❌ Ошибка: {e}")
    print("Установите: pip install openpyxl")

# 2. Проверяем pandas
try:
    import pandas as pd
    print(f"✅ pandas установлен, версия: {pd.__version__}")
except ImportError as e:
    print(f"❌ Ошибка: {e}")
    print("Установите: pip install pandas")

# 3. Тест создания Excel
print("\nТест создания Excel файла...")
try:
    import pandas as pd
    
    # Создаем тестовые данные
    data = {
        'Тест': ['Успешно', 'Работает', 'Excel'],
        'Значение': [1, 2, 3]
    }
    
    df = pd.DataFrame(data)
    
    # Сохраняем в Excel
    df.to_excel('тестовый_файл.xlsx', index=False)
    print("✅ Excel файл создан: тестовый_файл.xlsx")
    
    # Читаем обратно
    df_read = pd.read_excel('тестовый_файл.xlsx')
    print(f"✅ Файл прочитан, строк: {len(df_read)}")
    
    print("\nСодержимое файла:")
    print(df_read)
    
except Exception as e:
    print(f"❌ Ошибка при работе с Excel: {e}")

input("\nНажмите Enter для выхода...")