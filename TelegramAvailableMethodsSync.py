import requests
from typing import Optional, Dict, Any, Callable
import json
import logging

BASE_URL = "https://api.telegram.org/bot"

# --- Decorators for command filtering and handlers ---


def FilterCommand(command: str):
    """Decorator to tag handler methods that filter specific bot commands."""

    def decorator(func: Callable):
        func._filter_command = command
        return func

    return decorator


def Handler(func: Callable):
    """Decorator to tag handler methods."""
    func._is_handler = True
    return func


class TelegramBotAPI:
    """
    Main class for interacting with the Telegram Bot API.

    Usage:
        bot = TelegramBotAPI(token="YOUR_BOT_TOKEN")
        response = bot.get_me()
    """

    def __init__(self, token: str):
        self.token = token
        self.api_url = f"{BASE_URL}{self.token}/"
        # Configure logging
        self.logger = logging.getLogger(__name__)
        logging.basicConfig(level=logging.INFO)

    def _request(
        self, method: str, params: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """
        Internal helper to send a POST request to Telegram API.
        Automatically raises requests.HTTPError on failure.
        """
        url = self.api_url + method
        # Ensure params is always Dict[str, Any] (do not cast keys, just trust method definitions)
        # If any method creates params as Dict[int, Any], fix those methods to use Dict[str, Any]
        try:
            response = requests.post(url, data=params)
            response.raise_for_status()
            result = response.json()
            if not result.get("ok"):
                self.logger.error(f"Telegram API error: {result}")
                raise Exception(f"Telegram API error: {result}")
            return result
        except requests.RequestException as e:
            self.logger.error(f"HTTP Request failed: {e}")
            raise

    @Handler
    def get_me(self) -> Dict[str, Any]:
        """
        A simple method for testing your bot's auth token.
        Returns basic information about the bot in form of a User object.
        No parameters required.

        Endpoint: getMe
        """
        return self._request("getMe")

    @Handler
    def log_out(self) -> Dict[str, Any]:
        """
        Use this method to log out from the cloud Bot API server before launching the bot locally.
        Returns True on success.

        Endpoint: logOut
        """
        return self._request("logOut")

    @Handler
    def close(self) -> Dict[str, Any]:
        """
        Use this method to close the bot instance before moving it from one local server to another.
        Returns True on success.

        Endpoint: close
        """
        return self._request("close")

    @Handler
    @FilterCommand("sendmessage")
    def send_message(
        self,
        chat_id: int,
        text: str,
        parse_mode: Optional[str] = None,
        disable_web_page_preview: Optional[bool] = None,
        disable_notification: Optional[bool] = None,
        reply_to_message_id: Optional[int] = None,
        reply_markup: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, Any]:
        """
        Use this method to send text messages.

        Parameters:
            chat_id (int): Unique identifier for the target chat.
            text (str): Text of the message to be sent.
            parse_mode (Optional[str]): Mode for parsing entities in the message text (e.g., "MarkdownV2", "HTML").
            disable_web_page_preview (Optional[bool]): Disables link previews for links in this message.
            disable_notification (Optional[bool]): Sends the message silently.
            reply_to_message_id (Optional[int]): If the message is a reply, ID of the original message.
            reply_markup (Optional[Dict[str, Any]]): Additional interface options (inline keyboards, custom reply keyboard, etc.).

        Returns:
            Dict[str, Any]: On success, the sent Message is returned.

        Endpoint: sendMessage
        """
        params = {
            "chat_id": chat_id,
            "text": text,
        }
        if parse_mode:
            params["parse_mode"] = parse_mode
        if disable_web_page_preview is not None:
            params["disable_web_page_preview"] = disable_web_page_preview
        if disable_notification is not None:
            params["disable_notification"] = disable_notification
        if reply_to_message_id is not None:
            params["reply_to_message_id"] = reply_to_message_id
        if reply_markup:
            params["reply_markup"] = json.dumps(reply_markup)

        return self._request("sendMessage", params)

    @Handler
    def formatting_options(self) -> Dict[str, Any]:
        """
        Telegram formatting options are not an API method but guidelines for parse_mode usage.
        Typical parse_mode values include: 'MarkdownV2', 'Markdown', 'HTML'.
        This method is just a placeholder to reference official formatting rules.

        See: https://core.telegram.org/bots/api#formatting-options
        """
        msg = (
            "Supported formatting modes: MarkdownV2, Markdown, HTML.\n"
            "Use escape characters for proper display.\n"
            "Refer to official docs for full details."
        )
        return {"info": msg}

    @Handler
    def paid_broadcasts(self) -> Dict[str, Any]:
        """
        Placeholder for Paid Broadcasts features.
        Paid Broadcasts involve special API methods and requirements.
        See official docs: https://core.telegram.org/bots/api#paid-broadcasts
        Currently requires manual integration.
        """
        msg = "Paid broadcasts require separate integration; refer to Telegram docs."
        return {"info": msg}

    @Handler
    @FilterCommand("forwardmessage")
    def forward_message(
        self,
        chat_id: int,
        from_chat_id: int,
        message_id: int,
        disable_notification: Optional[bool] = None,
    ) -> Dict[str, Any]:
        """
        Use this method to forward messages of any kind.

        Parameters:
            chat_id (int): Unique identifier for the target chat.
            from_chat_id (int): Unique identifier for the chat where the original message was sent.
            message_id (int): Message identifier in the chat specified in from_chat_id.
            disable_notification (Optional[bool]): Sends the message silently.

        Returns:
            Dict[str, Any]: On success, the sent Message is returned.

        Endpoint: forwardMessage
        """
        params: Dict[str, Any] = {
            "chat_id": chat_id,
            "from_chat_id": from_chat_id,
            "message_id": message_id,
        }
        if disable_notification is not None:
            params["disable_notification"] = disable_notification
        return self._request("forwardMessage", params)

    @Handler
    @FilterCommand("forwardmessages")
    def forward_messages(
        self,
        chat_id: int,
        from_chat_id: int,
        message_ids: list,
        disable_notification: Optional[bool] = None,
        protect_content: Optional[bool] = None,
    ) -> Dict[str, Any]:
        """
        Use this method to forward messages.

        Parameters:
            chat_id (int): Unique identifier for the target chat.
            from_chat_id (int): Unique identifier for the chat where the original messages were sent.
            message_ids (list): List of message identifiers to forward.
            disable_notification (Optional[bool]): Sends the messages silently.
            protect_content (Optional[bool]): Protects forwarded messages from being forwarded or saved.

        Returns:
            Dict[str, Any]: On success, an array of sent Message objects is returned.

        Endpoint: forwardMessages
        """
        params: Dict[str, Any] = {
            "chat_id": chat_id,
            "from_chat_id": from_chat_id,
            "message_ids": json.dumps(message_ids),
        }
        if disable_notification is not None:
            params["disable_notification"] = disable_notification
        if protect_content is not None:
            params["protect_content"] = protect_content
        return self._request("forwardMessages", params)

    @Handler
    @FilterCommand("copymessage")
    def copy_message(
        self,
        chat_id: int,
        from_chat_id: int,
        message_id: int,
        caption: Optional[str] = None,
        parse_mode: Optional[str] = None,
        caption_entities: Optional[list] = None,
        disable_notification: Optional[bool] = None,
        reply_to_message_id: Optional[int] = None,
        reply_markup: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, Any]:
        """
        Use this method to copy messages of any kind.

        Parameters:
            chat_id (int): Unique identifier for the target chat.
            from_chat_id (int): Unique identifier for the chat where the original message was sent.
            message_id (int): Message identifier in the chat specified in from_chat_id.
            caption (Optional[str]): New caption for media, 0-1024 characters.
            parse_mode (Optional[str]): Mode for parsing entities in the new caption.
            caption_entities (Optional[list]): List of special entities for the new caption.
            disable_notification (Optional[bool]): Sends the message silently.
            reply_to_message_id (Optional[int]): If the message is a reply, the original message ID.
            reply_markup (Optional[Dict[str, Any]]): Additional interface options.

        Returns:
            Dict[str, Any]: On success the MessageId of the sent message is returned.

        Endpoint: copyMessage
        """
        params: Dict[str, Any] = {
            "chat_id": chat_id,
            "from_chat_id": from_chat_id,
            "message_id": message_id,
        }
        if caption:
            params["caption"] = caption
        if parse_mode:
            params["parse_mode"] = parse_mode
        if caption_entities:
            params["caption_entities"] = json.dumps(caption_entities)
        if disable_notification is not None:
            params["disable_notification"] = disable_notification
        if reply_to_message_id:
            params["reply_to_message_id"] = reply_to_message_id
        if reply_markup:
            params["reply_markup"] = json.dumps(reply_markup)
        return self._request("copyMessage", params)

    @Handler
    @FilterCommand("copymessages")
    def copy_messages(
        self,
        chat_id: int,
        from_chat_id: int,
        message_ids: list,
        disable_notification: Optional[bool] = None,
        protect_content: Optional[bool] = None,
        reply_to_message_id: Optional[int] = None,
    ) -> Dict[str, Any]:
        """
        Use this method to copy messages.

        Parameters:
            chat_id (int): Unique identifier for the target chat.
            from_chat_id (int): Unique identifier for the chat where the original messages were sent.
            message_ids (list): List of message identifiers to copy.
            disable_notification (Optional[bool]): Sends the messages silently.
            protect_content (Optional[bool]): Protects copied messages from being forwarded or saved.
            reply_to_message_id (Optional[int]): If messages are replies, ID of the original message.

        Returns:
            Dict[str, Any]: On success, an array of MessageId objects is returned.

        Endpoint: copyMessages
        """
        params: Dict[str, Any] = {
            "chat_id": chat_id,
            "from_chat_id": from_chat_id,
            "message_ids": json.dumps(message_ids),
        }
        if disable_notification is not None:
            params["disable_notification"] = disable_notification
        if protect_content is not None:
            params["protect_content"] = protect_content
        if reply_to_message_id:
            params["reply_to_message_id"] = reply_to_message_id
        return self._request("copyMessages", params)

    @Handler
    @FilterCommand("sendphoto")
    def send_photo(
        self,
        chat_id: int,
        photo: str,
        caption: Optional[str] = None,
        parse_mode: Optional[str] = None,
        caption_entities: Optional[list] = None,
        disable_notification: Optional[bool] = None,
        reply_to_message_id: Optional[int] = None,
        reply_markup: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, Any]:
        """
        Use this method to send photos.

        Parameters:
            chat_id (int): Unique identifier for the target chat.
            photo (str): Photo to send. Pass a file_id as String to send a photo that exists on the Telegram servers or URL or a file to be uploaded.
            caption (Optional[str]): Photo caption (0-1024 characters).
            parse_mode (Optional[str]): Mode for parsing entities in the caption.
            caption_entities (Optional[list]): List of special entities in the caption.
            disable_notification (Optional[bool]): Whether to send silently.
            reply_to_message_id (Optional[int]): If the message is a reply, ID of the original message.
            reply_markup (Optional[Dict[str, Any]]): Additional interface options.

        Returns:
            Dict[str, Any]: On success, the sent Message is returned.

        Endpoint: sendPhoto
        """
        params: Dict[str, Any] = {
            "chat_id": chat_id,
            "photo": photo,
        }
        if caption:
            params["caption"] = caption
        if parse_mode:
            params["parse_mode"] = parse_mode
        if caption_entities:
            params["caption_entities"] = json.dumps(caption_entities)
        if disable_notification is not None:
            params["disable_notification"] = disable_notification
        if reply_to_message_id:
            params["reply_to_message_id"] = reply_to_message_id
        if reply_markup:
            params["reply_markup"] = json.dumps(reply_markup)

        return self._request("sendPhoto", params)

    @Handler
    @FilterCommand("sendaudio")
    def send_audio(
        self,
        chat_id: int,
        audio: str,
        caption: Optional[str] = None,
        parse_mode: Optional[str] = None,
        caption_entities: Optional[list] = None,
        duration: Optional[int] = None,
        performer: Optional[str] = None,
        title: Optional[str] = None,
        thumb: Optional[str] = None,
        disable_notification: Optional[bool] = None,
        reply_to_message_id: Optional[int] = None,
        reply_markup: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, Any]:
        """
        Use this method to send audio files, if you want Telegram clients to display the file as a playable audio.

        Parameters:
            chat_id (int): Unique identifier for the target chat.
            audio (str): Audio file to send. Pass a file_id or URL or upload file.
            caption (Optional[str]): Audio caption.
            parse_mode (Optional[str]): Mode for parsing entities in caption.
            caption_entities (Optional[list]): List of special entities in caption.
            duration (Optional[int]): Duration of the audio in seconds.
            performer (Optional[str]): Performer.
            title (Optional[str]): Track name.
            thumb (Optional[str]): Thumbnail file.
            disable_notification (Optional[bool]): Send silently.
            reply_to_message_id (Optional[int]): If reply.
            reply_markup (Optional[Dict[str, Any]]): Additional interface options.

        Returns:
            Dict[str, Any]: On success, the sent Message is returned.

        Endpoint: sendAudio
        """
        params = {
            "chat_id": chat_id,
            "audio": audio,
        }
        if caption:
            params["caption"] = caption
        if parse_mode:
            params["parse_mode"] = parse_mode
        if caption_entities:
            params["caption_entities"] = json.dumps(caption_entities)
        if duration is not None:
            params["duration"] = duration
        if performer:
            params["performer"] = performer
        if title:
            params["title"] = title
        if thumb:
            params["thumb"] = thumb
        if disable_notification is not None:
            params["disable_notification"] = disable_notification
        if reply_to_message_id:
            params["reply_to_message_id"] = reply_to_message_id
        if reply_markup:
            params["reply_markup"] = json.dumps(reply_markup)

        return self._request("sendAudio", params)

    @Handler
    @FilterCommand("senddocument")
    def send_document(
        self,
        chat_id: int,
        document: str,
        thumb: Optional[str] = None,
        caption: Optional[str] = None,
        parse_mode: Optional[str] = None,
        caption_entities: Optional[list] = None,
        disable_content_type_detection: Optional[bool] = None,
        disable_notification: Optional[bool] = None,
        reply_to_message_id: Optional[int] = None,
        allow_sending_without_reply: Optional[bool] = None,
        reply_markup: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, Any]:
        """
        Use this method to send general files.

        Parameters:
            chat_id (int): Unique identifier for the target chat.
            document (str): File to send. Use file_id, URL, or upload.
            thumb (Optional[str]): Thumbnail file.
            caption (Optional[str]): Document caption.
            parse_mode (Optional[str]): Mode for parsing entities in caption.
            caption_entities (Optional[list]): List of special entities in caption.
            disable_content_type_detection (Optional[bool]): Disables automatic server-side content type detection.
            disable_notification (Optional[bool]): Send silently.
            reply_to_message_id (Optional[int]): If message is a reply.
            allow_sending_without_reply (Optional[bool]): Send message even if the specified replied-to message is not found.
            reply_markup (Optional[Dict[str, Any]]): Additional interface options.

        Returns:
            Dict[str, Any]: On success, the sent Message is returned.

        Endpoint: sendDocument
        """
        params = {
            "chat_id": chat_id,
            "document": document,
        }
        if thumb:
            params["thumb"] = thumb
        if caption:
            params["caption"] = caption
        if parse_mode:
            params["parse_mode"] = parse_mode
        if caption_entities:
            params["caption_entities"] = json.dumps(caption_entities)
        if disable_content_type_detection is not None:
            params["disable_content_type_detection"] = disable_content_type_detection
        if disable_notification is not None:
            params["disable_notification"] = disable_notification
        if reply_to_message_id:
            params["reply_to_message_id"] = reply_to_message_id
        if allow_sending_without_reply is not None:
            params["allow_sending_without_reply"] = allow_sending_without_reply
        if reply_markup:
            params["reply_markup"] = json.dumps(reply_markup)

        return self._request("sendDocument", params)

    @Handler
    @FilterCommand("sendvideo")
    def send_video(
        self,
        chat_id: int,
        video: str,
        duration: Optional[int] = None,
        width: Optional[int] = None,
        height: Optional[int] = None,
        thumb: Optional[str] = None,
        caption: Optional[str] = None,
        parse_mode: Optional[str] = None,
        caption_entities: Optional[list] = None,
        supports_streaming: Optional[bool] = None,
        disable_notification: Optional[bool] = None,
        reply_to_message_id: Optional[int] = None,
        allow_sending_without_reply: Optional[bool] = None,
        reply_markup: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, Any]:
        """
        Use this method to send video files.

        Parameters:
            chat_id (int): Unique identifier for the target chat.
            video (str): Video to send. Use file_id, URL, or upload.
            duration (Optional[int]): Duration of sent video in seconds.
            width (Optional[int]): Video width.
            height (Optional[int]): Video height.
            thumb (Optional[str]): Thumbnail file.
            caption (Optional[str]): Video caption.
            parse_mode (Optional[str]): Mode for parsing entities in caption.
            caption_entities (Optional[list]): List of special entities in caption.
            supports_streaming (Optional[bool]): Pass True if the uploaded video is suitable for streaming.
            disable_notification (Optional[bool]): Send silently.
            reply_to_message_id (Optional[int]): If reply.
            allow_sending_without_reply (Optional[bool]): Send message even if reply message not found.
            reply_markup (Optional[Dict[str, Any]]): Additional interface options.

        Returns:
            Dict[str, Any]: On success, the sent Message is returned.

        Endpoint: sendVideo
        """
        params = {
            "chat_id": chat_id,
            "video": video,
        }
        if duration is not None:
            params["duration"] = duration
        if width is not None:
            params["width"] = width
        if height is not None:
            params["height"] = height
        if thumb:
            params["thumb"] = thumb
        if caption:
            params["caption"] = caption
        if parse_mode:
            params["parse_mode"] = parse_mode
        if caption_entities:
            params["caption_entities"] = json.dumps(caption_entities)
        if supports_streaming is not None:
            params["supports_streaming"] = supports_streaming
        if disable_notification is not None:
            params["disable_notification"] = disable_notification
        if reply_to_message_id:
            params["reply_to_message_id"] = reply_to_message_id
        if allow_sending_without_reply is not None:
            params["allow_sending_without_reply"] = allow_sending_without_reply
        if reply_markup:
            params["reply_markup"] = json.dumps(reply_markup)

        return self._request("sendVideo", params)

    @Handler
    @FilterCommand("sendanimation")
    def send_animation(
        self,
        chat_id: int,
        animation: str,
        duration: Optional[int] = None,
        width: Optional[int] = None,
        height: Optional[int] = None,
        thumb: Optional[str] = None,
        caption: Optional[str] = None,
        parse_mode: Optional[str] = None,
        caption_entities: Optional[list] = None,
        disable_notification: Optional[bool] = None,
        reply_to_message_id: Optional[int] = None,
        allow_sending_without_reply: Optional[bool] = None,
        reply_markup: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, Any]:
        """
        Use this method to send animation files (GIF or H.264/MPEG-4 AVC video without sound).

        See https://core.telegram.org/bots/api#sendanimation for details.
        """
        params = {
            "chat_id": chat_id,
            "animation": animation,
        }
        if duration is not None:
            params["duration"] = duration
        if width is not None:
            params["width"] = width
        if height is not None:
            params["height"] = height
        if thumb:
            params["thumb"] = thumb
        if caption:
            params["caption"] = caption
        if parse_mode:
            params["parse_mode"] = parse_mode
        if caption_entities:
            params["caption_entities"] = json.dumps(caption_entities)
        if disable_notification is not None:
            params["disable_notification"] = disable_notification
        if reply_to_message_id:
            params["reply_to_message_id"] = reply_to_message_id
        if allow_sending_without_reply is not None:
            params["allow_sending_without_reply"] = allow_sending_without_reply
        if reply_markup:
            params["reply_markup"] = json.dumps(reply_markup)

        return self._request("sendAnimation", params)

    @Handler
    @FilterCommand("sendvoice")
    def send_voice(
        self,
        chat_id: int,
        voice: str,
        caption: Optional[str] = None,
        parse_mode: Optional[str] = None,
        caption_entities: Optional[list] = None,
        duration: Optional[int] = None,
        disable_notification: Optional[bool] = None,
        reply_to_message_id: Optional[int] = None,
        allow_sending_without_reply: Optional[bool] = None,
        reply_markup: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, Any]:
        """
        Use this method to send audio files as voice messages.

        See https://core.telegram.org/bots/api#sendvoice for details.
        """
        params = {
            "chat_id": chat_id,
            "voice": voice,
        }
        if caption:
            params["caption"] = caption
        if parse_mode:
            params["parse_mode"] = parse_mode
        if caption_entities:
            params["caption_entities"] = json.dumps(caption_entities)
        if duration is not None:
            params["duration"] = duration
        if disable_notification is not None:
            params["disable_notification"] = disable_notification
        if reply_to_message_id:
            params["reply_to_message_id"] = reply_to_message_id
        if allow_sending_without_reply is not None:
            params["allow_sending_without_reply"] = allow_sending_without_reply
        if reply_markup:
            params["reply_markup"] = json.dumps(reply_markup)

        return self._request("sendVoice", params)

    @Handler
    @FilterCommand("sendvideonote")
    def send_video_note(
        self,
        chat_id: int,
        video_note: str,
        duration: Optional[int] = None,
        length: Optional[int] = None,
        thumb: Optional[str] = None,
        disable_notification: Optional[bool] = None,
        reply_to_message_id: Optional[int] = None,
        allow_sending_without_reply: Optional[bool] = None,
        reply_markup: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, Any]:
        """
        Use this method to send video messages.

        See https://core.telegram.org/bots/api#sendvideonote for details.
        """
        params = {
            "chat_id": chat_id,
            "video_note": video_note,
        }
        if duration is not None:
            params["duration"] = duration
        if length is not None:
            params["length"] = length
        if thumb:
            params["thumb"] = thumb
        if disable_notification is not None:
            params["disable_notification"] = disable_notification
        if reply_to_message_id:
            params["reply_to_message_id"] = reply_to_message_id
        if allow_sending_without_reply is not None:
            params["allow_sending_without_reply"] = allow_sending_without_reply
        if reply_markup:
            params["reply_markup"] = json.dumps(reply_markup)

        return self._request("sendVideoNote", params)

    @Handler
    @FilterCommand("sendpaidmedia")
    def send_paid_media(
        self,
        chat_id: int,
        media: Dict[str, Any],
        disable_notification: Optional[bool] = None,
        protect_content: Optional[bool] = None,
        reply_to_message_id: Optional[int] = None,
        allow_sending_without_reply: Optional[bool] = None,
        reply_markup: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, Any]:
        """
        Use this method to send paid media messages.

        Parameters:
            chat_id (int): Unique identifier for target chat.
            media (Dict[str, Any]): A JSON-serialized object for paid media to send.
            disable_notification (Optional[bool]): Sends message silently.
            protect_content (Optional[bool]): Protects content from forwarding/saving.
            reply_to_message_id (Optional[int]): If the message is a reply.
            allow_sending_without_reply (Optional[bool]): Send even if reply not found.
            reply_markup (Optional[Dict[str, Any]]): Additional interface options.

        Returns:
            Dict[str, Any]: On success, the sent Message is returned.

        Endpoint: sendPaidMedia
        """
        params = {
            "chat_id": chat_id,
            "media": json.dumps(media),
        }
        if disable_notification is not None:
            params["disable_notification"] = disable_notification
        if protect_content is not None:
            params["protect_content"] = protect_content
        if reply_to_message_id is not None:
            params["reply_to_message_id"] = reply_to_message_id
        if allow_sending_without_reply is not None:
            params["allow_sending_without_reply"] = allow_sending_without_reply
        if reply_markup:
            params["reply_markup"] = json.dumps(reply_markup)

        return self._request("sendPaidMedia", params)

    @Handler
    @FilterCommand("sendmediagroup")
    def send_media_group(
        self,
        chat_id: int,
        media: list,
        disable_notification: Optional[bool] = None,
        protect_content: Optional[bool] = None,
        reply_to_message_id: Optional[int] = None,
        allow_sending_without_reply: Optional[bool] = None,
    ) -> Dict[str, Any]:
        """
        Use this method to send a group of photos or videos as an album.

        Parameters:
            chat_id (int): Unique identifier for target chat.
            media (list): A JSON-serialized array describing messages to be sent, items must be of type InputMediaPhoto or InputMediaVideo.
            disable_notification (Optional[bool]): Sends messages silently.
            protect_content (Optional[bool]): Protects messages against forwarding/saving.
            reply_to_message_id (Optional[int]): If messages are replies.
            allow_sending_without_reply (Optional[bool]): Send even if reply not found.

        Returns:
            Dict[str, Any]: On success, an array of the sent Messages is returned.

        Endpoint: sendMediaGroup
        """
        params = {
            "chat_id": chat_id,
            "media": json.dumps(media),
        }
        if disable_notification is not None:
            params["disable_notification"] = disable_notification
        if protect_content is not None:
            params["protect_content"] = protect_content
        if reply_to_message_id is not None:
            params["reply_to_message_id"] = reply_to_message_id
        if allow_sending_without_reply is not None:
            params["allow_sending_without_reply"] = allow_sending_without_reply

        return self._request("sendMediaGroup", params)

    @Handler
    @FilterCommand("sendlocation")
    def send_location(
        self,
        chat_id: int,
        latitude: float,
        longitude: float,
        horizontal_accuracy: Optional[float] = None,
        live_period: Optional[int] = None,
        heading: Optional[int] = None,
        proximity_alert_radius: Optional[int] = None,
        disable_notification: Optional[bool] = None,
        reply_to_message_id: Optional[int] = None,
        allow_sending_without_reply: Optional[bool] = None,
        reply_markup: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, Any]:
        """
        Use this method to send point on the map.

        Parameters:
            chat_id (int): Unique identifier for target chat.
            latitude (float): Latitude of location.
            longitude (float): Longitude of location.
            horizontal_accuracy (Optional[float]): The radius of uncertainty for the location, measured in meters.
            live_period (Optional[int]): Period in seconds for which the location will be updated.
            heading (Optional[int]): The direction of movement, in degrees.
            proximity_alert_radius (Optional[int]): The maximum distance for proximity alerts.
            disable_notification (Optional[bool]): Sends message silently.
            reply_to_message_id (Optional[int]): If reply.
            allow_sending_without_reply (Optional[bool]): Send even if reply not found.
            reply_markup (Optional[Dict[str, Any]]): Additional interface options.

        Returns:
            Dict[str, Any]: On success, the sent Message is returned.

        Endpoint: sendLocation
        """
        params = {
            "chat_id": chat_id,
            "latitude": latitude,
            "longitude": longitude,
        }
        if horizontal_accuracy is not None:
            params["horizontal_accuracy"] = horizontal_accuracy
        if live_period is not None:
            params["live_period"] = live_period
        if heading is not None:
            params["heading"] = heading
        if proximity_alert_radius is not None:
            params["proximity_alert_radius"] = proximity_alert_radius
        if disable_notification is not None:
            params["disable_notification"] = disable_notification
        if reply_to_message_id is not None:
            params["reply_to_message_id"] = reply_to_message_id
        if allow_sending_without_reply is not None:
            params["allow_sending_without_reply"] = allow_sending_without_reply
        if reply_markup:
            params["reply_markup"] = json.dumps(reply_markup)

        return self._request("sendLocation", params)

    @Handler
    @FilterCommand("sendvenue")
    def send_venue(
        self,
        chat_id: int,
        latitude: float,
        longitude: float,
        title: str,
        address: str,
        foursquare_id: Optional[str] = None,
        foursquare_type: Optional[str] = None,
        google_place_id: Optional[str] = None,
        google_place_type: Optional[str] = None,
        disable_notification: Optional[bool] = None,
        reply_to_message_id: Optional[int] = None,
        allow_sending_without_reply: Optional[bool] = None,
        reply_markup: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, Any]:
        """
        Use this method to send information about a venue.

        Parameters:
            chat_id (int): Unique identifier for the target chat.
            latitude (float): Latitude of the venue.
            longitude (float): Longitude of the venue.
            title (str): Name of the venue.
            address (str): Address of the venue.
            foursquare_id (Optional[str]): Foursquare identifier of the venue.
            foursquare_type (Optional[str]): Foursquare type of the venue.
            google_place_id (Optional[str]): Google Places identifier of the venue.
            google_place_type (Optional[str]): Google Places type of the venue.
            disable_notification (Optional[bool]): Send silently.
            reply_to_message_id (Optional[int]): If reply.
            allow_sending_without_reply (Optional[bool]): Send even if reply not found.
            reply_markup (Optional[Dict[str, Any]]): Additional interface options.

        Returns:
            Dict[str, Any]: On success, the sent Message is returned.

        Endpoint: sendVenue
        """
        params = {
            "chat_id": chat_id,
            "latitude": latitude,
            "longitude": longitude,
            "title": title,
            "address": address,
        }
        if foursquare_id:
            params["foursquare_id"] = foursquare_id
        if foursquare_type:
            params["foursquare_type"] = foursquare_type
        if google_place_id:
            params["google_place_id"] = google_place_id
        if google_place_type:
            params["google_place_type"] = google_place_type
        if disable_notification is not None:
            params["disable_notification"] = disable_notification
        if reply_to_message_id is not None:
            params["reply_to_message_id"] = reply_to_message_id
        if allow_sending_without_reply is not None:
            params["allow_sending_without_reply"] = allow_sending_without_reply
        if reply_markup:
            params["reply_markup"] = json.dumps(reply_markup)

        return self._request("sendVenue", params)

    @Handler
    @FilterCommand("sendcontact")
    def send_contact(
        self,
        chat_id: int,
        phone_number: str,
        first_name: str,
        last_name: Optional[str] = None,
        vcard: Optional[str] = None,
        disable_notification: Optional[bool] = None,
        reply_to_message_id: Optional[int] = None,
        allow_sending_without_reply: Optional[bool] = None,
        reply_markup: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, Any]:
        """
        Use this method to send phone contacts.

        Parameters:
            chat_id (int): Unique identifier for target chat.
            phone_number (str): Contact's phone number.
            first_name (str): Contact's first name.
            last_name (Optional[str]): Contact's last name.
            vcard (Optional[str]): Additional data about the contact in vCard format.
            disable_notification (Optional[bool]): Send silently.
            reply_to_message_id (Optional[int]): If reply.
            allow_sending_without_reply (Optional[bool]): Send even if reply not found.
            reply_markup (Optional[Dict[str, Any]]): Additional options.

        Returns:
            Dict[str, Any]: On success, the sent Message is returned.

        Endpoint: sendContact
        """
        params = {
            "chat_id": chat_id,
            "phone_number": phone_number,
            "first_name": first_name,
        }
        if last_name:
            params["last_name"] = last_name
        if vcard:
            params["vcard"] = vcard
        if disable_notification is not None:
            params["disable_notification"] = disable_notification
        if reply_to_message_id is not None:
            params["reply_to_message_id"] = reply_to_message_id
        if allow_sending_without_reply is not None:
            params["allow_sending_without_reply"] = allow_sending_without_reply
        if reply_markup:
            params["reply_markup"] = json.dumps(reply_markup)

        return self._request("sendContact", params)

    @Handler
    @FilterCommand("sendpoll")
    def send_poll(
        self,
        chat_id: int,
        question: str,
        options: list,
        is_anonymous: Optional[bool] = True,
        type: Optional[str] = "regular",
        allows_multiple_answers: Optional[bool] = False,
        correct_option_id: Optional[int] = None,
        explanation: Optional[str] = None,
        explanation_parse_mode: Optional[str] = None,
        open_period: Optional[int] = None,
        close_date: Optional[int] = None,
        is_closed: Optional[bool] = False,
        disable_notification: Optional[bool] = None,
        reply_to_message_id: Optional[int] = None,
        allow_sending_without_reply: Optional[bool] = None,
        reply_markup: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, Any]:
        """
        Use this method to send a native poll.

        Parameters:
            chat_id (int): Unique identifier for target chat.
            question (str): Poll question.
            options (list): List of answer options, 2-10 strings.
            is_anonymous (Optional[bool]): True for anonymous poll.
            type (Optional[str]): Poll type: 'regular' or 'quiz'.
            allows_multiple_answers (Optional[bool]): True if multiple answers are allowed.
            correct_option_id (Optional[int]): 0-based identifier of the correct answer (for quiz).
            explanation (Optional[str]): Text shown when user chooses wrong answer or after poll ends.
            explanation_parse_mode (Optional[str]): Parsing mode for explanation text.
            open_period (Optional[int]): Amount of time poll is active after creation, in seconds.
            close_date (Optional[int]): Point in time when poll will be automatically closed (Unix timestamp).
            is_closed (Optional[bool]): True if the poll needs to be closed.
            disable_notification (Optional[bool]): Send silently.
            reply_to_message_id (Optional[int]): If reply.
            allow_sending_without_reply (Optional[bool]): Send even if reply not found.
            reply_markup (Optional[Dict[str, Any]]): Additional interface options.

        Returns:
            Dict[str, Any]: On success, the sent Message is returned.

        Endpoint: sendPoll
        """
        params = {
            "chat_id": chat_id,
            "question": question,
            "options": json.dumps(options),
        }
        if is_anonymous is not None:
            params["is_anonymous"] = is_anonymous
        if type:
            params["type"] = type
        if allows_multiple_answers is not None:
            params["allows_multiple_answers"] = allows_multiple_answers
        if correct_option_id is not None:
            params["correct_option_id"] = correct_option_id
        if explanation:
            params["explanation"] = explanation
        if explanation_parse_mode:
            params["explanation_parse_mode"] = explanation_parse_mode
        if open_period is not None:
            params["open_period"] = open_period
        if close_date is not None:
            params["close_date"] = close_date
        if is_closed is not None:
            params["is_closed"] = is_closed
        if disable_notification is not None:
            params["disable_notification"] = disable_notification
        if reply_to_message_id is not None:
            params["reply_to_message_id"] = reply_to_message_id
        if allow_sending_without_reply is not None:
            params["allow_sending_without_reply"] = allow_sending_without_reply
        if reply_markup:
            params["reply_markup"] = json.dumps(reply_markup)

        return self._request("sendPoll", params)

    @Handler
    @FilterCommand("sendchecklist")
    def send_checklist(
        self,
        chat_id: int,
        question: str,
        options: list,
        is_anonymous: Optional[bool] = True,
        allows_multiple_answers: Optional[bool] = False,
        disable_notification: Optional[bool] = None,
        reply_to_message_id: Optional[int] = None,
        allow_sending_without_reply: Optional[bool] = None,
        reply_markup: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, Any]:
        """
        Use this method to send checklist polls (like sendPoll but checklist style).

        Parameters:
            chat_id (int): Unique identifier of the target chat.
            question (str): Poll question.
            options (list): List of answer options, 2-10 strings.
            is_anonymous (Optional[bool]): True for anonymous poll.
            allows_multiple_answers (Optional[bool]): True if multiple answers are allowed.
            disable_notification (Optional[bool]): Send silently.
            reply_to_message_id (Optional[int]): If replying.
            allow_sending_without_reply (Optional[bool]): Send even if reply not found.
            reply_markup (Optional[Dict[str, Any]]): Additional options.

        Returns:
            Dict[str, Any]: On success, the sent Message is returned.

        Endpoint: sendChecklist
        """
        params = {
            "chat_id": chat_id,
            "question": question,
            "options": json.dumps(options),
        }
        if is_anonymous is not None:
            params["is_anonymous"] = is_anonymous
        if allows_multiple_answers is not None:
            params["allows_multiple_answers"] = allows_multiple_answers
        if disable_notification is not None:
            params["disable_notification"] = disable_notification
        if reply_to_message_id is not None:
            params["reply_to_message_id"] = reply_to_message_id
        if allow_sending_without_reply is not None:
            params["allow_sending_without_reply"] = allow_sending_without_reply
        if reply_markup:
            params["reply_markup"] = json.dumps(reply_markup)

        return self._request("sendChecklist", params)

    @Handler
    @FilterCommand("senddice")
    def send_dice(
        self,
        chat_id: int,
        emoji: Optional[str] = None,
        disable_notification: Optional[bool] = None,
        reply_to_message_id: Optional[int] = None,
        allow_sending_without_reply: Optional[bool] = None,
        reply_markup: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, Any]:
        """
        Use this method to send animated emoji that will display a random value.

        Parameters:
            chat_id (int): Unique identifier for target chat.
            emoji (Optional[str]): Emoji on which the dice throw animation is based. Defaults to 🎲.
            disable_notification (Optional[bool]): Send silently.
            reply_to_message_id (Optional[int]): If reply.
            allow_sending_without_reply (Optional[bool]): Send even if reply not found.
            reply_markup (Optional[Dict[str, Any]]): Additional interface options.

        Returns:
            Dict[str, Any]: On success, the sent Message is returned.

        Endpoint: sendDice
        """
        params: Dict[str, Any] = {
            "chat_id": chat_id,
        }
        if emoji:
            params["emoji"] = emoji
        if disable_notification is not None:
            params["disable_notification"] = disable_notification
        if reply_to_message_id is not None:
            params["reply_to_message_id"] = reply_to_message_id
        if allow_sending_without_reply is not None:
            params["allow_sending_without_reply"] = allow_sending_without_reply
        if reply_markup:
            params["reply_markup"] = json.dumps(reply_markup)

        return self._request("sendDice", params)

    @Handler
    @FilterCommand("sendchataction")
    def send_chat_action(
        self,
        chat_id: int,
        action: str,
    ) -> Dict[str, Any]:
        """
        Use this method to tell the user that something is happening on the bot's side.

        Parameters:
            chat_id (int): Unique identifier for the target chat.
            action (str): Type of action to broadcast. Choose one of:
                'typing', 'upload_photo', 'record_video', 'upload_video',
                'record_voice', 'upload_voice', 'upload_document', 'choose_sticker',
                'find_location', 'record_video_note', 'upload_video_note'

        Returns:
            Dict[str, Any]: Returns True on success.

        Endpoint: sendChatAction
        """
        params: Dict[str, Any] = {
            "chat_id": chat_id,
            "action": action,
        }
        return self._request("sendChatAction", params)

    @Handler
    @FilterCommand("setmessagereaction")
    def set_message_reaction(
        self,
        chat_id: int,
        message_id: int,
        emoji: Optional[str] = None,
        is_anonymous: Optional[bool] = None,
    ) -> Dict[str, Any]:
        """
        Use this method to set a reaction on a message.

        Parameters:
            chat_id (int): Unique identifier for the target chat.
            message_id (int): Identifier of the message.
            emoji (Optional[str]): Emoji to set as reaction.
            is_anonymous (Optional[bool]): True if reaction is anonymous.

        Returns:
            Dict[str, Any]: Returns True on success.

        Endpoint: setMessageReaction
        """
        params: Dict[str, Any] = {
            "chat_id": chat_id,
            "message_id": message_id,
        }
        if emoji:
            params["emoji"] = emoji
        if is_anonymous is not None:
            params["is_anonymous"] = is_anonymous
        return self._request("setMessageReaction", params)

    @Handler
    @FilterCommand("getuserprofilephotos")
    def get_user_profile_photos(
        self,
        user_id: int,
        offset: Optional[int] = None,
        limit: Optional[int] = None,
    ) -> Dict[str, Any]:
        """
        Use this method to get a list of profile pictures for a user.

        Parameters:
            user_id (int): Unique identifier of the target user.
            offset (Optional[int]): Sequential number of the first photo to return.
            limit (Optional[int]): Limits the number of photos to be retrieved (1-100).

        Returns:
            Dict[str, Any]: On success, returns a UserProfilePhotos object.

        Endpoint: getUserProfilePhotos
        """
        params = {
            "user_id": user_id,
        }
        if offset is not None:
            params["offset"] = offset
        if limit is not None:
            params["limit"] = limit
        return self._request("getUserProfilePhotos", params)

    @Handler
    @FilterCommand("setuseremojistatus")
    def set_user_emoji_status(
        self,
        emoji_status_custom_emoji_id: str,
        text: Optional[str] = None,
        expires_date: Optional[int] = None,
    ) -> Dict[str, Any]:
        """
        Use this method to set the emoji status of the current user.

        Parameters:
            emoji_status_custom_emoji_id (str): Unique identifier of the custom emoji.
            text (Optional[str]): Text to accompany the emoji status.
            expires_date (Optional[int]): Point in time when the status will expire, Unix timestamp.

        Returns:
            Dict[str, Any]: Returns True on success.

        Endpoint: setUserEmojiStatus
        """
        params: Dict[str, Any] = {
            "emoji_status_custom_emoji_id": emoji_status_custom_emoji_id,
        }
        if text:
            params["text"] = text
        if expires_date:
            params["expires_date"] = expires_date
        return self._request("setUserEmojiStatus", params)

    @Handler
    @FilterCommand("getfile")
    def get_file(
        self,
        file_id: str,
    ) -> Dict[str, Any]:
        """
        Use this method to get basic info about a file and prepare it for downloading.

        Parameters:
            file_id (str): File identifier to get info about.

        Returns:
            Dict[str, Any]: On success, a File object is returned.

        Endpoint: getFile
        """
        params = {
            "file_id": file_id,
        }
        return self._request("getFile", params)

    @Handler
    @FilterCommand("banchatmember")
    def ban_chat_member(
        self,
        chat_id: int,
        user_id: int,
        until_date: Optional[int] = None,
        revoke_messages: Optional[bool] = None,
    ) -> Dict[str, Any]:
        """
        Use this method to ban a user in a group, supergroup or channel.

        Parameters:
            chat_id (int): Unique identifier for the target chat.
            user_id (int): Unique identifier of the target user.
            until_date (Optional[int]): Date when the user will be unbanned (Unix timestamp).
            revoke_messages (Optional[bool]): Pass True to delete all messages from the user.

        Returns:
            Dict[str, Any]: Returns True on success.

        Endpoint: banChatMember
        """
        params = {
            "chat_id": chat_id,
            "user_id": user_id,
        }
        if until_date:
            params["until_date"] = until_date
        if revoke_messages is not None:
            params["revoke_messages"] = revoke_messages
        return self._request("banChatMember", params)

    @Handler
    @FilterCommand("unbanchatmember")
    def unban_chat_member(
        self,
        chat_id: int,
        user_id: int,
        only_if_banned: Optional[bool] = None,
    ) -> Dict[str, Any]:
        """
        Use this method to unban a previously banned user in a group, supergroup or channel.

        Parameters:
            chat_id (int): Unique identifier for the target chat.
            user_id (int): Unique identifier of the target user.
            only_if_banned (Optional[bool]): Do nothing if the user is not banned.

        Returns:
            Dict[str, Any]: Returns True on success.

        Endpoint: unbanChatMember
        """
        params = {
            "chat_id": chat_id,
            "user_id": user_id,
        }
        if only_if_banned is not None:
            params["only_if_banned"] = only_if_banned
        return self._request("unbanChatMember", params)

    @Handler
    @FilterCommand("restrictchatmember")
    def restrict_chat_member(
        self,
        chat_id: int,
        user_id: int,
        permissions: Dict[str, Any],
        until_date: Optional[int] = None,
    ) -> Dict[str, Any]:
        """
        Use this method to restrict a user in a supergroup.

        Parameters:
            chat_id (int): Unique identifier for the target chat.
            user_id (int): Unique identifier of the target user.
            permissions (dict): New user permissions.
            until_date (Optional[int]): Date when restrictions will be lifted (Unix timestamp).

        Returns:
            Dict[str, Any]: Returns True on success.

        Endpoint: restrictChatMember
        """
        params = {
            "chat_id": chat_id,
            "user_id": user_id,
            "permissions": json.dumps(permissions),
        }
        if until_date:
            params["until_date"] = until_date
        return self._request("restrictChatMember", params)

    @Handler
    @FilterCommand("promotechchatmember")
    def promote_chat_member(
        self,
        chat_id: int,
        user_id: int,
        can_change_info: Optional[bool] = None,
        can_post_messages: Optional[bool] = None,
        can_edit_messages: Optional[bool] = None,
        can_delete_messages: Optional[bool] = None,
        can_invite_users: Optional[bool] = None,
        can_restrict_members: Optional[bool] = None,
        can_pin_messages: Optional[bool] = None,
        can_promote_members: Optional[bool] = None,
        can_manage_video_chats: Optional[bool] = None,
        can_manage_chat: Optional[bool] = None,
        can_manage_voice_chats: Optional[bool] = None,
        is_anonymous: Optional[bool] = None,
        can_manage_topics: Optional[bool] = None,
    ) -> Dict[str, Any]:
        """
        Use this method to promote or demote a user in a supergroup or a channel.

        Returns:
            Dict[str, Any]: Returns True on success.

        Endpoint: promoteChatMember
        """
        params = {
            "chat_id": chat_id,
            "user_id": user_id,
        }
        optional_fields = {
            "can_change_info": can_change_info,
            "can_post_messages": can_post_messages,
            "can_edit_messages": can_edit_messages,
            "can_delete_messages": can_delete_messages,
            "can_invite_users": can_invite_users,
            "can_restrict_members": can_restrict_members,
            "can_pin_messages": can_pin_messages,
            "can_promote_members": can_promote_members,
            "can_manage_video_chats": can_manage_video_chats,
            "can_manage_chat": can_manage_chat,
            "can_manage_voice_chats": can_manage_voice_chats,
            "is_anonymous": is_anonymous,
            "can_manage_topics": can_manage_topics,
        }
        for key, value in optional_fields.items():
            if value is not None:
                params[key] = value
        return self._request("promoteChatMember", params)

    @Handler
    @FilterCommand("setchatadministratorcustomtitle")
    def set_chat_administrator_custom_title(
        self, chat_id: int, user_id: int, custom_title: str
    ) -> Dict[str, Any]:
        """
        Use this method to set a custom title for an administrator in a supergroup.

        Parameters:
            chat_id (int): Unique identifier for the target chat.
            user_id (int): Unique identifier of the target user.
            custom_title (str): New custom title for the administrator; 0-16 characters.

        Returns:
            Dict[str, Any]: Returns True on success.

        Endpoint: setChatAdministratorCustomTitle
        """
        params = {
            "chat_id": chat_id,
            "user_id": user_id,
            "custom_title": custom_title,
        }
        return self._request("setChatAdministratorCustomTitle", params)

    @Handler
    @FilterCommand("banchatsenderchat")
    def ban_chat_sender_chat(
        self,
        chat_id: int,
        sender_chat_id: int,
    ) -> Dict[str, Any]:
        """
        Use this method to ban a channel chat in a supergroup or channel.

        Parameters:
            chat_id (int): Unique identifier for the target chat.
            sender_chat_id (int): Unique identifier of the sender chat.

        Returns:
            Dict[str, Any]: Returns True on success.

        Endpoint: banChatSenderChat
        """
        params = {
            "chat_id": chat_id,
            "sender_chat_id": sender_chat_id,
        }
        return self._request("banChatSenderChat", params)

    @Handler
    @FilterCommand("unbanchatsenderchat")
    def unban_chat_sender_chat(
        self,
        chat_id: int,
        sender_chat_id: int,
    ) -> Dict[str, Any]:
        """
        Use this method to unban a previously banned channel chat in a supergroup or channel.

        Parameters:
            chat_id (int): Unique identifier for the target chat.
            sender_chat_id (int): Unique identifier of the sender chat.

        Returns:
            Dict[str, Any]: Returns True on success.

        Endpoint: unbanChatSenderChat
        """
        params = {
            "chat_id": chat_id,
            "sender_chat_id": sender_chat_id,
        }
        return self._request("unbanChatSenderChat", params)

    @Handler
    @FilterCommand("setchatpermissions")
    def set_chat_permissions(
        self, chat_id: int, permissions: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Use this method to set default chat permissions for all members.

        Parameters:
            chat_id (int): Unique identifier for the target chat.
            permissions (dict): New default chat permissions.

        Returns:
            Dict[str, Any]: Returns True on success.

        Endpoint: setChatPermissions
        """
        params = {
            "chat_id": chat_id,
            "permissions": json.dumps(permissions),
        }
        return self._request("setChatPermissions", params)

    @Handler
    @FilterCommand("exportchatinvitelink")
    def export_chat_invite_link(self, chat_id: int) -> Dict[str, Any]:
        """
        Use this method to generate a new primary invite link for a chat.

        Parameters:
            chat_id (int): Unique identifier for the target chat.

        Returns:
            Dict[str, Any]: Returns the new invite link.

        Endpoint: exportChatInviteLink
        """
        params: Dict[str, Any] = {
            "chat_id": chat_id,
        }
        return self._request("exportChatInviteLink", params)

    @Handler
    @FilterCommand("createchatinvitelink")
    def create_chat_invite_link(
        self,
        chat_id: int,
        name: Optional[str] = None,
        expire_date: Optional[int] = None,
        member_limit: Optional[int] = None,
        creates_join_request: Optional[bool] = None,
    ) -> Dict[str, Any]:
        """
        Use this method to create a new invite link for a chat.

        Parameters:
            chat_id (int): Unique identifier for the target chat.
            name (Optional[str]): Invite link name.
            expire_date (Optional[int]): Expiration date (Unix timestamp).
            member_limit (Optional[int]): Maximum number of users.
            creates_join_request (Optional[bool]): True to require join request.

        Returns:
            Dict[str, Any]: Returns the new invite link object.

        Endpoint: createChatInviteLink
        """
        params: Dict[str, Any] = {
            "chat_id": chat_id,
        }
        if name:
            params["name"] = name
        if expire_date:
            params["expire_date"] = expire_date
        if member_limit:
            params["member_limit"] = member_limit
        if creates_join_request is not None:
            params["creates_join_request"] = creates_join_request
        return self._request("createChatInviteLink", params)

    @Handler
    @FilterCommand("editchatinvitelink")
    def edit_chat_invite_link(
        self,
        chat_id: int,
        invite_link: str,
        name: Optional[str] = None,
        expire_date: Optional[int] = None,
        member_limit: Optional[int] = None,
        creates_join_request: Optional[bool] = None,
    ) -> Dict[str, Any]:
        """
        Use this method to edit an invite link for a chat.

        Parameters:
            chat_id (int): Unique identifier for the target chat.
            invite_link (str): The invite link to edit.
            name (Optional[str]): New invite link name.
            expire_date (Optional[int]): New expiration date.
            member_limit (Optional[int]): New member limit.
            creates_join_request (Optional[bool]): New join request flag.

        Returns:
            Dict[str, Any]: Returns the edited invite link object.

        Endpoint: editChatInviteLink
        """
        params: Dict[str, Any] = {
            "chat_id": chat_id,
        }
        if name:
            params["name"] = name
        if expire_date:
            params["expire_date"] = expire_date
        if member_limit:
            params["member_limit"] = member_limit
        if creates_join_request is not None:
            params["creates_join_request"] = creates_join_request
        return self._request("editChatInviteLink", params)

    @Handler
    @FilterCommand("deletechatphoto")
    def delete_chat_photo(
        self,
        chat_id: int,
    ) -> Dict[str, Any]:
        """
        Use this method to delete a chat photo.

        Parameters:
            chat_id (int): Unique identifier for the target chat.

        Returns:
            Dict[str, Any]: Returns True on success.

        Endpoint: deleteChatPhoto
        """
        params: Dict[str, Any] = {
            "chat_id": chat_id,
        }
        return self._request("deleteChatPhoto", params)

    @Handler
    @FilterCommand("setchattitle")
    def set_chat_title(
        self,
        chat_id: int,
        title: str,
    ) -> Dict[str, Any]:
        """
        Use this method to change the chat title.

        Parameters:
            chat_id (int): Unique identifier for the target chat.
            title (str): New chat title, 1-255 characters.

        Returns:
            Dict[str, Any]: Returns True on success.

        Endpoint: setChatTitle
        """
        params = {
            "chat_id": chat_id,
            "title": title,
        }
        return self._request("setChatTitle", params)

    @Handler
    @FilterCommand("setchatdescription")
    def set_chat_description(
        self,
        chat_id: int,
        description: Optional[str] = None,
    ) -> Dict[str, Any]:
        """
        Use this method to change the chat description.

        Parameters:
            chat_id (int): Unique identifier for the target chat.
            description (Optional[str]): New description, 0-255 characters.

        Returns:
            Dict[str, Any]: Returns True on success.

        Endpoint: setChatDescription
        """
        params: Dict[str, Any] = {
            "chat_id": chat_id,
        }
        if description is not None:
            params["description"] = description
        return self._request("setChatDescription", params)

    @Handler
    @FilterCommand("pinchatmessage")
    def pin_chat_message(
        self,
        chat_id: int,
        message_id: int,
        disable_notification: Optional[bool] = None,
    ) -> Dict[str, Any]:
        """
        Use this method to pin a message in a chat.

        Parameters:
            chat_id (int): Unique identifier for the target chat.
            message_id (int): Identifier of the message to pin.
            disable_notification (Optional[bool]): If True, disables notification.

        Returns:
            Dict[str, Any]: Returns True on success.

        Endpoint: pinChatMessage
        """
        params: Dict[str, Any] = {
            "chat_id": chat_id,
            "message_id": message_id,
        }
        if disable_notification is not None:
            params["disable_notification"] = disable_notification
        return self._request("pinChatMessage", params)

    @Handler
    @FilterCommand("unpinchatmessage")
    def unpin_chat_message(
        self,
        chat_id: int,
        message_id: Optional[int] = None,
    ) -> Dict[str, Any]:
        """
        Use this method to unpin a message in a chat.

        Parameters:
            chat_id (int): Unique identifier for the target chat.
            message_id (Optional[int]): Identifier of the message to unpin. If not specified, unpins the most recent pinned message.

        Returns:
            Dict[str, Any]: Returns True on success.

        Endpoint: unpinChatMessage
        """
        params = {
            "chat_id": chat_id,
        }
        if message_id is not None:
            params["message_id"] = message_id
        return self._request("unpinChatMessage", params)

    @Handler
    @FilterCommand("unpinallchatmessages")
    def unpin_all_chat_messages(
        self,
        chat_id: int,
    ) -> Dict[str, Any]:
        """
        Use this method to unpin all messages in a chat.

        Parameters:
            chat_id (int): Unique identifier for the target chat.

        Returns:
            Dict[str, Any]: Returns True on success.

        Endpoint: unpinAllChatMessages
        """
        params = {
            "chat_id": chat_id,
        }
        return self._request("unpinAllChatMessages", params)

    @Handler
    @FilterCommand("leavechat")
    def leave_chat(
        self,
        chat_id: int,
    ) -> Dict[str, Any]:
        """
        Use this method for the bot to leave a group, supergroup or channel.

        Parameters:
            chat_id (int): Unique identifier for the target chat.

        Returns:
            Dict[str, Any]: Returns True on success.

        Endpoint: leaveChat
        """
        params = {
            "chat_id": chat_id,
        }
        return self._request("leaveChat", params)

    @Handler
    @FilterCommand("getchat")
    def get_chat(
        self,
        chat_id: int,
    ) -> Dict[str, Any]:
        """
        Use this method to get up-to-date information about the chat.

        Parameters:
            chat_id (int): Unique identifier for the target chat or username.

        Returns:
            Dict[str, Any]: On success, the Chat object is returned.

        Endpoint: getChat
        """
        params: Dict[str, Any] = {
            "chat_id": chat_id,
        }
        return self._request("getChat", params)

    @Handler
    @FilterCommand("getchatadministrators")
    def get_chat_administrators(
        self,
        chat_id: int,
    ) -> Dict[str, Any]:
        """
        Use this method to get a list of administrators in a chat.

        Parameters:
            chat_id (int): Unique identifier for the target chat.

        Returns:
            Dict[str, Any]: On success, an Array of ChatMember objects that are administrators is returned.

        Endpoint: getChatAdministrators
        """
        params: Dict[str, Any] = {
            "chat_id": chat_id,
        }
        return self._request("getChatAdministrators", params)

    @Handler
    @FilterCommand("getchatmembercount")
    def get_chat_member_count(
        self,
        chat_id: int,
    ) -> Dict[str, Any]:
        """
        Use this method to get the number of members in a chat.

        Parameters:
            chat_id (int): Unique identifier for the target chat.

        Returns:
            Dict[str, Any]: On success, returns the number of chat members.

        Endpoint: getChatMemberCount
        """
        params = {
            "chat_id": chat_id,
        }
        return self._request("getChatMemberCount", params)

    @Handler
    @FilterCommand("getchatmember")
    def get_chat_member(
        self,
        chat_id: int,
        user_id: int,
    ) -> Dict[str, Any]:
        """
        Use this method to get information about a member of a chat.

        Parameters:
            chat_id (int): Unique identifier for the target chat.
            user_id (int): Unique identifier of the target user.

        Returns:
            Dict[str, Any]: On success, a ChatMember object is returned.

        Endpoint: getChatMember
        """
        params = {
            "chat_id": chat_id,
            "user_id": user_id,
        }
        return self._request("getChatMember", params)

    @Handler
    @FilterCommand("deleteMessage")
    def delete_message(
        self,
        chat_id: int,
        message_id: int,
    ) -> Dict[str, Any]:
        """
        Use this method to delete a message, including service messages.

        Parameters:
            chat_id (int): Unique identifier for the target chat.
            message_id (int): Identifier of the message to delete.

        Returns:
            Dict[str, Any]: Returns True on success.

        Endpoint: deleteMessage
        """
        params: Dict[str, Any] = {
            "chat_id": chat_id,
            "message_id": message_id,
        }
        return self._request("deleteMessage", params)

    @Handler
    @FilterCommand("editmessagetext")
    def edit_message_text(
        self,
        chat_id: int,
        message_id: int,
        text: str,
        parse_mode: Optional[str] = None,
        disable_web_page_preview: Optional[bool] = None,
        reply_markup: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, Any]:
        """
        Use this method to edit text and game messages.

        Parameters:
            chat_id (int): Unique identifier for the target chat.
            message_id (int): Identifier of the message to edit.
            text (str): New text of the message.
            parse_mode (Optional[str]): Mode for parsing entities.
            disable_web_page_preview (Optional[bool]): Disables link previews.
            reply_markup (Optional[Dict[str, Any]]): New inline keyboard.

        Returns:
            Dict[str, Any]: On success, the edited Message is returned.

        Endpoint: editMessageText
        """
        params = {
            "chat_id": chat_id,
            "message_id": message_id,
            "text": text,
        }
        if parse_mode:
            params["parse_mode"] = parse_mode
        if disable_web_page_preview is not None:
            params["disable_web_page_preview"] = disable_web_page_preview
        if reply_markup:
            params["reply_markup"] = json.dumps(reply_markup)
        return self._request("editMessageText", params)

    @Handler
    @FilterCommand("editmessagecaption")
    def edit_message_caption(
        self,
        chat_id: int,
        message_id: int,
        caption: Optional[str] = None,
        parse_mode: Optional[str] = None,
        caption_entities: Optional[list] = None,
        reply_markup: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, Any]:
        """
        Use this method to edit captions of messages.

        Parameters:
            chat_id (int): Unique identifier for the target chat.
            message_id (int): Identifier of the message to edit.
            caption (Optional[str]): New caption, 0-1024 characters.
            parse_mode (Optional[str]): Mode for parsing entities.
            caption_entities (Optional[list]): List of special entities in caption.
            reply_markup (Optional[Dict[str, Any]]): New inline keyboard.

        Returns:
            Dict[str, Any]: On success, the edited Message is returned.

        Endpoint: editMessageCaption
        """
        params: Dict[str, Any] = {
            "chat_id": chat_id,
            "message_id": message_id,
        }
        if caption is not None:
            params["caption"] = caption
        if parse_mode:
            params["parse_mode"] = parse_mode
        if caption_entities:
            params["caption_entities"] = json.dumps(caption_entities)
        if reply_markup:
            params["reply_markup"] = json.dumps(reply_markup)
        return self._request("editMessageCaption", params)

    @Handler
    @FilterCommand("editmessagemedia")
    def edit_message_media(
        self,
        chat_id: int,
        message_id: int,
        media: Dict[str, Any],
        reply_markup: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, Any]:
        """
        Use this method to edit animation, audio, document, photo, video, or voice messages.

        Parameters:
            chat_id (int): Unique identifier for the target chat.
            message_id (int): Identifier of the message to edit.
            media (Dict[str, Any]): New media content.
            reply_markup (Optional[Dict[str, Any]]): New inline keyboard.

        Returns:
            Dict[str, Any]: On success, the edited Message is returned.

        Endpoint: editMessageMedia
        """
        params = {
            "chat_id": chat_id,
            "message_id": message_id,
            "media": json.dumps(media),
        }
        if reply_markup:
            params["reply_markup"] = json.dumps(reply_markup)
        return self._request("editMessageMedia", params)

    @Handler
    @FilterCommand("editmessagereplymarkup")
    def edit_message_reply_markup(
        self,
        chat_id: int,
        message_id: int,
        reply_markup: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, Any]:
        """
        Use this method to edit only the reply markup of messages.

        Parameters:
            chat_id (int): Unique identifier for the target chat.
            message_id (int): Identifier of the message to edit.
            reply_markup (Optional[Dict[str, Any]]): New inline keyboard.

        Returns:
            Dict[str, Any]: On success, returns True.

        Endpoint: editMessageReplyMarkup
        """
        params: Dict[str, Any] = {
            "chat_id": chat_id,
            "message_id": message_id,
        }
        if reply_markup:
            params["reply_markup"] = json.dumps(reply_markup)
        return self._request("editMessageReplyMarkup", params)

    @Handler
    @FilterCommand("answercallbackquery")
    def answer_callback_query(
        self,
        callback_query_id: str,
        text: Optional[str] = None,
        show_alert: Optional[bool] = None,
        url: Optional[str] = None,
        cache_time: Optional[int] = None,
    ) -> Dict[str, Any]:
        """
        Use this method to send answers to callback queries sent from inline keyboards.

        Parameters:
            callback_query_id (str): Unique identifier for the query to be answered.
            text (Optional[str]): Text of the notification.
            show_alert (Optional[bool]): If True, displays an alert instead of a notification.
            url (Optional[str]): URL to be opened.
            cache_time (Optional[int]): Timeout in seconds for caching the result.

        Returns:
            Dict[str, Any]: Returns True on success.

        Endpoint: answerCallbackQuery
        """
        params: Dict[str, Any] = {
            "callback_query_id": callback_query_id,
        }
        if text:
            params["text"] = text
        if show_alert is not None:
            params["show_alert"] = show_alert
        if url:
            params["url"] = url
        if cache_time is not None:
            params["cache_time"] = cache_time
        return self._request("answerCallbackQuery", params)

    @Handler
    @FilterCommand("setmycommands")
    def set_my_commands(
        self,
        commands: list,
        scope: Optional[Dict[str, Any]] = None,
        language_code: Optional[str] = None,
    ) -> Dict[str, Any]:
        """
        Use this method to change the list of the bot's commands.

        Parameters:
            commands (list): A JSON-serialized list of bot commands.
            scope (Optional[Dict[str, Any]]): A JSON-serialized object, describing the scope of users for which the commands are relevant.
            language_code (Optional[str]): A two-letter ISO 639-1 language code.

        Returns:
            Dict[str, Any]: Returns True on success.

        Endpoint: setMyCommands
        """
        params: Dict[str, Any] = {
            "commands": json.dumps(commands),
        }
        if scope:
            params["scope"] = json.dumps(scope)
        if language_code:
            params["language_code"] = language_code
        return self._request("setMyCommands", params)

    @Handler
    @FilterCommand("deletemycommands")
    def delete_my_commands(
        self,
        scope: Optional[Dict[str, Any]] = None,
        language_code: Optional[str] = None,
    ) -> Dict[str, Any]:
        """
        Delete list of the bot's commands.

        Endpoint: deleteMyCommands
        """
        params: Dict[str, Any] = {}
        if scope:
            params["scope"] = json.dumps(scope)
        if language_code:
            params["language_code"] = language_code
        return self._request("deleteMyCommands", params)

    @Handler
    @FilterCommand("getmycommands")
    def get_my_commands(
        self,
        scope: Optional[Dict[str, Any]] = None,
        language_code: Optional[str] = None,
    ) -> Dict[str, Any]:
        """
        Get current list of the bot's commands.

        Endpoint: getMyCommands
        """
        params = {}
        if scope:
            params["scope"] = json.dumps(scope)
        if language_code:
            params["language_code"] = language_code
        return self._request("getMyCommands", params)
