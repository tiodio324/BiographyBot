#!/usr/bin/env python3
"""
Тестовый скрипт для проверки работы компонентов BiographyBot
"""

import asyncio
import sys
from info_collector import InfoCollector
from ai_analyzer import AIAnalyzer

async def test_info_collector():
    """Тест сбора информации"""
    print("🔍 Тестирование InfoCollector...")
    
    test_names = ["Альберт Эйнштейн", "Steve Jobs", "Лев Толстой"]
    
    async with InfoCollector() as collector:
        for name in test_names:
            print(f"\n--- Поиск информации о: {name} ---")
            try:
                info = await collector.extract_biographical_data(name)
                if info:
                    for source, data in info.items():
                        if isinstance(data, dict):
                            print(f"✅ {source}: найдено {len(data.get('content', ''))} символов")
                        else:
                            print(f"❌ {source}: {data}")
                else:
                    print("❌ Информация не найдена")
            except Exception as e:
                print(f"❌ Ошибка: {e}")

def test_ai_analyzer():
    """Тест ИИ анализатора"""
    print("\n🧠 Тестирование AIAnalyzer...")
    
    try:
        analyzer = AIAnalyzer()
        
        # Тестовые данные
        test_info = {
            "wikipedia": {
                "content": "Альберт Эйнштейн (14 марта 1879 — 18 апреля 1955) — физик-теоретик, один из основателей современной теоретической физики, лауреат Нобелевской премии по физике 1921 года.",
                "url": "https://ru.wikipedia.org/wiki/Эйнштейн,_Альберт"
            }
        }
        
        # Создаем промпт
        prompt = analyzer.create_biography_prompt("Альберт Эйнштейн", test_info)
        print("✅ Промпт создан успешно")
        print(f"Длина промпта: {len(prompt)} символов")
        
        # Тест форматирования
        test_bio = """1. ОСНОВНАЯ ИНФОРМАЦИЯ:
- Полное имя: Альберт Эйнштейн
- Даты жизни: 14.03.1879 - 18.04.1955

2. КРАТКАЯ БИОГРАФИЯ ДЕЯТЕЛЬНОСТИ:
- Физик-теоретик"""
        
        formatted = analyzer.format_biography(test_bio)
        print("✅ Форматирование работает")
        print("Пример форматированного текста:")
        print(formatted[:200] + "...")
        
    except Exception as e:
        print(f"❌ Ошибка в AIAnalyzer: {e}")

async def test_full_pipeline():
    """Тест полного цикла работы"""
    print("\n🚀 Тестирование полного цикла...")
    
    test_name = "Мария Кюри"
    
    try:
        # Сбор информации
        async with InfoCollector() as collector:
            info = await collector.extract_biographical_data(test_name)
        
        if not info:
            print("❌ Не удалось собрать информацию")
            return
        
        print(f"✅ Информация собрана из {len(info)} источников")
        
        # Анализ ИИ
        analyzer = AIAnalyzer()
        biography = await analyzer.analyze_person(test_name, info)
        
        print("✅ Биография создана")
        print(f"Длина биографии: {len(biography)} символов")
        print("\n--- Пример биографии ---")
        print(biography[:500] + "..." if len(biography) > 500 else biography)
        
    except Exception as e:
        print(f"❌ Ошибка в полном цикле: {e}")

def check_config():
    """Проверка конфигурации"""
    print("⚙️ Проверка конфигурации...")
    
    try:
        from config import config
        
        if config.TELEGRAM_BOT_TOKEN:
            print("✅ TELEGRAM_BOT_TOKEN установлен")
        else:
            print("❌ TELEGRAM_BOT_TOKEN не установлен")
        
        print(f"AI Provider: {config.AI_PROVIDER}")
        
        if config.AI_PROVIDER == 'deepseek':
            if config.DEEPSEEK_API_KEY:
                print("✅ DEEPSEEK_API_KEY установлен")
            else:
                print("❌ DEEPSEEK_API_KEY не установлен")
        elif config.AI_PROVIDER == 'openai':
            if config.OPENAI_API_KEY:
                print("✅ OPENAI_API_KEY установлен")
            else:
                print("❌ OPENAI_API_KEY не установлен")
            
        print(f"Google API: {'✅ Настроен' if config.GOOGLE_API_KEY else '⚠️ Не настроен (опционально)'}")
        
    except Exception as e:
        print(f"❌ Ошибка конфигурации: {e}")
        return False
    
    return True

async def main():
    """Основная функция тестирования"""
    print("🧪 Запуск тестов BiographyBot\n")
    
    # Проверка конфигурации
    if not check_config():
        print("\n❌ Тесты прерваны из-за проблем с конфигурацией")
        sys.exit(1)
    
    # Тест компонентов
    await test_info_collector()
    test_ai_analyzer()
    
    # Полный тест (только если есть все ключи)
    try:
        from config import config
        has_ai_key = (
            (config.AI_PROVIDER == 'deepseek' and config.DEEPSEEK_API_KEY) or
            (config.AI_PROVIDER == 'openai' and config.OPENAI_API_KEY)
        )
        
        if config.TELEGRAM_BOT_TOKEN and has_ai_key:
            await test_full_pipeline()
        else:
            print("\n⚠️ Пропуск полного теста - отсутствуют API ключи")
    except:
        print("\n⚠️ Пропуск полного теста - проблемы с конфигурацией")
    
    print("\n✅ Тестирование завершено!")

if __name__ == "__main__":
    asyncio.run(main())
