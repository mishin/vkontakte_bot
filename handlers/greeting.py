"""Приветствие новых участников беседы."""

from vkbottle.bot import BotLabeler, Message

bl = BotLabeler()

# Типы действий, при которых пользователь заходит в беседу
# (vkbottle_types.objects.MessagesMessageActionStatus)
WELCOME_ACTIONS = [
    "chat_invite_user",
    "chat_invite_user_by_link",
    "chat_invite_user_by_message_request",
]


@bl.message(action=WELCOME_ACTIONS)
async def greet_new_member(message: Message):
    action = message.action
    if action is None or action.member_id is None:
        return
    member_id = action.member_id
    # Не приветствуем самих ботов (у них отрицательный id)
    if member_id < 0:
        return

    users = await message.ctx_api.users.get(member_id)
    user = users[0]
    await message.answer(
        f"Привет, [id{member_id}|{user.first_name}]! "
        "Рады видеть тебя в беседе 👋"
    )
