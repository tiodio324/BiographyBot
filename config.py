import os
from dotenv import load_dotenv

load_dotenv()

class Config:
    TELEGRAM_BOT_TOKEN = os.getenv('TELEGRAM_BOT_TOKEN')
    
    # AI Provider settings - поддержка разных провайдеров
    AI_PROVIDER = os.getenv('AI_PROVIDER', 'deepseek')  # deepseek, openai, local
    
    # DeepSeek API (бесплатный)
    DEEPSEEK_API_KEY = os.getenv('DEEPSEEK_API_KEY')
    
    # OpenAI API (платный, может не работать в России)
    OPENAI_API_KEY = os.getenv('OPENAI_API_KEY')
    
    # Локальная модель (если используется)
    LOCAL_MODEL_URL = os.getenv('LOCAL_MODEL_URL', 'http://localhost:11434')
    
    # Опциональные
    GOOGLE_API_KEY = os.getenv('GOOGLE_API_KEY')
    GOOGLE_CSE_ID = os.getenv('GOOGLE_CSE_ID')
    
    # Проверка обязательных переменных
    if not TELEGRAM_BOT_TOKEN:
        raise ValueError("TELEGRAM_BOT_TOKEN не установлен в переменных окружения")
    
    # Проверяем наличие хотя бы одного AI провайдера
    if AI_PROVIDER == 'deepseek' and not DEEPSEEK_API_KEY:
        raise ValueError("Для DeepSeek нужен DEEPSEEK_API_KEY")
    elif AI_PROVIDER == 'openai' and not OPENAI_API_KEY:
        raise ValueError("Для OpenAI нужен OPENAI_API_KEY")

config = Config()
