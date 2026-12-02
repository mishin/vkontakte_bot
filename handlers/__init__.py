from . import chat, greeting

# Порядок важен: сначала приветствие, затем AI-ответы
labelers = [greeting.bl, chat.bl]
