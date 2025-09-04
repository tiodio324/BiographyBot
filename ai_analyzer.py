from openai import OpenAI
import httpx
import json
from typing import Dict, List
from config import config

class AIAnalyzer:
    def __init__(self):
        self.provider = config.AI_PROVIDER
        
        if self.provider == 'deepseek':
            self.client = OpenAI(
                api_key=config.DEEPSEEK_API_KEY,
                base_url="https://api.deepseek.com"
            )
            self.model = "deepseek-chat"
        elif self.provider == 'openai':
            self.client = OpenAI(api_key=config.OPENAI_API_KEY)
            self.model = "gpt-4"
        else:
            raise ValueError(f"Неподдерживаемый AI провайдер: {self.provider}")
    
    def create_biography_prompt(self, person_name: str, collected_info: Dict) -> str:
        """Создание промпта для анализа биографической информации"""
        
        info_text = ""
        for source, data in collected_info.items():
            if isinstance(data, dict) and "content" in data:
                info_text += f"\n\n=== {source.upper()} ===\n{data['content']}"
        
        prompt = f"""
Проанализируй информацию о человеке "{person_name}" и создай структурированную биографию.

ИНФОРМАЦИЯ ИЗ ИСТОЧНИКОВ:
{info_text}

ТРЕБУЕМАЯ СТРУКТУРА ОТВЕТА:
1. ОСНОВНАЯ ИНФОРМАЦИЯ:
   - Полное имя (настоящее имя, если отличается)
   - Даты жизни (дд.мм.гггг - дд.мм.гггг или дд.мм.гггг - настоящее время)
   - Место рождения
   - Гражданство/национальность

2. КРАТКАЯ БИОГРАФИЯ ДЕЯТЕЛЬНОСТИ:
   - Основная профессия/сфера деятельности
   - Ключевые периоды карьеры
   - Важнейшие работы/проекты

3. ЛИЧНАЯ ЖИЗНЬ:
   - Семейное положение
   - Дети (если есть публичная информация)
   - Образование
   - Увлечения

4. КЛЮЧЕВЫЕ ДОСТИЖЕНИЯ:
   - Награды и признания
   - Важнейшие вклады в свою область
   - Рекорды или "первые"

5. ИНТЕРЕСНЫЕ ФАКТЫ:
   - Необычные или малоизвестные факты
   - Любопытные истории из жизни

6. РАЗВЕНЧАНИЕ МИФОВ (если применимо):
   - Распространенные заблуждения о человеке
   - Что НЕ является правдой

ВАЖНО:
- Используй только достоверную информацию из предоставленных источников
- Если информации недостаточно, честно укажи "Информация не найдена"
- Текст должен быть читаемым за 3 минуты
- Пиши на русском языке
- Будь объективным и фактологичным
"""
        
        return prompt
    
    async def analyze_person(self, person_name: str, collected_info: Dict) -> str:
        """Анализ информации о человеке с помощью ИИ"""
        
        if not collected_info:
            return f"❌ Информация о '{person_name}' не найдена в доступных источниках."
        
        prompt = self.create_biography_prompt(person_name, collected_info)
        
        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": "Ты эксперт-биограф, который создает точные и структурированные биографии на основе предоставленной информации."},
                    {"role": "user", "content": prompt}
                ],
                max_tokens=2000,
                temperature=0.3
            )
            
            return response.choices[0].message.content
            
        except Exception as e:
            error_msg = str(e)
            if "402" in error_msg or "Payment Required" in error_msg:
                return f"❌ Недостаточно средств на DeepSeek аккаунте.\n\n💡 Решения:\n• Проверьте баланс на platform.deepseek.com\n• Новые аккаунты получают 500k токенов бесплатно\n• Пополните баланс на небольшую сумму\n• Создайте новый аккаунт с другим email"
            else:
                return f"❌ Ошибка при анализе информации: {error_msg}"
    
    def format_biography(self, biography_text: str) -> str:
        """Форматирование биографии для Telegram"""
        
        # Добавляем эмодзи для лучшего восприятия
        formatted = biography_text.replace("1. ОСНОВНАЯ ИНФОРМАЦИЯ:", "👤 **ОСНОВНАЯ ИНФОРМАЦИЯ:**")
        formatted = formatted.replace("2. КРАТКАЯ БИОГРАФИЯ ДЕЯТЕЛЬНОСТИ:", "\n💼 **ДЕЯТЕЛЬНОСТЬ:**")
        formatted = formatted.replace("3. ЛИЧНАЯ ЖИЗНЬ:", "\n❤️ **ЛИЧНАЯ ЖИЗНЬ:**")
        formatted = formatted.replace("4. КЛЮЧЕВЫЕ ДОСТИЖЕНИЯ:", "\n🏆 **ДОСТИЖЕНИЯ:**")
        formatted = formatted.replace("5. ИНТЕРЕСНЫЕ ФАКТЫ:", "\n🎯 **ИНТЕРЕСНЫЕ ФАКТЫ:**")
        formatted = formatted.replace("6. РАЗВЕНЧАНИЕ МИФОВ", "\n🚫 **МИФЫ И ЗАБЛУЖДЕНИЯ:**")
        
        return formatted
