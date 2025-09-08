import json
import logging
import asyncio
import os
from typing import Optional, Dict, Any, Callable
import aiohttp
from dotenv import load_dotenv
from telegram import Update, InlineKeyboardMarkup, InlineKeyboardButton, ReplyKeyboardMarkup, KeyboardButton, Message
from telegram.ext import (
    ApplicationBuilder,
    CommandHandler,
    MessageHandler,
    CallbackQueryHandler,
    filters,
    ContextTypes,
)

BASE_URL = "https://api.telegram.org/bot"

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def FilterCommand(command: str):
    def decorator(func: Callable):
        func._filter_command = command
        return func

    return decorator


def Handler(func: Callable):
    func._is_handler = True
    return func


class TelegramBotAPI:
    """Async wrapper for Telegram Bot API methods."""

    def __init__(self, token: str):
        self.api_url = f"{BASE_URL}{token}/"

    async def _request(
        self, method: str, params: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        params = params or {}
        url = self.api_url + method
        max_retries = 3
        for attempt in range(max_retries):
            try:
                async with aiohttp.ClientSession() as session:
                    async with session.post(url, data=params) as resp:
                        result = await resp.json()
                        if not result.get("ok", False):
                            if (
                                result.get("error_code") == 429
                                and "parameters" in result
                                and "retry_after" in result["parameters"]
                            ):
                                retry_after = result["parameters"]["retry_after"]
                                logger.warning(
                                    f"Rate limit hit, retrying after {retry_after}s (attempt {attempt + 1}/{max_retries})"
                                )
                                await asyncio.sleep(retry_after)
                                continue  # Retry
                            else:
                                logger.error(f"Telegram API call failed: {result}")
                                raise Exception(
                                    f"Telegram API error: {result.get('description', 'Unknown error')}"
                                )
                        return result
            except Exception as e:
                if attempt == max_retries - 1:
                    raise
                logger.error(f"Request failed on attempt {attempt + 1}: {e}")
                await asyncio.sleep(1)  # Small delay before retry for other errors
        # This should never be reached, but to satisfy type checker
        return {}

    @Handler
    async def get_me(self) -> Dict[str, Any]:
        """
        A simple method for testing your bot's auth token.
        Returns basic information about the bot in form of a User object.

        Endpoint: getMe
        """
        return await self._request("getMe")

    @Handler
    async def log_out(self) -> Dict[str, Any]:
        """
        Use this method to log out from the cloud Bot API server before launching the bot locally.
        Returns True on success.

        Endpoint: logOut
        """
        return await self._request("logOut")

    @Handler
    async def close(self) -> Dict[str, Any]:
        """
        Use this method to close the bot instance before moving it from one local server to another.
        Returns True on success.

        Endpoint: close
        """
        return await self._request("close")

    @Handler
    @FilterCommand("sendmessage")
    async def send_message(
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
            chat_id (int): Unique identifier for the target chat or username.
            text (str): Text of the message to be sent.
            parse_mode (Optional[str]): Mode for parsing entities in the message text (e.g., "MarkdownV2", "HTML").
            disable_web_page_preview (Optional[bool]): Disables link previews for links in this message.
            disable_notification (Optional[bool]): Sends the message silently.
            reply_to_message_id (Optional[int]): If the message is a reply, ID of the original message.
            reply_markup (Optional[Dict[str, Any]]): Additional interface options (inline keyboard, custom reply keyboard, etc.).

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

        return await self._request("sendMessage", params)

    @Handler
    @FilterCommand("forwardmessage")
    async def forward_message(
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
            from_chat_id (int): Unique identifier of the chat where the original message was sent.
            message_id (int): Message identifier in the chat specified in from_chat_id.
            disable_notification (Optional[bool]): Sends the message silently.

        Returns:
            Dict[str, Any]: On success, the sent Message is returned.

        Endpoint: forwardMessage
        """
        params = {
            "chat_id": chat_id,
            "from_chat_id": from_chat_id,
            "message_id": message_id,
        }
        if disable_notification is not None:
            params["disable_notification"] = disable_notification

        return await self._request("forwardMessage", params)

    @Handler
    @FilterCommand("forwardmessages")
    async def forward_messages(
        self,
        chat_id: int,
        from_chat_id: int,
        message_ids: list,
        disable_notification: Optional[bool] = None,
        protect_content: Optional[bool] = None,
    ) -> Dict[str, Any]:
        """
        Use this method to forward messages of any kind in bulk.

        Parameters:
            chat_id (int): Unique identifier for the target chat.
            from_chat_id (int): Unique identifier of the chat where the original messages were sent.
            message_ids (list): List of message identifiers in the chat specified in from_chat_id.
            disable_notification (Optional[bool]): Sends the messages silently.
            protect_content (Optional[bool]): Protects forwarded messages from being forwarded or saved.

        Returns:
            Dict[str, Any]: On success, an array of the sent Messages is returned.

        Endpoint: forwardMessages
        """
        params = {
            "chat_id": chat_id,
            "from_chat_id": from_chat_id,
            "message_ids": json.dumps(message_ids),
        }
        if disable_notification is not None:
            params["disable_notification"] = disable_notification
        if protect_content is not None:
            params["protect_content"] = protect_content

        return await self._request("forwardMessages", params)

    @Handler
    @FilterCommand("copymessage")
    async def copy_message(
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
            caption_entities (Optional[list]): List of special entities that appear in the caption.
            disable_notification (Optional[bool]): Sends the message silently.
            reply_to_message_id (Optional[int]): If the message is a reply, ID of the original message.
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
        if reply_to_message_id is not None:
            params["reply_to_message_id"] = reply_to_message_id
        if reply_markup:
            params["reply_markup"] = json.dumps(reply_markup)

        return await self._request("copyMessage", params)

    @Handler
    @FilterCommand("sendphoto")
    async def send_photo(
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
            photo (str): Photo to send. Pass a file_id or URL or upload file.
            caption (Optional[str]): Photo caption (0-1024 characters).
            parse_mode (Optional[str]): Mode for parsing entities in the caption.
            caption_entities (Optional[list]): List of special entities in the caption.
            disable_notification (Optional[bool]): Sends the message silently.
            reply_to_message_id (Optional[int]): If the message is a reply.
            reply_markup (Optional[Dict[str, Any]]): Additional interface options.

        Returns:
            Dict[str, Any]: On success, the sent Message is returned.

        Endpoint: sendPhoto
        """
        params = {
            "chat_id": chat_id,
            "photo": photo,
        }
        if caption is not None:
            params["caption"] = caption
        if parse_mode is not None:
            params["parse_mode"] = parse_mode
        if caption_entities is not None:
            params["caption_entities"] = json.dumps(caption_entities)
        if disable_notification is not None:
            params["disable_notification"] = disable_notification
        if reply_to_message_id is not None:
            params["reply_to_message_id"] = reply_to_message_id
        if reply_markup is not None:
            params["reply_markup"] = json.dumps(reply_markup)

        return await self._request("sendPhoto", params)

    @Handler
    @FilterCommand("sendaudio")
    async def send_audio(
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
        Use this method to send audio files.

        Parameters:
            chat_id (int): Unique identifier for the target chat.
            audio (str): Audio file to send. Pass a file_id or URL or upload file.
            caption (Optional[str]): Audio caption (0-1024 characters).
            parse_mode (Optional[str]): Mode for parsing entities in caption.
            caption_entities (Optional[list]): List of special entities in caption.
            duration (Optional[int]): Duration of the audio in seconds.
            performer (Optional[str]): Performer of the audio.
            title (Optional[str]): Track name of the audio.
            thumb (Optional[str]): Thumbnail file.
            disable_notification (Optional[bool]): Sends the message silently.
            reply_to_message_id (Optional[int]): If the message is a reply.
            reply_markup (Optional[Dict[str, Any]]): Additional interface options.

        Returns:
            Dict[str, Any]: On success, the sent Message is returned.

        Endpoint: sendAudio
        """
        params = {
            "chat_id": chat_id,
            "audio": audio,
        }
        if caption is not None:
            params["caption"] = caption
        if parse_mode is not None:
            params["parse_mode"] = parse_mode
        if caption_entities is not None:
            params["caption_entities"] = json.dumps(caption_entities)
        if duration is not None:
            params["duration"] = duration
        if performer is not None:
            params["performer"] = performer
        if title is not None:
            params["title"] = title
        if thumb is not None:
            params["thumb"] = thumb
        if disable_notification is not None:
            params["disable_notification"] = disable_notification
        if reply_to_message_id is not None:
            params["reply_to_message_id"] = reply_to_message_id
        if reply_markup is not None:
            params["reply_markup"] = json.dumps(reply_markup)

        return await self._request("sendAudio", params)

    @Handler
    @FilterCommand("senddocument")
    async def send_document(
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
            document (str): File to send. Pass a file_id or HTTP URL or upload file.
            thumb (Optional[str]): Thumbnail file.
            caption (Optional[str]): Document caption.
            parse_mode (Optional[str]): Mode for parsing entities in caption.
            caption_entities (Optional[list]): List of special entities in caption.
            disable_content_type_detection (Optional[bool]): Disable automatic content type detection.
            disable_notification (Optional[bool]): Send silently.
            reply_to_message_id (Optional[int]): If the message is a reply.
            allow_sending_without_reply (Optional[bool]): Send even if the specified replied-to message is not found.
            reply_markup (Optional[Dict[str, Any]]): Additional interface options.

        Returns:
            Dict[str, Any]: On success, the sent Message is returned.

        Endpoint: sendDocument
        """
        params = {
            "chat_id": chat_id,
            "document": document,
        }
        if thumb is not None:
            params["thumb"] = thumb
        if caption is not None:
            params["caption"] = caption
        if parse_mode is not None:
            params["parse_mode"] = parse_mode
        if caption_entities is not None:
            params["caption_entities"] = json.dumps(caption_entities)
        if disable_content_type_detection is not None:
            params["disable_content_type_detection"] = disable_content_type_detection
        if disable_notification is not None:
            params["disable_notification"] = disable_notification
        if reply_to_message_id is not None:
            params["reply_to_message_id"] = reply_to_message_id
        if allow_sending_without_reply is not None:
            params["allow_sending_without_reply"] = allow_sending_without_reply
        if reply_markup is not None:
            params["reply_markup"] = json.dumps(reply_markup)

        return await self._request("sendDocument", params)

    @Handler
    @FilterCommand("sendvideo")
    async def send_video(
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
            video (str): Video to send. Pass file_id or URL or upload file.
            duration (Optional[int]): Duration of sent video in seconds.
            width (Optional[int]): Video width.
            height (Optional[int]): Video height.
            thumb (Optional[str]): Thumbnail file.
            caption (Optional[str]): Video caption.
            parse_mode (Optional[str]): Mode for parsing entities in caption.
            caption_entities (Optional[list]): List of special entities in caption.
            supports_streaming (Optional[bool]): Pass True if video is suitable for streaming.
            disable_notification (Optional[bool]): Sends the message silently.
            reply_to_message_id (Optional[int]): If message is a reply.
            allow_sending_without_reply (Optional[bool]): Send even if reply message not found.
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
        if thumb is not None:
            params["thumb"] = thumb
        if caption is not None:
            params["caption"] = caption
        if parse_mode is not None:
            params["parse_mode"] = parse_mode
        if caption_entities is not None:
            params["caption_entities"] = json.dumps(caption_entities)
        if supports_streaming is not None:
            params["supports_streaming"] = supports_streaming
        if disable_notification is not None:
            params["disable_notification"] = disable_notification
        if reply_to_message_id is not None:
            params["reply_to_message_id"] = reply_to_message_id
        if allow_sending_without_reply is not None:
            params["allow_sending_without_reply"] = allow_sending_without_reply
        if reply_markup is not None:
            params["reply_markup"] = json.dumps(reply_markup)

        return await self._request("sendVideo", params)

    @Handler
    @FilterCommand("sendanimation")
    async def send_animation(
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
        reply_markup: Optional[Dict[str, Any]] = None,
        allow_sending_without_reply: Optional[bool] = None,
    ) -> Dict[str, Any]:
        """
        Use this method to send animation files (GIF or H.264/MPEG-4 AVC video without sound).

        Parameters:
            chat_id (int): Unique identifier for target chat.
            animation (str): Animation file to send (file_id, URL, or upload file).
            duration (Optional[int]): Duration of the animation in seconds.
            width (Optional[int]): Animation width.
            height (Optional[int]): Animation height.
            thumb (Optional[str]): Thumbnail file.
            caption (Optional[str]): Animation caption (0-1024 characters).
            parse_mode (Optional[str]): Mode for parsing entities in caption.
            caption_entities (Optional[list]): List of special entities in the caption.
            disable_notification (Optional[bool]): Sends message silently.
            reply_to_message_id (Optional[int]): If the message is a reply.
            reply_markup (Optional[Dict[str, Any]]): Additional interface options.
            allow_sending_without_reply (Optional[bool]): Send message even if replied-to message is missing.

        Returns:
            Dict[str, Any]: On success, the sent Message is returned.

        Endpoint: sendAnimation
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
        if thumb is not None:
            params["thumb"] = thumb
        if caption is not None:
            params["caption"] = caption
        if parse_mode is not None:
            params["parse_mode"] = parse_mode
        if caption_entities is not None:
            params["caption_entities"] = json.dumps(caption_entities)
        if disable_notification is not None:
            params["disable_notification"] = disable_notification
        if reply_to_message_id is not None:
            params["reply_to_message_id"] = reply_to_message_id
        if reply_markup is not None:
            params["reply_markup"] = json.dumps(reply_markup)
        if allow_sending_without_reply is not None:
            params["allow_sending_without_reply"] = allow_sending_without_reply

        return await self._request("sendAnimation", params)

    @Handler
    @FilterCommand("sendvoice")
    async def send_voice(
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

        Parameters:
            chat_id (int): Unique identifier for the target chat.
            voice (str): Audio file to send. Pass a file_id or URL or upload file.
            caption (Optional[str]): Voice message caption (0-1024 characters).
            parse_mode (Optional[str]): Mode for parsing entities in caption.
            caption_entities (Optional[list]): List of special entities in caption.
            duration (Optional[int]): Duration of the voice message in seconds.
            disable_notification (Optional[bool]): Sends the message silently.
            reply_to_message_id (Optional[int]): If the message is a reply.
            allow_sending_without_reply (Optional[bool]): Send message even if replied-to message is missing.
            reply_markup (Optional[Dict[str, Any]]): Additional interface options.

        Returns:
            Dict[str, Any]: On success, the sent Message is returned.

        Endpoint: sendVoice
        """
        params = {
            "chat_id": chat_id,
            "voice": voice,
        }
        if caption is not None:
            params["caption"] = caption
        if parse_mode is not None:
            params["parse_mode"] = parse_mode
        if caption_entities is not None:
            params["caption_entities"] = json.dumps(caption_entities)
        if duration is not None:
            params["duration"] = duration
        if disable_notification is not None:
            params["disable_notification"] = disable_notification
        if reply_to_message_id is not None:
            params["reply_to_message_id"] = reply_to_message_id
        if allow_sending_without_reply is not None:
            params["allow_sending_without_reply"] = allow_sending_without_reply
        if reply_markup is not None:
            params["reply_markup"] = json.dumps(reply_markup)

        return await self._request("sendVoice", params)

    @Handler
    @FilterCommand("sendvideonote")
    async def send_video_note(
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
        Use this method to send video messages (video notes).

        Parameters:
            chat_id (int): Unique identifier for the target chat.
            video_note (str): Video note to send. Pass file_id or upload a new video.
            duration (Optional[int]): Duration of sent video in seconds.
            length (Optional[int]): Video width and height (diameter of video message).
            thumb (Optional[str]): Thumbnail file.
            disable_notification (Optional[bool]): Sends message silently.
            reply_to_message_id (Optional[int]): If the message is a reply.
            allow_sending_without_reply (Optional[bool]): Send message even if replied-to message is missing.
            reply_markup (Optional[Dict[str, Any]]): Additional interface options.

        Returns:
            Dict[str, Any]: On success, the sent Message is returned.

        Endpoint: sendVideoNote
        """
        params = {
            "chat_id": chat_id,
            "video_note": video_note,
        }
        if duration is not None:
            params["duration"] = duration
        if length is not None:
            params["length"] = length
        if thumb is not None:
            params["thumb"] = thumb
        if disable_notification is not None:
            params["disable_notification"] = disable_notification
        if reply_to_message_id is not None:
            params["reply_to_message_id"] = reply_to_message_id
        if allow_sending_without_reply is not None:
            params["allow_sending_without_reply"] = allow_sending_without_reply
        if reply_markup is not None:
            params["reply_markup"] = json.dumps(reply_markup)

        return await self._request("sendVideoNote", params)

    @Handler
    @FilterCommand("sendpaidmedia")
    async def send_paid_media(
        self,
        chat_id: int,
        star_count: int,
        media: list,
        business_connection_id: Optional[str] = None,
        payload: Optional[str] = None,
        caption: Optional[str] = None,
        parse_mode: Optional[str] = None,
        caption_entities: Optional[list] = None,
        show_caption_above_media: Optional[bool] = None,
        disable_notification: Optional[bool] = None,
        protect_content: Optional[bool] = None,
        allow_paid_broadcast: Optional[bool] = None,
        reply_parameters: Optional[Dict[str, Any]] = None,
        reply_markup: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, Any]:
        """
        Use this method to send paid media. On success, the sent Message is returned.

        Parameters:
            chat_id (int): Unique identifier for target chat or username of a channel.
            star_count (int): Number of Telegram Stars to be paid to access the media; 1-2500.
            media (list): JSON-serialized array describing media to be sent (up to 10 items).
            business_connection_id (Optional[str]): Business connection identifier.
            payload (Optional[str]): Bot-defined paid media payload 0-128 bytes.
            caption (Optional[str]): Media caption.
            parse_mode (Optional[str]): Mode for parsing entities in caption.
            caption_entities (Optional[list]): List of special entities in the caption.
            show_caption_above_media (Optional[bool]): Show caption above message media.
            disable_notification (Optional[bool]): Sends message silently.
            protect_content (Optional[bool]): Protects the message contents from forwarding and saving.
            allow_paid_broadcast (Optional[bool]): Allow up to 1000 messages per second ignoring the fee.
            reply_parameters (Optional[Dict[str, Any]]): Description of message to reply to.
            reply_markup (Optional[Dict[str, Any]]): Additional interface options.

        Returns:
            Dict[str, Any]: On success, the sent Message is returned.

        Endpoint: sendPaidMedia
        """
        params = {
            "chat_id": chat_id,
            "star_count": star_count,
            "media": json.dumps(media),
        }
        if business_connection_id is not None:
            params["business_connection_id"] = business_connection_id
        if payload is not None:
            params["payload"] = payload
        if caption is not None:
            params["caption"] = caption
        if parse_mode is not None:
            params["parse_mode"] = parse_mode
        if caption_entities is not None:
            params["caption_entities"] = json.dumps(caption_entities)
        if show_caption_above_media is not None:
            params["show_caption_above_media"] = show_caption_above_media
        if disable_notification is not None:
            params["disable_notification"] = disable_notification
        if protect_content is not None:
            params["protect_content"] = protect_content
        if allow_paid_broadcast is not None:
            params["allow_paid_broadcast"] = allow_paid_broadcast
        if reply_parameters is not None:
            params["reply_parameters"] = json.dumps(reply_parameters)
        if reply_markup is not None:
            params["reply_markup"] = json.dumps(reply_markup)

        return await self._request("sendPaidMedia", params)

    @Handler
    @FilterCommand("sendmediagroup")
    async def send_media_group(
        self,
        chat_id: int,
        media: list,
        disable_notification: Optional[bool] = None,
        protect_content: Optional[bool] = None,
        reply_to_message_id: Optional[int] = None,
        allow_sending_without_reply: Optional[bool] = None,
    ) -> Dict[str, Any]:
        """
        Use this method to send a group of photos, videos, documents or audios as an album.

        Parameters:
            chat_id (int): Unique identifier for the target chat or username.
            media (list): JSON-serialized array describing messages to be sent, must include 2-10 items.
            disable_notification (Optional[bool]): Sends messages silently.
            protect_content (Optional[bool]): Protects contents of sent messages from forwarding and saving.
            reply_to_message_id (Optional[int]): If the messages are a reply, ID of the original message.
            allow_sending_without_reply (Optional[bool]): Send messages even if replied-to message is not found.

        Returns:
            Dict[str, Any]: On success, an array of the sent Message is returned.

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

        return await self._request("sendMediaGroup", params)

    @Handler
    @FilterCommand("sendlocation")
    async def send_location(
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
            proximity_alert_radius (Optional[int]): The maximum distance for proximity alerts, in meters.
            disable_notification (Optional[bool]): Sends message silently.
            reply_to_message_id (Optional[int]): If reply.
            allow_sending_without_reply (Optional[bool]): Send even if replied-to message not found.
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
        if reply_markup is not None:
            params["reply_markup"] = json.dumps(reply_markup)

        return await self._request("sendLocation", params)

    @Handler
    @FilterCommand("sendvenue")
    async def send_venue(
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
            disable_notification (Optional[bool]): Sends message silently.
            reply_to_message_id (Optional[int]): If the message is a reply.
            allow_sending_without_reply (Optional[bool]): Send even if replied-to message not found.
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
        if foursquare_id is not None:
            params["foursquare_id"] = foursquare_id
        if foursquare_type is not None:
            params["foursquare_type"] = foursquare_type
        if google_place_id is not None:
            params["google_place_id"] = google_place_id
        if google_place_type is not None:
            params["google_place_type"] = google_place_type
        if disable_notification is not None:
            params["disable_notification"] = disable_notification
        if reply_to_message_id is not None:
            params["reply_to_message_id"] = reply_to_message_id
        if allow_sending_without_reply is not None:
            params["allow_sending_without_reply"] = allow_sending_without_reply
        if reply_markup is not None:
            params["reply_markup"] = json.dumps(reply_markup)

        return await self._request("sendVenue", params)

    @Handler
    @FilterCommand("sendcontact")
    async def send_contact(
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
            chat_id (int): Unique identifier for the target chat.
            phone_number (str): Contact's phone number.
            first_name (str): Contact's first name.
            last_name (Optional[str]): Contact's last name.
            vcard (Optional[str]): Additional data about the contact in vCard format.
            disable_notification (Optional[bool]): Sends message silently.
            reply_to_message_id (Optional[int]): If the message is a reply.
            allow_sending_without_reply (Optional[bool]): Send even if replied-to message not found.
            reply_markup (Optional[Dict[str, Any]]): Additional interface options.

        Returns:
            Dict[str, Any]: On success, the sent Message is returned.

        Endpoint: sendContact
        """
        params = {
            "chat_id": chat_id,
            "phone_number": phone_number,
            "first_name": first_name,
        }
        if last_name is not None:
            params["last_name"] = last_name
        if vcard is not None:
            params["vcard"] = vcard
        if disable_notification is not None:
            params["disable_notification"] = disable_notification
        if reply_to_message_id is not None:
            params["reply_to_message_id"] = reply_to_message_id
        if allow_sending_without_reply is not None:
            params["allow_sending_without_reply"] = allow_sending_without_reply
        if reply_markup is not None:
            params["reply_markup"] = json.dumps(reply_markup)

        return await self._request("sendContact", params)

    @Handler
    @FilterCommand("sendpoll")
    async def send_poll(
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
            chat_id (int): Unique identifier for the target chat.
            question (str): Poll question, 1-255 characters.
            options (list): List of answer options, 2-10 strings.
            is_anonymous (Optional[bool]): True for anonymous poll, defaults to True.
            type (Optional[str]): Poll type, 'regular' or 'quiz'.
            allows_multiple_answers (Optional[bool]): True if multiple answers are allowed.
            correct_option_id (Optional[int]): 0-based identifier of the correct answer for quiz polls.
            explanation (Optional[str]): Text that is shown when a user chooses an incorrect answer.
            explanation_parse_mode (Optional[str]): Mode for parsing entities in the explanation.
            open_period (Optional[int]): Amount of time poll is active after creation, in seconds.
            close_date (Optional[int]): Unix time when the poll will be automatically closed.
            is_closed (Optional[bool]): True if the poll needs to be closed.
            disable_notification (Optional[bool]): Sends message silently.
            reply_to_message_id (Optional[int]): If message is a reply.
            allow_sending_without_reply (Optional[bool]): Send message even if replied-to message is missing.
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
        if explanation is not None:
            params["explanation"] = explanation
        if explanation_parse_mode is not None:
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
        if reply_markup is not None:
            params["reply_markup"] = json.dumps(reply_markup)

        return await self._request("sendPoll", params)

    @Handler
    @FilterCommand("senddice")
    async def send_dice(
        self,
        chat_id: int,
        emoji: Optional[str] = None,
        disable_notification: Optional[bool] = None,
        reply_to_message_id: Optional[int] = None,
        allow_sending_without_reply: Optional[bool] = None,
        reply_markup: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, Any]:
        """
        Use this method to send an animated emoji that will display a random value.

        Parameters:
            chat_id (int): Unique identifier for the target chat.
            emoji (Optional[str]): Emoji on which the dice throw animation is based. Defaults to 🎲.
            disable_notification (Optional[bool]): Sends the message silently.
            reply_to_message_id (Optional[int]): If the message is a reply.
            allow_sending_without_reply (Optional[bool]): Send message even if replied-to message not found.
            reply_markup (Optional[Dict[str, Any]]): Additional interface options.

        Returns:
            Dict[str, Any]: On success, the sent Message is returned.

        Endpoint: sendDice
        """
        params: Dict[str, Any] = {
            "chat_id": chat_id,
        }
        if emoji is not None:
            params["emoji"] = emoji
        if disable_notification is not None:
            params["disable_notification"] = disable_notification
        if reply_to_message_id is not None:
            params["reply_to_message_id"] = reply_to_message_id
        if allow_sending_without_reply is not None:
            params["allow_sending_without_reply"] = allow_sending_without_reply
        if reply_markup is not None:
            params["reply_markup"] = json.dumps(reply_markup)

        return await self._request("sendDice", params)

    @Handler
    @FilterCommand("sendchataction")
    async def send_chat_action(
        self,
        chat_id: int,
        action: str,
        business_connection_id: Optional[str] = None,
        message_thread_id: Optional[int] = None,
    ) -> Dict[str, Any]:
        """
        Use this method to tell the user that something is happening on the bot's side.

        Parameters:
            chat_id (int): Unique identifier for the target chat or username of the target channel.
            action (str): Type of action to broadcast, e.g. 'typing', 'upload_photo', 'record_video', 'upload_video',
                          'record_voice', 'upload_voice', 'upload_document', 'choose_sticker',
                          'find_location', 'record_video_note', 'upload_video_note'.
            business_connection_id (Optional[str]): Unique identifier of the business connection on behalf of which the action will be sent.
            message_thread_id (Optional[int]): Unique identifier for the target message thread; for forum supergroups only.

        Returns:
            Dict[str, Any]: Returns True on success.

        Endpoint: sendChatAction
        """
        params = {
            "chat_id": chat_id,
            "action": action,
        }
        if business_connection_id is not None:
            params["business_connection_id"] = business_connection_id
        if message_thread_id is not None:
            params["message_thread_id"] = message_thread_id

        return await self._request("sendChatAction", params)

    @Handler
    @FilterCommand("setmycommands")
    async def set_my_commands(
        self,
        commands: list,
        scope: Optional[Dict[str, Any]] = None,
        language_code: Optional[str] = None,
    ) -> Dict[str, Any]:
        """
        Use this method to change the list of the bot's commands.
        See https://core.telegram.org/bots#commands for details about bot commands.

        Parameters:
            commands (list): A JSON-serialized list of bot commands (maximum 100 commands).
            scope (Optional[Dict[str, Any]]): JSON-serialized object describing users for which the commands are relevant.
            language_code (Optional[str]): Two-letter ISO 639-1 language code.

        Returns:
            Dict[str, Any]: Returns True on success.

        Endpoint: setMyCommands
        """
        params = {
            "commands": json.dumps(commands),
        }
        if scope is not None:
            params["scope"] = json.dumps(scope)
        if language_code is not None:
            params["language_code"] = language_code

        return await self._request("setMyCommands", params)

    @Handler
    @FilterCommand("getmycommands")
    async def get_my_commands(
        self,
        scope: Optional[Dict[str, Any]] = None,
        language_code: Optional[str] = None,
    ) -> Dict[str, Any]:
        """
        Use this method to get the current list of the bot's commands for the given scope and user language.

        Parameters:
            scope (Optional[Dict[str, Any]]): JSON-serialized object describing scope of users. Defaults to all users.
            language_code (Optional[str]): Two-letter ISO 639-1 language code or empty string.

        Returns:
            Dict[str, Any]: On success, an Array of BotCommand objects is returned. If commands aren't set, an empty list is returned.

        Endpoint: getMyCommands
        """
        params = {}
        if scope is not None:
            params["scope"] = json.dumps(scope)
        if language_code is not None:
            params["language_code"] = language_code

        return await self._request("getMyCommands", params)

    @Handler
    @FilterCommand("deletemycommands")
    async def delete_my_commands(
        self,
        scope: Optional[Dict[str, Any]] = None,
        language_code: Optional[str] = None,
    ) -> Dict[str, Any]:
        """
        Use this method to delete the list of the bot's commands for the given scope and user language.

        Parameters:
            scope (Optional[Dict[str, Any]]): JSON-serialized object describing scope of users.
            language_code (Optional[str]): Two-letter ISO 639-1 language code or empty string.

        Returns:
            Dict[str, Any]: Returns True on success.

        Endpoint: deleteMyCommands
        """
        params = {}
        if scope is not None:
            params["scope"] = json.dumps(scope)
        if language_code is not None:
            params["language_code"] = language_code

        return await self._request("deleteMyCommands", params)

    @Handler
    @FilterCommand("answercallbackquery")
    async def answer_callback_query(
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
            text (Optional[str]): Text of the notification (0-200 characters).
            show_alert (Optional[bool]): If True, an alert will be shown instead of a notification.
            url (Optional[str]): URL to be opened by the user's client.
            cache_time (Optional[int]): The maximum amount of time in seconds that the result of the callback query may be cached client-side.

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

        return await self._request("answerCallbackQuery", params)

    @Handler
    @FilterCommand("editmessagetext")
    async def edit_message_text(
        self,
        chat_id: Optional[int] = None,
        message_id: Optional[int] = None,
        inline_message_id: Optional[str] = None,
        text: str = "",
        parse_mode: Optional[str] = None,
        entities: Optional[list] = None,
        disable_web_page_preview: Optional[bool] = None,
        reply_markup: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, Any]:
        """
        Use this method to edit text messages sent by the bot or via the bot (for inline bots).

        Parameters:
            chat_id (Optional[int]): Unique identifier for the target chat or username of the channel.
            message_id (Optional[int]): Identifier of the message to edit.
            inline_message_id (Optional[str]): Identifier of the inline message.
            text (str): New text of the message.
            parse_mode (Optional[str]): Mode for parsing entities in the message text.
            entities (Optional[list]): List of special entities that appear in the message text.
            disable_web_page_preview (Optional[bool]): Disables link previews for links in this message.
            reply_markup (Optional[Dict[str, Any]]): A JSON-serialized object for an inline keyboard.

        Returns:
            Dict[str, Any]: On success, if the message was edited, returns the edited Message, otherwise True.

        Endpoint: editMessageText
        """
        params: Dict[str, Any] = {
            "text": text,
        }
        if chat_id is not None:
            params["chat_id"] = chat_id
        if message_id is not None:
            params["message_id"] = message_id
        if inline_message_id is not None:
            params["inline_message_id"] = inline_message_id
        if parse_mode is not None:
            params["parse_mode"] = parse_mode
        if entities is not None:
            params["entities"] = json.dumps(entities)
        if disable_web_page_preview is not None:
            params["disable_web_page_preview"] = disable_web_page_preview
        if reply_markup is not None:
            params["reply_markup"] = json.dumps(reply_markup)

        return await self._request("editMessageText", params)

    @Handler
    @FilterCommand("editmessagecaption")
    async def edit_message_caption(
        self,
        chat_id: Optional[int] = None,
        message_id: Optional[int] = None,
        inline_message_id: Optional[str] = None,
        caption: Optional[str] = None,
        parse_mode: Optional[str] = None,
        caption_entities: Optional[list] = None,
        reply_markup: Optional[Dict[str, Any]] = None,
        show_caption_above_media: Optional[bool] = None,
    ) -> Dict[str, Any]:
        """
        Use this method to edit captions of messages sent by the bot or via the bot (for inline bots).

        Parameters:
            chat_id (Optional[int]): Unique identifier for the target chat or username of the target channel.
            message_id (Optional[int]): Identifier of the message to edit.
            inline_message_id (Optional[str]): Identifier of the inline message.
            caption (Optional[str]): New caption of the message.
            parse_mode (Optional[str]): Mode for parsing entities in the caption.
            caption_entities (Optional[list]): List of special entities in the caption.
            reply_markup (Optional[Dict[str, Any]]): A JSON-serialized object for an inline keyboard.
            show_caption_above_media (Optional[bool]): Pass true to show the caption above the media.

        Returns:
            Dict[str, Any]: On success, if the message was edited, returns the edited Message, otherwise True.

        Endpoint: editMessageCaption
        """
        params = {}
        if chat_id is not None:
            params["chat_id"] = chat_id
        if message_id is not None:
            params["message_id"] = message_id
        if inline_message_id is not None:
            params["inline_message_id"] = inline_message_id
        if caption is not None:
            params["caption"] = caption
        if parse_mode is not None:
            params["parse_mode"] = parse_mode
        if caption_entities is not None:
            params["caption_entities"] = json.dumps(caption_entities)
        if reply_markup is not None:
            params["reply_markup"] = json.dumps(reply_markup)
        if show_caption_above_media is not None:
            params["show_caption_above_media"] = show_caption_above_media

        return await self._request("editMessageCaption", params)

    @Handler
    @FilterCommand("editmessagelivelocation")
    async def edit_message_live_location(
        self,
        latitude: float,
        longitude: float,
        chat_id: Optional[int] = None,
        message_id: Optional[int] = None,
        inline_message_id: Optional[str] = None,
        horizontal_accuracy: Optional[float] = None,
        heading: Optional[int] = None,
        proximity_alert_radius: Optional[int] = None,
        reply_markup: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, Any]:
        """
        Use this method to edit live location messages sent by the bot or via the bot.

        Parameters:
            latitude (float): Latitude of new location.
            longitude (float): Longitude of new location.
            chat_id (Optional[int]): Unique identifier for the target chat or username of the target channel.
            message_id (Optional[int]): Identifier of the message to edit.
            inline_message_id (Optional[str]): Identifier of the inline message.
            horizontal_accuracy (Optional[float]): Radius of uncertainty for the location, measured in meters.
            heading (Optional[int]): Direction of movement, in degrees.
            proximity_alert_radius (Optional[int]): Maximum distance for proximity alerts, in meters.
            reply_markup (Optional[Dict[str, Any]]): A JSON-serialized object for an inline keyboard.

        Returns:
            Dict[str, Any]: On success, if the message was edited, returns the edited Message, otherwise True.

        Endpoint: editMessageLiveLocation
        """
        params: Dict[str, Any] = {
            "latitude": latitude,
            "longitude": longitude,
        }
        if chat_id is not None:
            params["chat_id"] = chat_id
        if message_id is not None:
            params["message_id"] = message_id
        if inline_message_id is not None:
            params["inline_message_id"] = inline_message_id
        if horizontal_accuracy is not None:
            params["horizontal_accuracy"] = horizontal_accuracy
        if heading is not None:
            params["heading"] = heading
        if proximity_alert_radius is not None:
            params["proximity_alert_radius"] = proximity_alert_radius
        if reply_markup is not None:
            params["reply_markup"] = json.dumps(reply_markup)

        return await self._request("editMessageLiveLocation", params)

    @Handler
    @FilterCommand("stopmessagelivelocation")
    async def stop_message_live_location(
        self,
        chat_id: Optional[int] = None,
        message_id: Optional[int] = None,
        inline_message_id: Optional[str] = None,
        reply_markup: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, Any]:
        """
        Use this method to stop updating a live location message.

        Parameters:
            chat_id (Optional[int]): Unique identifier for the target chat or username of the target channel.
            message_id (Optional[int]): Identifier of the message with live location to stop.
            inline_message_id (Optional[str]): Identifier of the inline message.
            reply_markup (Optional[Dict[str, Any]]): A JSON-serialized object for an inline keyboard.

        Returns:
            Dict[str, Any]: On success, if the message was edited, returns the edited Message, otherwise True.

        Endpoint: stopMessageLiveLocation
        """
        params = {}
        if chat_id is not None:
            params["chat_id"] = chat_id
        if message_id is not None:
            params["message_id"] = message_id
        if inline_message_id is not None:
            params["inline_message_id"] = inline_message_id
        if reply_markup is not None:
            params["reply_markup"] = json.dumps(reply_markup)

        return await self._request("stopMessageLiveLocation", params)

    @Handler
    @FilterCommand("editmessagereplymarkup")
    async def edit_message_reply_markup(
        self,
        chat_id: Optional[int] = None,
        message_id: Optional[int] = None,
        inline_message_id: Optional[str] = None,
        reply_markup: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, Any]:
        """
        Use this method to edit only the reply markup of messages sent by the bot or via the bot.

        Parameters:
            chat_id (Optional[int]): Unique identifier for the target chat or username of the target channel.
            message_id (Optional[int]): Identifier of the message to edit.
            inline_message_id (Optional[str]): Identifier of the inline message.
            reply_markup (Optional[Dict[str, Any]]): A JSON-serialized object for an inline keyboard.

        Returns:
            Dict[str, Any]: On success, if the message was edited, returns the edited Message, otherwise True.

        Endpoint: editMessageReplyMarkup
        """
        params = {}
        if chat_id is not None:
            params["chat_id"] = chat_id
        if message_id is not None:
            params["message_id"] = message_id
        if inline_message_id is not None:
            params["inline_message_id"] = inline_message_id
        if reply_markup is not None:
            params["reply_markup"] = json.dumps(reply_markup)

        return await self._request("editMessageReplyMarkup", params)

    @Handler
    @FilterCommand("stoppoll")
    async def stop_poll(
        self,
        chat_id: int,
        message_id: int,
        reply_markup: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, Any]:
        """
        Use this method to stop a poll which was sent by the bot.

        Parameters:
            chat_id (int): Unique identifier for the target chat.
            message_id (int): Identifier of the original message with the poll.
            reply_markup (Optional[Dict[str, Any]]): A JSON-serialized object for a new message inline keyboard.

        Returns:
            Dict[str, Any]: On success, the stopped Poll with the final results is returned.

        Endpoint: stopPoll
        """
        params: Dict[str, Any] = {
            "chat_id": chat_id,
            "message_id": message_id,
        }
        if reply_markup is not None:
            params["reply_markup"] = json.dumps(reply_markup)

        return await self._request("stopPoll", params)

    @Handler
    @FilterCommand("deletemessage")
    async def delete_message(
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
        params = {
            "chat_id": chat_id,
            "message_id": message_id,
        }
        return await self._request("deleteMessage", params)

    @Handler
    @FilterCommand("getchat")
    async def get_chat(
        self,
        chat_id: int,
    ) -> Dict[str, Any]:
        """
        Use this method to get up-to-date information about the chat.

        Parameters:
            chat_id (int): Unique identifier for the target chat or username of the target supergroup or channel.

        Returns:
            Dict[str, Any]: Returns a Chat object on success.

        Endpoint: getChat
        """
        params = {"chat_id": chat_id}
        return await self._request("getChat", params)

    @Handler
    @FilterCommand("getchatadministrators")
    async def get_chat_administrators(
        self,
        chat_id: int,
    ) -> Dict[str, Any]:
        """
        Use this method to get a list of administrators in a chat.

        Parameters:
            chat_id (int): Unique identifier for the target chat or username of the target supergroup or channel.

        Returns:
            Dict[str, Any]: On success, returns an Array of ChatMember objects that contains information about all chat administrators.

        Endpoint: getChatAdministrators
        """
        params = {"chat_id": chat_id}
        return await self._request("getChatAdministrators", params)

    @Handler
    @FilterCommand("getchatmember")
    async def get_chat_member(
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
            Dict[str, Any]: Returns a ChatMember object on success.

        Endpoint: getChatMember
        """
        params = {
            "chat_id": chat_id,
            "user_id": user_id,
        }
        return await self._request("getChatMember", params)

    @Handler
    @FilterCommand("getchatmembercount")
    async def get_chat_member_count(
        self,
        chat_id: int,
    ) -> Dict[str, Any]:
        """
        Use this method to get the number of members in a chat.

        Parameters:
            chat_id (int): Unique identifier for the target chat or username of the target supergroup or channel.

        Returns:
            Dict[str, Any]: Returns the number of members.

        Endpoint: getChatMemberCount
        """
        params = {"chat_id": chat_id}
        return await self._request("getChatMemberCount", params)

    @Handler
    @FilterCommand("setchatadministratorcustomtitle")
    async def set_chat_administrator_custom_title(
        self,
        chat_id: int,
        user_id: int,
        custom_title: str,
    ) -> Dict[str, Any]:
        """
        Use this method to set a custom title for an administrator in a supergroup promoted by the bot.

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
        return await self._request("setChatAdministratorCustomTitle", params)

    @Handler
    @FilterCommand("banchatmember")
    async def ban_chat_member(
        self,
        chat_id: int,
        user_id: int,
        until_date: Optional[int] = None,
        revoke_messages: Optional[bool] = None,
    ) -> Dict[str, Any]:
        """
        Use this method to ban a user in a supergroup or channel.

        Parameters:
            chat_id (int): Unique identifier for the target chat.
            user_id (int): Unique identifier of the target user.
            until_date (Optional[int]): Date when the user will be unbanned, unix time.
            revoke_messages (Optional[bool]): Pass True to delete all messages from the user.

        Returns:
            Dict[str, Any]: Returns True on success.

        Endpoint: banChatMember
        """
        params = {
            "chat_id": chat_id,
            "user_id": user_id,
        }
        if until_date is not None:
            params["until_date"] = until_date
        if revoke_messages is not None:
            params["revoke_messages"] = revoke_messages
        return await self._request("banChatMember", params)

    @Handler
    @FilterCommand("restrictchatmember")
    async def restrict_chat_member(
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
            permissions (Dict[str, Any]): A JSON-serialized object for new user permissions.
            until_date (Optional[int]): Date when restrictions will be lifted, unix timestamp.

        Returns:
            Dict[str, Any]: Returns True on success.

        Endpoint: restrictChatMember
        """
        params = {
            "chat_id": chat_id,
            "user_id": user_id,
            "permissions": json.dumps(permissions),
        }
        if until_date is not None:
            params["until_date"] = until_date
        return await self._request("restrictChatMember", params)

    @Handler
    @FilterCommand("promotechatmember")
    async def promote_chat_member(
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
        is_anonymous: Optional[bool] = None,
    ) -> Dict[str, Any]:
        """
        Use this method to promote or demote a user in a supergroup or a channel.

        Parameters:
            chat_id (int): Unique identifier for the target chat.
            user_id (int): Unique identifier of the target user.
            can_change_info (Optional[bool]): Pass True if the administrator can change chat info.
            can_post_messages (Optional[bool]): Pass True if the administrator can post messages.
            can_edit_messages (Optional[bool]): Pass True if the administrator can edit messages.
            can_delete_messages (Optional[bool]): Pass True if the administrator can delete messages.
            can_invite_users (Optional[bool]): Pass True if the administrator can invite users.
            can_restrict_members (Optional[bool]): Pass True if the administrator can restrict members.
            can_pin_messages (Optional[bool]): Pass True if the administrator can pin messages.
            can_promote_members (Optional[bool]): Pass True if the administrator can promote members.
            is_anonymous (Optional[bool]): Pass True if the administrator's presence is hidden.

        Returns:
            Dict[str, Any]: Returns True on success.

        Endpoint: promoteChatMember
        """
        params = {
            "chat_id": chat_id,
            "user_id": user_id,
        }
        optional_params = {
            "can_change_info": can_change_info,
            "can_post_messages": can_post_messages,
            "can_edit_messages": can_edit_messages,
            "can_delete_messages": can_delete_messages,
            "can_invite_users": can_invite_users,
            "can_restrict_members": can_restrict_members,
            "can_pin_messages": can_pin_messages,
            "can_promote_members": can_promote_members,
            "is_anonymous": is_anonymous,
        }
        for key, value in optional_params.items():
            if value is not None:
                params[key] = value

        return await self._request("promoteChatMember", params)

    @Handler
    @FilterCommand("exportchatinvitelink")
    async def export_chat_invite_link(
        self,
        chat_id: int,
    ) -> Dict[str, Any]:
        """
        Use this method to generate a new primary invite link for a chat.

        Parameters:
            chat_id (int): Unique identifier for the target chat.

        Returns:
            Dict[str, Any]: Returns the new invite link as a string.

        Endpoint: exportChatInviteLink
        """
        params = {"chat_id": chat_id}
        return await self._request("exportChatInviteLink", params)


class TelegramBotApp:
    """Telegram bot app integrating API and handlers."""

    def __init__(self, token: str):
        self.api = TelegramBotAPI(token)
        self.app = ApplicationBuilder().token(token).build()
        self.app.add_handler(CommandHandler("start", self.start_handler))
        self.app.add_handler(CallbackQueryHandler(self.callback_handler))
        self.app.add_handler(CommandHandler("help", self.help_handler))
        self.app.add_handler(CommandHandler("photo", self.photo_handler))
        self.app.add_handler(CommandHandler("audio", self.audio_handler))
        self.app.add_handler(CommandHandler("document", self.document_handler))
        self.app.add_handler(CommandHandler("video", self.video_handler))
        self.app.add_handler(CommandHandler("poll", self.poll_handler))
        self.app.add_handler(CommandHandler("dice", self.dice_handler))
        self.app.add_handler(CommandHandler("location", self.location_handler))
        self.app.add_handler(CommandHandler("venue", self.venue_handler))
        self.app.add_handler(CommandHandler("contact", self.contact_handler))
        self.app.add_handler(CommandHandler("animation", self.animation_handler))
        self.app.add_handler(CommandHandler("voice", self.voice_handler))
        self.app.add_handler(CommandHandler("videonote", self.videonote_handler))
        self.app.add_handler(CommandHandler("mediagroup", self.mediagroup_handler))
        self.app.add_handler(CommandHandler("chataction", self.chataction_handler))
        self.app.add_handler(CommandHandler("getchat", self.getchat_handler))
        self.app.add_handler(CommandHandler("getme", self.getme_handler))
        self.app.add_handler(CommandHandler("game", self.game_handler))
        self.app.add_handler(CommandHandler("quiz", self.quiz_handler))
        self.app.add_handler(CommandHandler("echo", self.echo_handler))
        self.app.add_handler(CommandHandler("keyboard", self.keyboard_handler))
        self.app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, self.message_handler))
        self._register_handlers()

    def _register_handlers(self):
        for attr_name in dir(self.api):
            func = getattr(self.api, attr_name)
            if callable(func) and getattr(func, "_is_handler", False):
                command = getattr(func, "_filter_command", None)
                if command:
                    self.app.add_handler(CommandHandler(command, self._wrap(func)))
                else:
                    self.app.add_handler(
                        MessageHandler(
                            filters.TEXT & ~filters.COMMAND, self._wrap(func)
                        )
                    )

    def _wrap(self, func: Callable):
        async def handler(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
            try:
                result = await func()
                if update.message:
                    await update.message.reply_text(
                        str(result.get("result", "No data"))
                    )
            except Exception as e:
                logger.error(f"Handler error: {e}")
                if update.message:
                    await update.message.reply_text("An error occurred.")

        return handler

    async def start_handler(
        self, update: Update, context: ContextTypes.DEFAULT_TYPE
    ) -> None:
        welcome_text = (
            "🎉 Welcome to the Telegram Bot! 🎉\n\n"
            "😊 We're excited to have you here! 😊\n\n"
            "🌟 Get ready for an amazing experience! 🌟\n\n"
            "🚀 " + "🚀" * 10 + "\n"
            "✨ " + "✨" * 20 + "\n"
            "🎈 " + "🎈" * 15 + "\n"
            "💫 " + "💫" * 10 + "\n"
        )
        keyboard = [
            [
                InlineKeyboardButton("🚀 Start Your Journey!", callback_data="start_button"),
                InlineKeyboardButton("🔄 Help", callback_data="help_button")
            ],
            [
                InlineKeyboardButton("� Photo", callback_data="photo_button"),
                InlineKeyboardButton("🎵 Audio", callback_data="audio_button")
            ],
            [
                InlineKeyboardButton("🎮 Game", callback_data="game_button"),
                InlineKeyboardButton("🧠 Quiz", callback_data="quiz_button")
            ],
            [
                InlineKeyboardButton("⌨️ Keyboard", callback_data="keyboard_button")
            ]
        ]
        reply_markup = InlineKeyboardMarkup(keyboard)
        if update.message:
            await update.message.reply_text(welcome_text, reply_markup=reply_markup)

    async def callback_handler(
        self, update: Update, context: ContextTypes.DEFAULT_TYPE
    ) -> None:
        query = update.callback_query
        if query:
            await query.answer()
            if query.data == "start_button":
                await query.edit_message_text(
                    text="🎉 Great! You've started your journey! 🎉\n\n"
                    "🌟 Let's explore what this bot can do! 🌟\n\n"
                    "🚀 " + "🚀" * 10 + "\n"
                    "✨ " + "✨" * 20
                )
            elif query.data == "help_button":
                help_text = (
                    "🤖 Bot Commands:\n\n"
                    "/start - Welcome message\n"
                    "/help - Show this help\n"
                    "/photo - Send a test photo\n"
                    "/audio - Send a test audio\n"
                    "/document - Send a test document\n"
                    "/video - Send a test video\n"
                    "/poll - Send a test poll\n"
                    "/dice - Roll a dice\n"
                    "/location - Send a test location\n"
                    "/venue - Send a test venue\n"
                    "/contact - Send a test contact\n"
                    "/animation - Send a test animation\n"
                    "/voice - Send a test voice\n"
                    "/videonote - Send a test video note\n"
                    "/mediagroup - Send a media group\n"
                    "/chataction - Send chat action\n"
                    "/getchat - Get chat info\n"
                    "/getme - Get bot info\n"
                    "/game - Play a game\n"
                    "/quiz - Take a quiz\n"
                    "/echo <text> - Echo your text\n"
                    "/keyboard - Show reply keyboard\n"
                )
                await query.edit_message_text(text=help_text)
            elif query.data == "photo_button":
                if query.message and isinstance(query.message, Message):
                    fake_update = Update(update_id=0, message=query.message)
                    await self.photo_handler(fake_update, context)
            elif query.data == "audio_button":
                if query.message and isinstance(query.message, Message):
                    fake_update = Update(update_id=0, message=query.message)
                    await self.audio_handler(fake_update, context)
            elif query.data == "game_button":
                if query.message and isinstance(query.message, Message):
                    fake_update = Update(update_id=0, message=query.message)
                    await self.game_handler(fake_update, context)
            elif query.data == "quiz_button":
                if query.message and isinstance(query.message, Message):
                    fake_update = Update(update_id=0, message=query.message)
                    await self.quiz_handler(fake_update, context)
            elif query.data == "keyboard_button":
                if query.message and isinstance(query.message, Message):
                    fake_update = Update(update_id=0, message=query.message)
                    await self.keyboard_handler(fake_update, context)

    async def help_handler(
        self, update: Update, context: ContextTypes.DEFAULT_TYPE
    ) -> None:
        help_text = (
            "🤖 Bot Commands:\n\n"
            "/start - Welcome message\n"
            "/help - Show this help\n"
            "/photo - Send a test photo\n"
            "/audio - Send a test audio\n"
            "/document - Send a test document\n"
            "/video - Send a test video\n"
            "/poll - Send a test poll\n"
            "/dice - Roll a dice\n"
            "/location - Send a test location\n"
            "/venue - Send a test venue\n"
            "/contact - Send a test contact\n"
            "/animation - Send a test animation\n"
            "/voice - Send a test voice\n"
            "/videonote - Send a test video note\n"
            "/mediagroup - Send a media group\n"
            "/chataction - Send chat action\n"
            "/getchat - Get chat info\n"
            "/getme - Get bot info\n"
            "/game - Play a game\n"
            "/quiz - Take a quiz\n"
            "/echo <text> - Echo your text\n"
            "/keyboard - Show reply keyboard\n"
        )
        if update.message:
            await update.message.reply_text(help_text)

    async def photo_handler(
        self, update: Update, context: ContextTypes.DEFAULT_TYPE
    ) -> None:
        if update.message:
            await self.api.send_photo(
                chat_id=update.message.chat.id,
                photo="https://via.placeholder.com/300",
                caption="Test photo 📸",
            )

    async def audio_handler(
        self, update: Update, context: ContextTypes.DEFAULT_TYPE
    ) -> None:
        if update.message:
            await self.api.send_audio(
                chat_id=update.message.chat.id,
                audio="https://www2.cs.uic.edu/~i101/SoundFiles/StarWars3.wav",
                caption="Test audio 🎵",
            )

    async def document_handler(
        self, update: Update, context: ContextTypes.DEFAULT_TYPE
    ) -> None:
        if update.message:
            await self.api.send_document(
                chat_id=update.message.chat.id,
                document="https://www.w3.org/WAI/ER/tests/xhtml/testfiles/resources/pdf/dummy.pdf",
                caption="Test document 📄",
            )

    async def video_handler(
        self, update: Update, context: ContextTypes.DEFAULT_TYPE
    ) -> None:
        if update.message:
            await self.api.send_video(
                chat_id=update.message.chat.id,
                video="https://commondatastorage.googleapis.com/gtv-videos-bucket/sample/BigBuckBunny.mp4",
                caption="Test video 🎥",
            )

    async def poll_handler(
        self, update: Update, context: ContextTypes.DEFAULT_TYPE
    ) -> None:
        if update.message:
            await self.api.send_poll(
                chat_id=update.message.chat.id,
                question="What's your favorite color?",
                options=["Red", "Blue", "Green", "Yellow"],
            )

    async def dice_handler(
        self, update: Update, context: ContextTypes.DEFAULT_TYPE
    ) -> None:
        if update.message:
            await self.api.send_dice(chat_id=update.message.chat.id)

    async def location_handler(
        self, update: Update, context: ContextTypes.DEFAULT_TYPE
    ) -> None:
        if update.message:
            await self.api.send_location(
                chat_id=update.message.chat.id, latitude=37.7749, longitude=-122.4194
            )

    async def venue_handler(
        self, update: Update, context: ContextTypes.DEFAULT_TYPE
    ) -> None:
        if update.message:
            await self.api.send_venue(
                chat_id=update.message.chat.id,
                latitude=37.7749,
                longitude=-122.4194,
                title="Golden Gate Park",
                address="San Francisco, CA",
            )

    async def contact_handler(
        self, update: Update, context: ContextTypes.DEFAULT_TYPE
    ) -> None:
        if update.message:
            await self.api.send_contact(
                chat_id=update.message.chat.id,
                phone_number="+1234567890",
                first_name="Test",
                last_name="Contact",
            )

    async def animation_handler(
        self, update: Update, context: ContextTypes.DEFAULT_TYPE
    ) -> None:
        if update.message:
            await self.api.send_animation(
                chat_id=update.message.chat.id,
                animation="https://media.giphy.com/media/26BRuo6sLetdllPAQ/giphy.gif",
                caption="Test animation 🎬",
            )

    async def voice_handler(
        self, update: Update, context: ContextTypes.DEFAULT_TYPE
    ) -> None:
        if update.message:
            await self.api.send_voice(
                chat_id=update.message.chat.id,
                voice="https://commondatastorage.googleapis.com/codeskulptor-assets/Epoq-Lepidoptera.ogg",
                caption="Test voice 🎤",
            )

    async def videonote_handler(
        self, update: Update, context: ContextTypes.DEFAULT_TYPE
    ) -> None:
        if update.message:
            await self.api.send_video_note(
                chat_id=update.message.chat.id,
                video_note="https://commondatastorage.googleapis.com/gtv-videos-bucket/sample/ForBiggerBlazes.mp4",
                length=30,
            )

    async def mediagroup_handler(
        self, update: Update, context: ContextTypes.DEFAULT_TYPE
    ) -> None:
        if update.message:
            media = [
                {"type": "photo", "media": "https://via.placeholder.com/300", "caption": "Photo 1"},
                {"type": "photo", "media": "https://via.placeholder.com/300", "caption": "Photo 2"},
            ]
            await self.api.send_media_group(chat_id=update.message.chat.id, media=media)

    async def chataction_handler(
        self, update: Update, context: ContextTypes.DEFAULT_TYPE
    ) -> None:
        if update.message:
            await self.api.send_chat_action(
                chat_id=update.message.chat.id, action="typing"
            )
            await asyncio.sleep(2)
            await update.message.reply_text("Done typing! ⌨️")

    async def getchat_handler(
        self, update: Update, context: ContextTypes.DEFAULT_TYPE
    ) -> None:
        if update.message:
            chat_info = await self.api.get_chat(chat_id=update.message.chat.id)
            await update.message.reply_text(f"Chat info: {chat_info}")

    async def getme_handler(
        self, update: Update, context: ContextTypes.DEFAULT_TYPE
    ) -> None:
        if update.message:
            bot_info = await self.api.get_me()
            await update.message.reply_text(f"Bot info: {bot_info}")

    async def game_handler(
        self, update: Update, context: ContextTypes.DEFAULT_TYPE
    ) -> None:
        if update.message:
            dice_result = await self.api.send_dice(chat_id=update.message.chat.id)
            value = dice_result.get("result", {}).get("dice", {}).get("value", 1)
            fortune = "Lucky!" if value > 3 else "Try again!"
            await update.message.reply_text(f"You rolled a {value}! {fortune} 🎲")

    async def quiz_handler(
        self, update: Update, context: ContextTypes.DEFAULT_TYPE
    ) -> None:
        if update.message:
            await self.api.send_poll(
                chat_id=update.message.chat.id,
                question="What is 2 + 2?",
                options=["3", "4", "5", "6"],
                correct_option_id=1,
                type="quiz",
            )

    async def echo_handler(
        self, update: Update, context: ContextTypes.DEFAULT_TYPE
    ) -> None:
        if update.message and update.message.text:
            text = update.message.text
            if text.startswith("/echo "):
                echo_text = text[6:]
                await update.message.reply_text(echo_text)

    async def keyboard_handler(
        self, update: Update, context: ContextTypes.DEFAULT_TYPE
    ) -> None:
        if update.message:
            keyboard = [
                [KeyboardButton("📸 Photo"), KeyboardButton("🎵 Audio")],
                [KeyboardButton("📄 Document"), KeyboardButton("🎥 Video")],
                [KeyboardButton("📊 Poll"), KeyboardButton("🎲 Dice")],
                [KeyboardButton("📍 Location"), KeyboardButton("🏢 Venue")],
                [KeyboardButton("📞 Contact"), KeyboardButton("🎬 Animation")],
                [KeyboardButton("🎤 Voice"), KeyboardButton("📹 Video Note")],
                [KeyboardButton("🖼️ Media Group"), KeyboardButton("⌨️ Chat Action")],
                [KeyboardButton("ℹ️ Get Chat"), KeyboardButton("🤖 Get Me")],
                [KeyboardButton("🎮 Game"), KeyboardButton("🧠 Quiz")],
                [KeyboardButton("🔄 Help"), KeyboardButton("❌ Remove Keyboard")]
            ]
            reply_markup = ReplyKeyboardMarkup(keyboard, resize_keyboard=True, one_time_keyboard=False)
            await update.message.reply_text("Choose an option:", reply_markup=reply_markup)

    async def message_handler(
        self, update: Update, context: ContextTypes.DEFAULT_TYPE
    ) -> None:
        if update.message and update.message.text:
            text = update.message.text
            if text == "📸 Photo":
                await self.photo_handler(update, context)
            elif text == "🎵 Audio":
                await self.audio_handler(update, context)
            elif text == "📄 Document":
                await self.document_handler(update, context)
            elif text == "🎥 Video":
                await self.video_handler(update, context)
            elif text == "📊 Poll":
                await self.poll_handler(update, context)
            elif text == "🎲 Dice":
                await self.dice_handler(update, context)
            elif text == "📍 Location":
                await self.location_handler(update, context)
            elif text == "🏢 Venue":
                await self.venue_handler(update, context)
            elif text == "📞 Contact":
                await self.contact_handler(update, context)
            elif text == "🎬 Animation":
                await self.animation_handler(update, context)
            elif text == "🎤 Voice":
                await self.voice_handler(update, context)
            elif text == "📹 Video Note":
                await self.videonote_handler(update, context)
            elif text == "🖼️ Media Group":
                await self.mediagroup_handler(update, context)
            elif text == "⌨️ Chat Action":
                await self.chataction_handler(update, context)
            elif text == "ℹ️ Get Chat":
                await self.getchat_handler(update, context)
            elif text == "🤖 Get Me":
                await self.getme_handler(update, context)
            elif text == "🎮 Game":
                await self.game_handler(update, context)
            elif text == "🧠 Quiz":
                await self.quiz_handler(update, context)
            elif text == "🔄 Help":
                await self.help_handler(update, context)
            elif text == "❌ Remove Keyboard":
                reply_markup = ReplyKeyboardMarkup([], resize_keyboard=True, one_time_keyboard=True)
                await update.message.reply_text("Keyboard removed.", reply_markup=reply_markup)

    def run(self):
        self.app.run_polling()


# Usage
if __name__ == "__main__":
    load_dotenv()

    TOKEN = os.getenv("TELEGRAM_BOT_TOKEN", "Unset")
    bot = TelegramBotApp(TOKEN)
    bot.run()
