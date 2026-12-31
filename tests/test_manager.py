import logging
import unittest
from unittest.mock import MagicMock, patch

from whatsapp_chatbot_python import GreenAPIBot, Notification
from whatsapp_chatbot_python.manager.router import Router

event_example: dict = {
    "typeWebhook": "incomingMessageReceived",
    "messageData": {
        "typeMessage": "textMessage",
        "textMessageData": {
            "textMessage": "Hello"
        }
    }
}


class ManagerTestCase(unittest.TestCase):
    def test_router(self):
        bot = self.create_bot()

        @bot.router.message()
        def message_handler(notification: Notification):
            self.assertEqual(notification.event, event_example)

        bot.router.route_event(event_example)

    def test_filters(self):
        bot = self.create_bot()

        @bot.router.message(command="help")
        def command_handler(_):
            raise Exception("filters do not filter messages")

        bot.router.route_event(event_example)

    def test_observers(self):
        bot = self.create_bot()

        @bot.router.message()
        def handler(_):
            pass

        bot.router.message.add_handler(handler)

        self.assertEqual(len(bot.router.message.handlers), 2)

    @patch("whatsapp_chatbot_python.bot.Bot._update_settings")
    def create_bot(self, mock__update_settings: MagicMock) -> GreenAPIBot:
        mock__update_settings.return_value = None

        return GreenAPIBot("", "", delete_notifications_at_startup=False)


class ButtonRoutingTest(unittest.TestCase):
    def setUp(self) -> None:
        self.router = Router(MagicMock(), logging.getLogger(__name__))

    def route_message(self, message_type: str, **data: dict) -> None:
        self.router.route_event({
            "typeWebhook": "incomingMessageReceived",
            "messageData": {"typeMessage": message_type, **data},
        })

    def test_buttons_receive_interactive_selection_before_fallback(self) -> None:
        received = []
        fallback = MagicMock()
        self.router.buttons.add_handler(received.append)
        self.router.message.add_handler(fallback)

        self.route_message("interactiveButtonsResponse", interactiveButtonsResponse={
            "selectedId": "1", "selectedDisplayText": "Confirm",
        })

        self.assertEqual([n.message_text for n in received], ["Confirm"])
        fallback.assert_not_called()

    def test_interactive_filter_skips_legacy_replies_and_respects_text(self) -> None:
        selected = MagicMock()
        other = MagicMock()
        self.router.buttons.add_handler(
            selected, type_message="interactiveButtonsResponse", text_message="Confirm",
        )
        self.router.buttons.add_handler(other)

        self.route_message("buttonsResponseMessage")
        for text in ("Cancel", "Confirm"):
            self.route_message("interactiveButtonsResponse", interactiveButtonsResponse={
                "selectedDisplayText": text,
            })

        selected.assert_called_once()
        self.assertEqual(selected.call_args[0][0].message_text, "Confirm")
        self.assertEqual(other.call_count, 2)

    def test_button_type_list_only_matches_requested_responses(self) -> None:
        received = []
        self.router.buttons.add_handler(received.append, type_message=[
            "listResponseMessage", "interactiveButtonsResponse", "textMessage",
        ])

        for message_type in ("templateButtonsReplyMessage", "listResponseMessage",
                             "interactiveButtonsReply", "textMessage", "interactiveButtonsResponse"):
            self.route_message(message_type)

        self.assertEqual([n.event["messageData"]["typeMessage"] for n in received],
                         ["listResponseMessage", "interactiveButtonsResponse"])


if __name__ == '__main__':
    unittest.main()
