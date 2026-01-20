"""
Скрипт для настройки VSCode для проекта
"""

import os
import json
from pathlib import Path

def create_vscode_config():
    """Создает конфигурационные файлы для VSCode"""
    
    project_root = Path(__file__).parent
    vscode_dir = project_root / ".vscode"
    
    # Создаем папку .vscode если её нет
    vscode_dir.mkdir(exist_ok=True)
    print(f"📁 Создана папка: {vscode_dir}")
    
    # 1. Файл settings.json
    settings = {
        "python.defaultInterpreterPath": f"{project_root}\\venv\\Scripts\\python.exe",
        "python.terminal.activateEnvironment": True,
        "python.terminal.executeInFileDir": True,
        "python.analysis.typeCheckingMode": "basic",
        "python.analysis.autoImportCompletions": True,
        "python.analysis.extraPaths": [
            f"{project_root}\\venv\\Lib\\site-packages"
        ],
        "python.analysis.diagnosticSeverityOverrides": {
            "reportMissingModuleSource": "none"
        },
        "[python]": {
            "editor.formatOnSave": True,
            "editor.defaultFormatter": "ms-python.black-formatter",
            "editor.codeActionsOnSave": {
                "source.organizeImports": "explicit"
            }
        },
        "files.autoSave": "afterDelay",
        "files.encoding": "utf8"
    }
    
    settings_file = vscode_dir / "settings.json"
    with open(settings_file, 'w', encoding='utf-8') as f:
        json.dump(settings, f, indent=4, ensure_ascii=False)
    
    print(f"✅ Создан: {settings_file}")
    
    # 2. Файл extensions.json
    extensions = {
        "recommendations": [
            "ms-python.python",
            "ms-python.vscode-pylance",
            "ms-python.black-formatter",
            "ms-toolsai.jupyter",
            "grapecity.gc-excelviewer"
        ]
    }
    
    extensions_file = vscode_dir / "extensions.json"
    with open(extensions_file, 'w', encoding='utf-8') as f:
        json.dump(extensions, f, indent=4, ensure_ascii=False)
    
    print(f"✅ Создан: {extensions_file}")
    
    # 3. Файл launch.json
    launch_config = {
        "version": "0.2.0",
        "configurations": [
            {
                "name": "Python: Текущий файл",
                "type": "python",
                "request": "launch",
                "program": "${file}",
                "console": "integratedTerminal"
            },
            {
                "name": "Python: Запуск бота",
                "type": "python",
                "request": "launch",
                "program": "${workspaceFolder}/bot.py",
                "console": "integratedTerminal"
            },
            {
                "name": "Python: Запуск main",
                "type": "python",
                "request": "launch",
                "program": "${workspaceFolder}/main.py",
                "console": "integratedTerminal"
            }
        ]
    }
    
    launch_file = vscode_dir / "launch.json"
    with open(launch_file, 'w', encoding='utf-8') as f:
        json.dump(launch_config, f, indent=4, ensure_ascii=False)
    
    print(f"✅ Создан: {launch_file}")
    
    print("\n" + "="*60)
    print("🎉 Конфигурация VSCode создана успешно!")
    print("="*60)
    print("\n📋 Что было создано:")
    print("1. .vscode/settings.json - основные настройки")
    print("2. .vscode/extensions.json - рекомендуемые расширения")
    print("3. .vscode/launch.json - настройки отладки")
    
    print("\n⚙️  Дальнейшие действия:")
    print("1. Перезапустите VSCode (Ctrl+Shift+P → 'Reload Window')")
    print("2. Установите рекомендуемые расширения")
    print("3. Выберите интерпретатор Python (Ctrl+Shift+P → 'Select Interpreter')")
    
    return True

if __name__ == "__main__":
    print("🔧 Настройка конфигурации VSCode для проекта")
    print("="*60)
    
    # Проверяем наличие виртуального окружения
    venv_path = Path(__file__).parent / "venv"
    if not venv_path.exists():
        print("⚠️  Внимание: виртуальное окружение не найдено!")
        print("   Создайте его: python -m venv venv")
        print("   Активируйте: .\\venv\\Scripts\\Activate")
        print("   Установите зависимости: pip install -r requirements.txt")
    
    create_vscode_config()
    
    input("\nНажмите Enter для завершения...")
    