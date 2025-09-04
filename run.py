#!/usr/bin/env python3
"""
Скрипт запуска BiographyBot с проверками
"""

import sys
import os

def check_requirements():
    """Проверка установленных зависимостей"""
    required_packages = [
        'telegram', 'openai', 'requests', 
        'beautifulsoup4', 'wikipedia', 'python-dotenv'
    ]
    
    missing_packages = []
    
    for package in required_packages:
        try:
            __import__(package.replace('-', '_'))
        except ImportError:
            missing_packages.append(package)
    
    if missing_packages:
        print("❌ Отсутствуют необходимые пакеты:")
        for package in missing_packages:
            print(f"   - {package}")
        print("\nУстановите их командой:")
        print("pip install -r requirements.txt")
        return False
    
    return True

def check_env_file():
    """Проверка файла переменных окружения"""
    if not os.path.exists('.env'):
        print("⚠️ Файл .env не найден!")
        print("Создайте файл .env на основе .env.example")
        print("Или установите переменные окружения вручную:")
        print("- TELEGRAM_BOT_TOKEN")
        print("- OPENAI_API_KEY")
        return False
    return True

def main():
    """Основная функция запуска"""
    print("🚀 Запуск BiographyBot...")
    
    # Проверки
    if not check_requirements():
        sys.exit(1)
    
    if not check_env_file():
        print("Продолжить без .env файла? (y/N): ", end="")
        if input().lower() != 'y':
            sys.exit(1)
    
    # Попытка запуска бота
    try:
        from bot import main as bot_main
        print("✅ Все проверки пройдены. Запуск бота...")
        bot_main()
    except KeyboardInterrupt:
        print("\n👋 Бот остановлен пользователем")
    except Exception as e:
        print(f"❌ Ошибка запуска: {e}")
        print("\nПроверьте:")
        print("1. Правильность токенов в .env")
        print("2. Интернет-соединение")
        print("3. Логи выше для деталей ошибки")
        sys.exit(1)

if __name__ == "__main__":
    main()
