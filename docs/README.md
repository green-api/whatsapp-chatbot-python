# whatsapp-chatbot-python

[![](https://img.shields.io/badge/license-MIT-green)](../LICENSE)
![](https://img.shields.io/pypi/status/whatsapp-chatbot-python)
![](https://img.shields.io/pypi/pyversions/whatsapp-chatbot-python)
![](https://img.shields.io/github/actions/workflow/status/green-api/whatsapp-chatbot-python/python-package.yml)
![](https://img.shields.io/pypi/dm/whatsapp-chatbot-python)

whatsapp-chatbot-python - библиотека для интеграции с мессенджером WhatsApp через API
сервиса [green-api.com](https://green-api.com/). Чтобы воспользоваться библиотекой, нужно получить регистрационный токен
и ID аккаунта в [личном кабинете](https://console.green-api.com/). Есть бесплатный тариф аккаунта разработчика.

ИИ-агентам при работе с репозиторием следует прочитать [AGENTS.md](../AGENTS.md) перед изменением кода.

Установленный пакет содержит `AGENTS.md` и `ARCHITECTURE.md` внутри
`whatsapp_chatbot_python`. На Python 3.9+ их можно прочитать через
`importlib.resources.files("whatsapp_chatbot_python").joinpath("ARCHITECTURE.md").read_text(encoding="utf-8")`.
Это документация по разработке SDK; файлы не копируются в корень вашего проекта.

## API

Документация к REST API находится по [ссылке](https://green-api.com/docs/api/). Библиотека является обёрткой к REST API,
поэтому документация по ссылке выше применима и к самой библиотеке.

## Авторизация

Чтобы отправить сообщение или выполнить другие методы GREEN API, аккаунт WhatsApp в приложении телефона должен быть в
авторизованном состоянии. Для авторизации аккаунта перейдите в [личный кабинет](https://console.green-api.com/) и
сканируйте QR-код с использованием приложения WhatsApp.

## Установка

Установка:

```shell
python -m pip install whatsapp-chatbot-python
```

## Импорт

```
from whatsapp_chatbot_python import GreenAPIBot, Notification
```

## Настройки

Перед запуском бота необходимо удалить (при наличии) адрес отправки уведомлений (URL) из личного кабинета или выставив пустой webhookUrl с помощью [метода SetSettings](https://green-api.com/en/docs/api/account/SetSettings/). Следующие настройки будут включены ботом автоматически:

```json
{
  "incomingWebhook": "yes",
  "outgoingMessageWebhook": "yes",
  "outgoingAPIMessageWebhook": "yes"
}
```

## Примеры

### Как инициализировать объект

```
bot = GreenAPIBot(
    "1101000001", "d75b3a66374942c5b3c019c698abc2067e151558acbd412345"
)
```

### Как включить режим отладки

```
bot = GreenAPIBot(
    "1101000001", "d75b3a66374942c5b3c019c698abc2067e151558acbd412345",
    bot_debug_mode=True
)
```

Также можно включить режим отладки API:

```
bot = GreenAPIBot(
    "1101000001", "d75b3a66374942c5b3c019c698abc2067e151558acbd412345",
    debug_mode=True, bot_debug_mode=True
)
```

### Как настроить инстанс

Чтобы начать получать входящие уведомления, нужно настроить инстанс. Открываем страницу личного кабинета
по [ссылке](https://console.green-api.com/). Выбираем инстанс из списка и кликаем на него. Нажимаем **Изменить**. В
категории **Уведомления** включаем все что необходимо получать.

### Как начать получать сообщения и отвечать на них

Чтобы начать получать сообщения, вам нужно создать функцию-обработчик с одним параметром (`notification`).
Параметр `notification` это класс в котором хранится объект уведомления (`event`) и функции для ответа на сообщение.
Чтобы отправить текстовое сообщение в ответ на уведомление, вам нужно вызвать функцию `notification.answer` и передать
туда текст сообщения. Параметр `chatId` указывать не нужно, так как он автоматически подставляется из уведомления.

Далее нужно добавить функцию-обработчик в список обработчиков. Сделать это можно с помощью
декоратора `bot.router.message` как в примере или с помощью функции `bot.router.message.add_handler`. Декоратор
обязательно нужно вызвать с помощью скобок.

Чтобы запустить бота, нужно вызвать функцию `bot.run_forever`.
Остановить бота можно с помощью сочетания клавиш Ctrl + C.

В этом примере бот ответит только на сообщение `message`.

Ссылка на пример: [base.py](../examples/base.py).

```
@bot.router.message(text_message="message")
def message_handler(notification: Notification) -> None:
    notification.answer("Hello")


bot.run_forever()
```

### Как получать другие уведомления и обрабатывать тело уведомления

Получать можно не только входящие сообщения, но и исходящие. Также можно получать статус отправленного сообщения.

- Чтобы получать исходящие сообщения, нужно использовать объект `bot.router.outgoing_message`;
- Чтобы получать исходящие API сообщения, нужно использовать объект `bot.router.outgoing_api_message`;
- Чтобы получать статус отправленного сообщения, нужно использовать объект `bot.router.outgoing_message_status`.

Тело уведомления находится в `notification.event`. В этом примере мы отправляем в консоль тело нового уведомления.

В этом примере бот получает все входящие сообщения.

Ссылка на пример: [event.py](../examples/event.py).

```
@bot.router.message()
def message_handler(notification: Notification) -> None:
    print(notification.event)


bot.run_forever()
```

### Как фильтровать входящие сообщения

Сообщения можно фильтровать по чату, по отправителю, по типу и тексту сообщения. Для фильтров чата, отправителя и типа
сообщения можно использовать строку (`str`) или список из строк (`list[str]`). Текст сообщения можно фильтровать по
тексту, по команде и регулярным выражениям. Ниже таблица с названиями фильтров и возможными значениями.

| Название фильтра | Описание                                                                                      | Возможные значения                                                  |
| ---------------- | --------------------------------------------------------------------------------------------- | ------------------------------------------------------------------- |
| `from_chat`      | Чат или чаты от которых нужно получать сообщения                                              | `"11001234567@c.us"` или `["11001234567@c.us", "11002345678@c.us"]` |
| `from_sender`    | Отправитель или отправители от которых нужно получать сообщения                               | `"11001234567@c.us"` или `["11001234567@c.us", "11002345678@c.us"]` |
| `type_message`   | Тип или типы сообщения, которые нужно обрабатывать                                            | `"textMessage"` или `["textMessage", "extendedTextMessage"]`        |
| `text_message`   | Ваша функция будет выполнена если текст полностью соответствует тексту                        | `"message"` или `["message", "MESSAGE"]`                            |
| `regexp`         | Ваша функция будет выполнена если текст полностью соответствует шаблону регулярного выражения | `r"message"` или `(r"message", re.IGNORECASE)`                      |
| `command`        | Ваша функция будет выполнена если префикс и команда полностью соответствуем вашим значениям   | `"help"` или `("help", "!/")`                                       |

#### Как добавить фильтры через декоратор

```
@bot.router.message(command="command")
```

#### Как добавить фильтры с помощью функции

```
bot.router.message.add_handler(handler, command="command")
```

#### Как фильтровать сообщения по чату, отправителю или типу сообщения

Чтобы фильтровать сообщения по чату, отправителю или типу сообщения, нужно добавить строку (`str`) или список из
строк (`list[str]`).

```
from_chat = "11001234567@c.us"
```

```
from_sender = "11001234567@c.us"
```

```
type_message = ["textMessage", "extendedTextMessage"]
```

#### Как фильтровать сообщения по тексту сообщения или регулярным выражениям

Чтобы фильтровать сообщения по тексту сообщения, регулярным выражениям или команде, нужно добавить строку (`str`).

```
text_message = "Привет. Мне нужна помощь"
```

```
regexp = r"Привет. Мне нужна помощь"
```

#### Как фильтровать сообщения по команде

Чтобы фильтровать сообщения по команде, нужно добавить строку (`str`) или кортеж (`tuple`). Вам нужно указать либо
название команды, либо название команды и строку префиксов. Префикс по умолчанию: `/`.

```
command = "help"
```

```
command = ("help", "!/")
```

#### Пример

В этом примере бот отправит фотографию в ответ на команду `rates`.

Ссылка на пример: [filters.py](../examples/filters.py).

```
@bot.router.message(command="rates")
def message_handler(notification: Notification) -> None:
    notification.answer_with_file(file="data/rates.png")


bot.run_forever()
```

### Как обрабатывать кнопки

Чтобы получать уведомления о нажатиях на кнопку, нужно использовать объект `bot.router.buttons`.

Зарегистрируйте `@bot.router.buttons()` до общего обработчика сообщений. Сработает первый подходящий обработчик.
Для ответов только на интерактивные кнопки используйте `@bot.router.buttons(type_message="interactiveButtonsResponse")`.
Текст выбранной кнопки доступен в `notification.message_text`. В `type_message` также можно передать список типов
ответов. Обработчик получит только ответы на кнопки из этого списка.

Ссылка на пример: [interactive_buttons.py](../examples/interactive_buttons.py).

```
@bot.router.message()

def show_interactive_buttons_handler(notification: Notification) -> None:
    notification.answer_with_interactive_buttons(
        "This message contains interactive buttons",
        [{
            "type": "call",
            "buttonId": "1",
            "buttonText": "Call me",
            "phoneNumber": "79123456789"
        },
        {
            "type": "url",
            "buttonId": "2",
            "buttonText": "Green-api",
            "url": "https://green-api.com"
        }],
        "Hello!",
        "Hope you like it!"
    )

    notification.answer_with_interactive_buttons_reply(
        "This message contains interactive reply buttons",
        [{
            "buttonId": "1",
            "buttonText": "First Button"
        },
        {
            "buttonId": "2",
            "buttonText": "Second Button"
        }],
        "Hello!",
        "Hope you like it!"
    )

bot.run_forever()
```

### Как управлять состоянием пользователя

В качестве примера был создан бот для регистрации пользователя.

Чтобы управлять состоянием пользователя, нужно создать состояния. Импортируем класс `BaseStates` и наследуемся от него.
Для управления состоянием нужно использовать `notification.state_manager`. В менеджере есть методы получения, установки,
обновления и удаления состояния. Также у вас есть возможность сохранить данные пользователя в его состоянии.

| Метод менеджера     | Описание                                                                                    |
| ------------------- | ------------------------------------------------------------------------------------------- |
| `get_state`         | Возвращает класс состояния в котором есть имя состояния и данные пользователя               |
| `set_state`         | Устанавливает состояние для пользователя. Если состояние существует то данные будут удалены |
| `update_state`      | Если состояние существует то изменяет его. Если нет то создает новое состояние              |
| `delete_state`      | Удаляет состояние пользователя. Не забудьте получить данные перед удалением                 |
| `get_state_data`    | Если состояние существует то возвращает данные в виде словаря (dict)                        |
| `set_state_data`    | Если состояние существует то изменяет данные на новые                                       |
| `update_state_data` | Если состояние существует то обновляет данные. Если данных нет то данные будут созданы      |
| `delete_state_data` | Если состояние существует то удаляет данные                                                 |

Первым аргументом является ID отправителя. Его можно получить обратившись к `notification.sender`.

Ссылка на пример: [states.py](../examples/states.py).

```python
from whatsapp_chatbot_python import BaseStates, GreenAPIBot, Notification

bot = GreenAPIBot(
    "1101000001", "d75b3a66374942c5b3c019c698abc2067e151558acbd412345"
)


class States(BaseStates):
    USERNAME = "username"
    PASSWORD = "password"


@bot.router.message(state=None)
def message_handler(notification: Notification) -> None:
    sender = notification.sender

    notification.state_manager.set_state(sender, States.USERNAME.value)

    notification.answer("Hello. Tell me your username.")


@bot.router.message(command="cancel")
def cancel_handler(notification: Notification) -> None:
    sender = notification.sender

    state = notification.state_manager.get_state(sender)
    if not state:
        return None
    else:
        notification.state_manager.delete_state(sender)

        notification.answer("Bye")


@bot.router.message(state=States.USERNAME.value)
def username_handler(notification: Notification) -> None:
    sender = notification.sender
    username = notification.message_text

    if not 5 <= len(username) <= 20:
        notification.answer("Invalid username.")
    else:
        notification.state_manager.update_state(sender, States.PASSWORD.value)
        notification.state_manager.set_state_data(
            sender, {"username": username}
        )

        notification.answer("Tell me your password.")


@bot.router.message(state=States.PASSWORD.value)
def password_handler(notification: Notification) -> None:
    sender = notification.sender
    password = notification.message_text

    if not 8 <= len(password) <= 20:
        notification.answer("Invalid password.")
    else:
        data = notification.state_manager.get_state_data(sender)

        username = data["username"]

        notification.answer(
            (
                "Successful account creation.\n\n"
                f"Your username: {username}.\n"
                f"Your password: {password}."
            )
        )

        notification.state_manager.delete_state(sender)


bot.run_forever()
```

### Часто задаваемые вопросы

- Как вызвать методы API?

```
bot.api.account.getSettings()
```

Или

```
notification.api.account.getSettings()
```

- Как отключить вызов ошибок?

```
bot = GreenAPIBot(
    "1101000001", "d75b3a66374942c5b3c019c698abc2067e151558acbd412345",
    raise_errors=False
)
```

- Как подписаться только на текстовые сообщения?

Нужно сначала импортировать нужные константы:

```
from whatsapp_chatbot_python.filters import TEXT_TYPES
```

Затем добавить этот фильтр: `type_message=TEXT_TYPES`.

- Как получить текст сообщения и ID отправителя?

Эти данные есть в объекте уведомления (`notification`):

```
@bot.router.message()
def message_handler(notification: Notification) -> None:
    print(notification.sender)
    print(notification.message_text)
```

### Пример бота

В качестве примера был создан бот для поддержки GREEN API. Список команд:

- start (бот поздоровается и отправит список команд)
- 1 или Report a problem (бот отправит ссылку на создание ошибки на GitHub)
- 2 или Show office address (бот отправит адрес офиса в виде карты)
- 3 или Show available rates (бот отправит картинку с тарифами)
- 4 или Call a support operator (бот отправит текстовое сообщение)
- 5 или Show interactive buttons (бот отправит интерактивные кнопки)
- 6 или Show interactive reply buttons (бот отправит интерактивные кнопки с ответом)

Чтобы отправить текстовое сообщение, нужно использовать метод `notification.answer`.
Чтобы отправить место (локацию), нужно использовать метод `sending.sendLocation` из `notification.api`.
Чтобы отправить сообщение с файлом, нужно использовать метод `notification.answer_with_file`.
Чтобы отправить сообщение с интерактивными кнопками, нужно использовать метод `notification.answer_with_interactive_buttons`.
Чтобы отправить сообщение с интерактивными кнопками с ответом, нужно использовать метод `notification.answer_with_interactive_buttons_reply`.

В этом примере бот отвечает только на команды из списка выше.

Ссылка на пример: [full.py](../examples/full.py).

```python
from whatsapp_chatbot_python import GreenAPIBot, Notification

bot = GreenAPIBot(
    "1101000001", "d75b3a66374942c5b3c019c698abc2067e151558acbd412345"
)

@bot.router.message(command="start")
def message_handler(notification: Notification) -> None:
    sender_data = notification.event["senderData"]
    sender_name = sender_data["senderName"]

    notification.answer(
        (
            f"Hello, {sender_name}. Here's what I can do:\n\n"
            "1. Report a problem\n"
            "2. Show office address\n"
            "3. Show available rates\n"
            "4. Call a support operator\n"
            "5. Show interactive buttons\n"
            "6. Show interactive reply buttons\n\n"
            "Choose a number and send to me."
        )
    )

@bot.router.message(text_message=["1", "Report a problem"])
def report_problem_handler(notification: Notification) -> None:
    notification.answer(
        "https://github.com/green-api/issues/issues/new", link_preview=False
    )

@bot.router.message(text_message=["2", "Show office address"])
def show_office_address_handler(notification: Notification) -> None:
    chat = notification.chat

    notification.api.sending.sendLocation(
        chatId=chat, latitude=55.7522200, longitude=37.6155600
    )

@bot.router.message(text_message=["3", "Show available rates"])
def show_available_rates_handler(notification: Notification) -> None:
    notification.answer_with_file("examples/data/rates.png")


@bot.router.message(text_message=["4", "Call a support operator"])
def call_support_operator_handler(notification: Notification) -> None:
    notification.answer("Good. A tech support operator will contact you soon.")

@bot.router.message(text_message=["5", "Show interactive buttons"])
def show_interactive_buttons_handler(notification: Notification) -> None:
    notification.answer_with_interactive_buttons(
        "This message contains interactive buttons",
        [{
            "type": "call",
            "buttonId": "1",
            "buttonText": "Call me",
            "phoneNumber": "79123456789"
        },
        {
            "type": "url",
            "buttonId": "2",
            "buttonText": "Green-api",
            "url": "https://green-api.com"
        }],
        "Hello!",
        "Hope you like it!"
    )

@bot.router.message(text_message=["6", "Show interactive reply buttons"])
def show_interactive_buttons_reply_handler(notification: Notification) -> None:
    notification.answer_with_interactive_buttons_reply(
        "This message contains interactive reply buttons",
        [{
            "buttonId": "1",
            "buttonText": "First Button"
        },
        {
            "buttonId": "2",
            "buttonText": "Second Button"
        }],
        "Hello!",
        "Hope you like it!"
    )

bot.run_forever()
```

## Голосовые звонки (необязательное дополнение VoIP)

Пакет `whatsapp_chatbot_python.calls` выполняет один исходящий WhatsApp-звонок: подключение через GreenAPI SDK,
голосовой разговор с OpenAI Realtime, тайм-ауты, воспроизведение и запись MP3. Требуются **Python 3.11+**,
авторизованный инстанс с поддержкой VoIP и ключ OpenAI.

```shell
python -m pip install 'whatsapp-chatbot-python[voip]'
```

Для установки из исходников используйте `python -m pip install -e '.[voip]'`. Дополнение фиксирует версии SDK, OpenAI и
аудиобиблиотек. Обычный импорт чат-бота не загружает OpenAI, aiortc или PyAV.

### Выполнить один звонок

Модель и голос задаёт приложение. При запуске с действительными реквизитами этот пример совершит настоящий звонок:

```python
import asyncio

from whatsapp_chatbot_python.calls import (
    CallEvent,
    CallOptions,
    CallSession,
    CallStateMachine,
    VadOptions,
)
from whatsapp_chatbot_python.calls.service import WhatsAppCallService

id_instance = "ID_INSTANCE"
api_token_instance = "API_TOKEN"
openai_api_key = "OPENAI_KEY"
realtime_model = "gpt-realtime-2.1"
realtime_voice = "marin"

service = WhatsAppCallService(
    api_url="https://api.green-api.com",
    id_instance=id_instance,
    api_token_instance=api_token_instance,
    openai_api_key=openai_api_key,
    realtime_model=realtime_model,
    realtime_voice=realtime_voice,
    options=CallOptions(
        ring_seconds=30,
        talk_seconds=120,
        shutdown_seconds=10,
        vad=VadOptions(
            threshold=0.70,
            prefix_padding_ms=400,
            silence_duration_ms=800,
            noise_reduction="near_field",
        ),
    ),
)

async def call_once():
    session = CallSession(
        sender_id="79123456789@c.us",
        chat_id="79123456789@c.us",
        language="ru",
    )
    fsm = CallStateMachine()
    fsm.apply(session, CallEvent.ENQUEUED)
    fsm.apply(session, CallEvent.DEQUEUED)
    result = await service.execute(session, fsm.apply)
    with result:
        print(session.state, session.end_reason, session.error_code)
        if result.recording_path is not None:
            print("MP3:", result.recording_path)

asyncio.run(call_once())
```

`with result:` удаляет невостребованный MP3 после использования. Метод
`result.take_recording()` передаёт владение файлом приложению. Настройка
`CallOptions(input_audio=InputAudioOptions(...))` ограничивает очередь аудио
между RTC и голосовой моделью; переполнение завершает звонок. Таймаут очистки
означает неподтверждённое закрытие ресурса. Сервис выставляет `healthy=False`
и не принимает следующие звонки. Если закрытие сигнального соединения внутри
установленного RTC SDK так и не завершилось, после проверки нужен перезапуск
рабочего процесса.

### Принять входящий звонок

Очередь, дедупликация предложений звонка и разбор уведомлений принадлежат приложению. Входящий звонок может использовать
того же работника очереди, что и исходящий. При получении `offer` приложение вычисляет оставшееся время по времени
уведомления и передаёт абсолютный срок `monotonic() + remaining_seconds`. Например, лимит 60 секунд задаёт приложение;
библиотека не содержит фиксированного лимита входящего дозвона. Срок включает ожидание в очереди и подготовку вызова.
Координатор может использовать тип `IncomingCallExecutor`: он расширяет существующий `CallExecutor` двумя методами
управления входящим вызовом.

```python
from time import monotonic
from whatsapp_chatbot_python.calls import CallEvent, CallSession, CallStateMachine

session = CallSession.incoming(
    sender_id=caller_id,
    call_id=call_id,
    language="ru",
    incoming_deadline=monotonic() + remaining_seconds,
    prompt="Поприветствуй пользователя: 'Здравствуйте! Это демонстрационный звонок WhatsApp. Что хотите обсудить?'",
)
fsm = CallStateMachine()
fsm.apply(session, CallEvent.ENQUEUED)
app_queue.put(session)

if monotonic() >= session.incoming_deadline:
    fsm.apply(session, CallEvent.INCOMING_EXPIRED)
    await service.reject_incoming(session.call_id, session.sender_id)
else:
    fsm.apply(session, CallEvent.DEQUEUED)
    result = await service.execute(session, transition_under_app_lock)
```

## Документация по методам сервиса

[Документация по методам сервиса](https://green-api.com/docs/api/)

## Лицензия

Лицензировано на условиях [MIT License](../LICENSE).
