import asyncio
import logging
from telegram import Update
from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes
from config import config
from info_collector import InfoCollector
from ai_analyzer import AIAnalyzer

# Настройка логирования
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)
logger = logging.getLogger(__name__)

class BiographyBot:
    def __init__(self):
        self.ai_analyzer = AIAnalyzer()
        
    async def start(self, update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
        """Обработчик команды /start"""
        welcome_message = """
🤖 **Добро пожаловать в BiographyBot!**

Я помогу вам получить подробную биографию любого известного человека.

**Как использовать:**
- Просто напишите ФИО человека
- Например: "Александр Пушкин" или "Стив Джобс"
- Я найду информацию и создам структурированную биографию

**Что вы получите:**
👤 Основная информация (даты, место рождения)
💼 Биография деятельности
❤️ Личная жизнь
🏆 Ключевые достижения
🎯 Интересные факты
🚫 Развенчание мифов (если есть)

Попробуйте прямо сейчас! Напишите имя интересующего вас человека.
        """
        await update.message.reply_text(welcome_message, parse_mode='Markdown')
    
    async def help_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
        """Обработчик команды /help"""
        help_text = """
📖 **Помощь по использованию BiographyBot**

**Команды:**
/start - Начать работу с ботом
/help - Показать эту справку

**Как получить биографию:**
1. Напишите ФИО человека (например: "Лев Толстой")
2. Можно указать дополнительную информацию для точности
3. Бот найдет информацию и создаст подробную биографию

**Примеры запросов:**
- "Альберт Эйнштейн"
- "Мария Кюри"
- "Илон Маск"
- "Пушкин Александр Сергеевич"

**Время ответа:** 30-60 секунд (идет поиск и анализ)
        """
        await update.message.reply_text(help_text, parse_mode='Markdown')
    
    async def process_biography_request(self, update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
        """Обработка запроса на создание биографии"""
        person_name = update.message.text.strip()
        
        # Отправляем сообщение о начале обработки
        processing_message = await update.message.reply_text(
            f"🔍 Ищу информацию о '{person_name}'...\n"
            "⏱️ Это может занять 30-60 секунд"
        )
        
        try:
            # Собираем информацию
            async with InfoCollector() as collector:
                collected_info = await collector.extract_biographical_data(person_name)
            
            if not collected_info:
                await processing_message.edit_text(
                    f"❌ К сожалению, не удалось найти достоверную информацию о '{person_name}'.\n\n"
                    "💡 Попробуйте:\n"
                    "- Проверить правильность написания имени\n"
                    "- Указать полное ФИО\n"
                    "- Добавить профессию или период жизни"
                )
                return
            
            # Обновляем статус
            await processing_message.edit_text(
                f"🧠 Анализирую информацию о '{person_name}'...\n"
                "📊 Создаю структурированную биографию"
            )
            
            # Анализируем с помощью ИИ
            biography = await self.ai_analyzer.analyze_person(person_name, collected_info)
            formatted_biography = self.ai_analyzer.format_biography(biography)
            
            # Отправляем результат
            await processing_message.delete()
            
            # Разбиваем длинный текст на части если нужно
            max_length = 4000
            if len(formatted_biography) > max_length:
                parts = [formatted_biography[i:i+max_length] 
                        for i in range(0, len(formatted_biography), max_length)]
                
                for i, part in enumerate(parts):
                    if i == 0:
                        await update.message.reply_text(
                            f"📋 Биография: {person_name}\n\n{part}"
                        )
                    else:
                        await update.message.reply_text(part)
            else:
                await update.message.reply_text(
                    f"📋 Биография: {person_name}\n\n{formatted_biography}"
                )
                
            # Добавляем источники
            sources_text = "\n🔗 Источники:\n"
            for source_name, source_data in collected_info.items():
                if isinstance(source_data, dict) and "url" in source_data:
                    sources_text += f"• {source_name}: {source_data['url']}\n"
            
            if len(sources_text) > 50:  # Если есть источники
                await update.message.reply_text(sources_text)
                
        except Exception as e:
            logger.error(f"Error processing biography request: {e}")
            await processing_message.edit_text(
                f"❌ Произошла ошибка при обработке запроса о '{person_name}'.\n\n"
                f"Ошибка: {str(e)}\n\n"
                "Попробуйте еще раз или обратитесь к администратору."
            )

def main() -> None:
    """Запуск бота"""
    bot = BiographyBot()
    
    # Создаем приложение
    application = Application.builder().token(config.TELEGRAM_BOT_TOKEN).build()
    
    # Добавляем обработчики
    application.add_handler(CommandHandler("start", bot.start))
    application.add_handler(CommandHandler("help", bot.help_command))
    application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, bot.process_biography_request))
    
    # Запускаем бота
    logger.info("Запуск BiographyBot...")
    application.run_polling(allowed_updates=Update.ALL_TYPES)

if __name__ == '__main__':
    main()
