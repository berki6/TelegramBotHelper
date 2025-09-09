import json
import logging
import asyncio
import random
import os
import sqlite3
import sys
import subprocess
import signal
from typing import Optional, Dict, Any, Callable
import aiohttp
from dotenv import load_dotenv
from telegram import (
    Update,
    InlineKeyboardMarkup,
    InlineKeyboardButton,
    ReplyKeyboardMarkup,
    KeyboardButton,
    Message,
)
from telegram.ext import (
    ApplicationBuilder,
    CommandHandler,
    MessageHandler,
    CallbackQueryHandler,
    filters,
    ContextTypes,
)
from datetime import datetime, date

"""
Advanced Telegram Bot Project
=============================

This is a comprehensive Telegram bot implementation showcasing various Telegram Bot API methods.
Features include:
- Async operations for high performance
- Interactive games (number guessing)
- User statistics tracking
- Admin commands for broadcasting and setting commands
- Extensive media handling (photos, videos, audio, etc.)
- Inline and reply keyboards
- Polls and quizzes
- Message editing and deletion demonstrations
- Error handling and logging
- Modular design with API wrapper and app classes

Technologies: Python, asyncio, aiohttp, python-telegram-bot, dotenv

Author: [Your Name]
Date: September 2025
"""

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
        self.conn = sqlite3.connect("database.db", check_same_thread=False)
        self.create_tables()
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
        self.app.add_handler(CommandHandler("guess", self.guess_handler))
        self.app.add_handler(CommandHandler("stats", self.stats_handler))
        self.app.add_handler(CommandHandler("admin", self.admin_handler))
        self.app.add_handler(CommandHandler("broadcast", self.broadcast_handler))
        self.app.add_handler(CommandHandler("setcommands", self.setcommands_handler))
        self.app.add_handler(CommandHandler("restart", self.restart_handler))
        self.app.add_handler(CommandHandler("editmessage", self.editmessage_handler))
        self.app.add_handler(
            CommandHandler("deletemessage", self.deletemessage_handler)
        )
        self.app.add_handler(CommandHandler("quiz", self.quiz_handler))
        self.app.add_handler(CommandHandler("echo", self.echo_handler))
        self.app.add_handler(CommandHandler("keyboard", self.keyboard_handler))
        self.app.add_handler(CommandHandler("addexpense", self.addexpense_handler))
        self.app.add_handler(CommandHandler("expenses", self.expenses_handler))
        self.app.add_handler(CommandHandler("workout", self.workout_handler))
        self.app.add_handler(CommandHandler("workouts", self.workouts_handler))
        self.app.add_handler(CommandHandler("recipe", self.recipe_handler))
        self.app.add_handler(CommandHandler("learn", self.learn_handler))
        self.app.add_handler(CommandHandler("weather", self.weather_handler))
        self.app.add_handler(CommandHandler("news", self.news_handler))
        self.app.add_handler(CommandHandler("convert", self.convert_handler))
        self.app.add_handler(CommandHandler("remind", self.remind_handler))
        self.app.add_handler(CommandHandler("reminders", self.reminders_handler))
        self.app.add_handler(CommandHandler("todo", self.todo_handler))
        self.app.add_handler(CommandHandler("calc", self.calc_handler))
        self.app.add_handler(CommandHandler("translate", self.translate_handler))
        self.app.add_handler(CommandHandler("joke", self.joke_handler))
        self.app.add_handler(CommandHandler("quote", self.quote_handler))
        self.app.add_handler(CommandHandler("fact", self.fact_handler))
        self.app.add_handler(CommandHandler("motivate", self.motivate_handler))
        self.app.add_handler(CommandHandler("timezone", self.timezone_handler))
        self.app.add_handler(CommandHandler("unit", self.unit_handler))
        self.app.add_handler(CommandHandler("password", self.password_handler))
        self.app.add_handler(CommandHandler("qr", self.qr_handler))
        self.app.add_handler(CommandHandler("define", self.define_handler))
        self.app.add_handler(CommandHandler("solve", self.solve_handler))
        self.app.add_handler(CommandHandler("snippet", self.snippet_handler))
        self.app.add_handler(CommandHandler("event", self.event_handler))
        self.app.add_handler(CommandHandler("habit", self.habit_handler))
        self.app.add_handler(
            MessageHandler(filters.TEXT & ~filters.COMMAND, self.message_handler)
        )
        self._register_handlers()

    def get_admin_ids(self):
        """Get list of admin user IDs. Add your Telegram user ID here to gain admin access."""
        return [723263240]  # Replace with actual admin IDs

    def create_tables(self):
        cursor = self.conn.cursor()
        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS users (
                user_id INTEGER PRIMARY KEY,
                games_won INTEGER DEFAULT 0
            )
        """
        )
        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS game_state (
                user_id INTEGER PRIMARY KEY,
                game_number INTEGER,
                attempts INTEGER DEFAULT 0
            )
        """
        )
        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS expenses (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER,
                amount REAL,
                category TEXT,
                date TEXT DEFAULT CURRENT_TIMESTAMP
            )
        """
        )
        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS workouts (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER,
                exercise TEXT,
                reps INTEGER,
                date TEXT DEFAULT CURRENT_TIMESTAMP
            )
        """
        )
        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS reminders (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER,
                message TEXT,
                remind_time TEXT,
                created_at TEXT DEFAULT CURRENT_TIMESTAMP
            )
        """
        )
        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS todos (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER,
                task TEXT,
                completed INTEGER DEFAULT 0,
                created_at TEXT DEFAULT CURRENT_TIMESTAMP
            )
        """
        )
        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS snippets (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER,
                name TEXT,
                code TEXT,
                created_at TEXT DEFAULT CURRENT_TIMESTAMP
            )
        """
        )
        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS events (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER,
                event_date TEXT,
                event_text TEXT,
                created_at TEXT DEFAULT CURRENT_TIMESTAMP
            )
        """
        )
        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS habits (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER,
                habit_name TEXT,
                streak INTEGER DEFAULT 0,
                last_checked TEXT,
                created_at TEXT DEFAULT CURRENT_TIMESTAMP
            )
        """
        )
        self.conn.commit()

    def register_user(self, user_id):
        cursor = self.conn.cursor()
        cursor.execute("INSERT OR IGNORE INTO users (user_id) VALUES (?)", (user_id,))
        self.conn.commit()

    def get_user_stats(self, user_id):
        cursor = self.conn.cursor()
        cursor.execute("SELECT games_won FROM users WHERE user_id = ?", (user_id,))
        row = cursor.fetchone()
        return row[0] if row else 0

    def update_user_stats(self, user_id, games_won):
        cursor = self.conn.cursor()
        cursor.execute(
            "UPDATE users SET games_won = ? WHERE user_id = ?", (games_won, user_id)
        )
        self.conn.commit()

    def get_game_state(self, user_id):
        cursor = self.conn.cursor()
        cursor.execute(
            "SELECT game_number, attempts FROM game_state WHERE user_id = ?", (user_id,)
        )
        row = cursor.fetchone()
        return row if row else None

    def set_game_state(self, user_id, game_number, attempts):
        cursor = self.conn.cursor()
        cursor.execute(
            "INSERT OR REPLACE INTO game_state (user_id, game_number, attempts) VALUES (?, ?, ?)",
            (user_id, game_number, attempts),
        )
        self.conn.commit()

    def clear_game_state(self, user_id):
        cursor = self.conn.cursor()
        cursor.execute("DELETE FROM game_state WHERE user_id = ?", (user_id,))
        self.conn.commit()

    def get_all_users(self):
        cursor = self.conn.cursor()
        cursor.execute("SELECT user_id FROM users")
        return [row[0] for row in cursor.fetchall()]

    def add_expense(self, user_id, amount, category):
        cursor = self.conn.cursor()
        cursor.execute(
            "INSERT INTO expenses (user_id, amount, category) VALUES (?, ?, ?)",
            (user_id, amount, category),
        )
        self.conn.commit()

    def get_expenses(self, user_id):
        cursor = self.conn.cursor()
        cursor.execute(
            "SELECT amount, category, date FROM expenses WHERE user_id = ? ORDER BY date DESC",
            (user_id,),
        )
        return cursor.fetchall()

    def add_workout(self, user_id, exercise, reps):
        cursor = self.conn.cursor()
        cursor.execute(
            "INSERT INTO workouts (user_id, exercise, reps) VALUES (?, ?, ?)",
            (user_id, exercise, reps),
        )
        self.conn.commit()

    def get_workouts(self, user_id):
        cursor = self.conn.cursor()
        cursor.execute(
            "SELECT exercise, reps, date FROM workouts WHERE user_id = ? ORDER BY date DESC",
            (user_id,),
        )
        return cursor.fetchall()

    def add_reminder(self, user_id, message, remind_time):
        cursor = self.conn.cursor()
        cursor.execute(
            "INSERT INTO reminders (user_id, message, remind_time) VALUES (?, ?, ?)",
            (user_id, message, remind_time),
        )
        self.conn.commit()

    def get_reminders(self, user_id):
        cursor = self.conn.cursor()
        cursor.execute(
            "SELECT id, message, remind_time FROM reminders WHERE user_id = ? ORDER BY remind_time",
            (user_id,),
        )
        return cursor.fetchall()

    def delete_reminder(self, reminder_id, user_id):
        cursor = self.conn.cursor()
        cursor.execute(
            "DELETE FROM reminders WHERE id = ? AND user_id = ?", (reminder_id, user_id)
        )
        self.conn.commit()

    def add_todo(self, user_id, task):
        cursor = self.conn.cursor()
        cursor.execute(
            "INSERT INTO todos (user_id, task) VALUES (?, ?)", (user_id, task)
        )
        self.conn.commit()

    def get_todos(self, user_id):
        cursor = self.conn.cursor()
        cursor.execute(
            "SELECT id, task, completed FROM todos WHERE user_id = ? ORDER BY created_at",
            (user_id,),
        )
        return cursor.fetchall()

    def complete_todo(self, todo_id, user_id):
        cursor = self.conn.cursor()
        cursor.execute(
            "UPDATE todos SET completed = 1 WHERE id = ? AND user_id = ?",
            (todo_id, user_id),
        )
        self.conn.commit()

    def save_snippet(self, user_id, name, code):
        cursor = self.conn.cursor()
        cursor.execute(
            "INSERT INTO snippets (user_id, name, code) VALUES (?, ?, ?)",
            (user_id, name, code),
        )
        self.conn.commit()

    def get_snippet(self, user_id, name):
        cursor = self.conn.cursor()
        cursor.execute(
            "SELECT code FROM snippets WHERE user_id = ? AND name = ?", (user_id, name)
        )
        row = cursor.fetchone()
        return row[0] if row else None

    def add_event(self, user_id, event_date, event_text):
        cursor = self.conn.cursor()
        cursor.execute(
            "INSERT INTO events (user_id, event_date, event_text) VALUES (?, ?, ?)",
            (user_id, event_date, event_text),
        )
        self.conn.commit()

    def get_events(self, user_id):
        cursor = self.conn.cursor()
        cursor.execute(
            "SELECT event_date, event_text FROM events WHERE user_id = ? ORDER BY event_date",
            (user_id,),
        )
        return cursor.fetchall()

    def add_habit(self, user_id, habit_name):
        cursor = self.conn.cursor()
        cursor.execute(
            "INSERT INTO habits (user_id, habit_name) VALUES (?, ?)",
            (user_id, habit_name),
        )
        self.conn.commit()

    def check_habit(self, user_id, habit_name):
        cursor = self.conn.cursor()
        cursor.execute(
            "SELECT id, streak, last_checked FROM habits WHERE user_id = ? AND habit_name = ?",
            (user_id, habit_name),
        )
        row = cursor.fetchone()
        if row:
            habit_id, streak, last_checked = row
            from datetime import datetime, date

            today = date.today().isoformat()
            if last_checked != today:
                streak += 1
                cursor.execute(
                    "UPDATE habits SET streak = ?, last_checked = ? WHERE id = ?",
                    (streak, today, habit_id),
                )
                self.conn.commit()
                return f"✅ Habit '{habit_name}' checked! Streak: {streak}"
            else:
                return f"⚠️ You already checked '{habit_name}' today. Streak: {streak}"
        else:
            return f"❌ Habit '{habit_name}' not found. Add it first with /habit add <habit>"

    def get_habit_stats(self, user_id):
        cursor = self.conn.cursor()
        cursor.execute(
            "SELECT habit_name, streak FROM habits WHERE user_id = ?", (user_id,)
        )
        return cursor.fetchall()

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
                InlineKeyboardButton(
                    "🚀 Start Your Journey!", callback_data="start_button"
                ),
                InlineKeyboardButton("🔄 Help", callback_data="help_button"),
            ],
            [
                InlineKeyboardButton("📸 Photo", callback_data="photo_button"),
                InlineKeyboardButton("🎵 Audio", callback_data="audio_button"),
                InlineKeyboardButton("🎮 Game", callback_data="game_button"),
            ],
            [
                InlineKeyboardButton("🌤️ Weather", callback_data="weather_button"),
                InlineKeyboardButton("📰 News", callback_data="news_button"),
                InlineKeyboardButton("💱 Convert", callback_data="convert_button"),
            ],
            [
                InlineKeyboardButton("⏰ Remind", callback_data="remind_button"),
                InlineKeyboardButton("📝 Todo", callback_data="todo_button"),
                InlineKeyboardButton("🧮 Calc", callback_data="calc_button"),
            ],
            [
                InlineKeyboardButton("🌐 Translate", callback_data="translate_button"),
                InlineKeyboardButton("😂 Joke", callback_data="joke_button"),
                InlineKeyboardButton("💭 Quote", callback_data="quote_button"),
            ],
            [
                InlineKeyboardButton("🤓 Fact", callback_data="fact_button"),
                InlineKeyboardButton("🚀 Motivate", callback_data="motivate_button"),
                InlineKeyboardButton("🕐 Timezone", callback_data="timezone_button"),
            ],
            [
                InlineKeyboardButton("🔄 Unit", callback_data="unit_button"),
                InlineKeyboardButton("🔐 Password", callback_data="password_button"),
                InlineKeyboardButton("📱 QR", callback_data="qr_button"),
            ],
            [
                InlineKeyboardButton("📖 Define", callback_data="define_button"),
                InlineKeyboardButton("🧮 Solve", callback_data="solve_button"),
                InlineKeyboardButton("💾 Snippet", callback_data="snippet_button"),
            ],
            [
                InlineKeyboardButton("📅 Event", callback_data="event_button"),
                InlineKeyboardButton("🎯 Habit", callback_data="habit_button"),
                InlineKeyboardButton("⌨️ Keyboard", callback_data="keyboard_button"),
            ],
        ]
        reply_markup = InlineKeyboardMarkup(keyboard)
        if update.message:
            if update.effective_user:
                self.register_user(update.effective_user.id)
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
                    "/game - Start a number guessing game\n"
                    "/guess <number> - Guess a number in the game\n"
                    "/stats - Show your game stats\n"
                    "/addexpense <amount> <category> - Add an expense\n"
                    "/expenses - View your expenses\n"
                    "/workout <exercise> <reps> - Log a workout\n"
                    "/workouts - View your workouts\n"
                    "/recipe <ingredient> - Get a recipe\n"
                    "/learn <command> - Learn how to use a specific command with examples\n"
                    "/admin - Admin commands (if admin)\n"
                    "/broadcast <message> - Broadcast message (admin only)\n"
                    "/setcommands - Set bot commands (admin only)\n"
                    "/editmessage - Demonstrate message editing\n"
                    "/deletemessage - Demonstrate message deletion\n"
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
            elif query.data == "weather_button":
                if query.message and isinstance(query.message, Message):
                    fake_update = Update(update_id=0, message=query.message)
                    await self.weather_handler(fake_update, context)
            elif query.data == "news_button":
                if query.message and isinstance(query.message, Message):
                    fake_update = Update(update_id=0, message=query.message)
                    await self.news_handler(fake_update, context)
            elif query.data == "convert_button":
                if query.message and isinstance(query.message, Message):
                    fake_update = Update(update_id=0, message=query.message)
                    await self.convert_handler(fake_update, context)
            elif query.data == "remind_button":
                if query.message and isinstance(query.message, Message):
                    fake_update = Update(update_id=0, message=query.message)
                    await self.remind_handler(fake_update, context)
            elif query.data == "todo_button":
                if query.message and isinstance(query.message, Message):
                    fake_update = Update(update_id=0, message=query.message)
                    await self.todo_handler(fake_update, context)
            elif query.data == "calc_button":
                if query.message and isinstance(query.message, Message):
                    fake_update = Update(update_id=0, message=query.message)
                    await self.calc_handler(fake_update, context)
            elif query.data == "translate_button":
                if query.message and isinstance(query.message, Message):
                    fake_update = Update(update_id=0, message=query.message)
                    await self.translate_handler(fake_update, context)
            elif query.data == "joke_button":
                if query.message and isinstance(query.message, Message):
                    fake_update = Update(update_id=0, message=query.message)
                    await self.joke_handler(fake_update, context)
            elif query.data == "quote_button":
                if query.message and isinstance(query.message, Message):
                    fake_update = Update(update_id=0, message=query.message)
                    await self.quote_handler(fake_update, context)
            elif query.data == "fact_button":
                if query.message and isinstance(query.message, Message):
                    fake_update = Update(update_id=0, message=query.message)
                    await self.fact_handler(fake_update, context)
            elif query.data == "motivate_button":
                if query.message and isinstance(query.message, Message):
                    fake_update = Update(update_id=0, message=query.message)
                    await self.motivate_handler(fake_update, context)
            elif query.data == "timezone_button":
                if query.message and isinstance(query.message, Message):
                    fake_update = Update(update_id=0, message=query.message)
                    await self.timezone_handler(fake_update, context)
            elif query.data == "unit_button":
                if query.message and isinstance(query.message, Message):
                    fake_update = Update(update_id=0, message=query.message)
                    await self.unit_handler(fake_update, context)
            elif query.data == "password_button":
                if query.message and isinstance(query.message, Message):
                    fake_update = Update(update_id=0, message=query.message)
                    await self.password_handler(fake_update, context)
            elif query.data == "qr_button":
                if query.message and isinstance(query.message, Message):
                    fake_update = Update(update_id=0, message=query.message)
                    await self.qr_handler(fake_update, context)
            elif query.data == "define_button":
                if query.message and isinstance(query.message, Message):
                    fake_update = Update(update_id=0, message=query.message)
                    await self.define_handler(fake_update, context)
            elif query.data == "solve_button":
                if query.message and isinstance(query.message, Message):
                    fake_update = Update(update_id=0, message=query.message)
                    await self.solve_handler(fake_update, context)
            elif query.data == "snippet_button":
                if query.message and isinstance(query.message, Message):
                    fake_update = Update(update_id=0, message=query.message)
                    await self.snippet_handler(fake_update, context)
            elif query.data == "event_button":
                if query.message and isinstance(query.message, Message):
                    fake_update = Update(update_id=0, message=query.message)
                    await self.event_handler(fake_update, context)
            elif query.data == "habit_button":
                if query.message and isinstance(query.message, Message):
                    fake_update = Update(update_id=0, message=query.message)
                    await self.habit_handler(fake_update, context)
            elif query.data == "keyboard_button":
                if query.message and isinstance(query.message, Message):
                    fake_update = Update(update_id=0, message=query.message)
                    await self.keyboard_handler(fake_update, context)

    async def help_handler(
        self, update: Update, context: ContextTypes.DEFAULT_TYPE
    ) -> None:
        help_text = (
            "🤖 Bot Commands:\n\n"
            "**Core Commands:**\n"
            "/start - Welcome message\n"
            "/help - Show this help\n"
            "/learn <command> - Learn how to use a specific command\n\n"
            "**Media & Content:**\n"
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
            "/chataction - Send chat action\n\n"
            "**Games & Fun:**\n"
            "/game - Start a number guessing game\n"
            "/guess <number> - Guess a number in the game\n"
            "/stats - Show your game stats\n"
            "/quiz - Take a quiz\n"
            "/joke - Get a random joke\n"
            "/quote - Get an inspirational quote\n"
            "/fact - Get a random fact\n"
            "/motivate - Get motivational message\n\n"
            "**Productivity:**\n"
            "/todo add <task> - Add a todo item\n"
            "/todo list - List your todos\n"
            "/todo done <id> - Mark todo as done\n"
            "/remind <time> <message> - Set a reminder\n"
            "/reminders - List your reminders\n"
            "/event add <date> <event> - Add an event\n"
            "/event list - List your events\n"
            "/habit add <habit> - Add a habit to track\n"
            "/habit check <habit> - Check off a habit\n"
            "/habit stats - View habit streaks\n\n"
            "**Finance & Health:**\n"
            "/addexpense <amount> <category> - Add an expense\n"
            "/expenses - View your expenses\n"
            "/workout <exercise> <reps> - Log a workout\n"
            "/workouts - View your workouts\n"
            "/recipe <ingredient> - Get a recipe\n\n"
            "**Utilities:**\n"
            "/calc <expression> - Calculate math expression\n"
            "/convert <amount> <from> <to> - Currency conversion\n"
            "/unit <value> <from> <to> - Unit conversion\n"
            "/translate <text> <from> <to> - Translate text\n"
            "/define <word> - Get word definition\n"
            "/solve <equation> - Solve math equation\n"
            "/password <length> - Generate password\n"
            "/qr <text> - Generate QR code\n"
            "/weather <city> - Get weather info\n"
            "/news - Get news headlines\n"
            "/timezone <city> - Get timezone info\n\n"
            "**Code & Development:**\n"
            "/snippet save <name> <code> - Save code snippet\n"
            "/snippet get <name> - Retrieve code snippet\n\n"
            "**Admin Commands:**\n"
            "/admin - Admin commands (if admin)\n"
            "/broadcast <message> - Broadcast message (admin only)\n"
            "/setcommands - Set bot commands (admin only)\n"
            "/editmessage - Demonstrate message editing\n"
            "/deletemessage - Demonstrate message deletion\n"
            "/echo <text> - Echo your text\n"
            "/keyboard - Show reply keyboard\n"
            "/getchat - Get chat info\n"
            "/getme - Get bot info\n"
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
                {
                    "type": "photo",
                    "media": "https://via.placeholder.com/300",
                    "caption": "Photo 1",
                },
                {
                    "type": "photo",
                    "media": "https://via.placeholder.com/300",
                    "caption": "Photo 2",
                },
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
        if update.message and update.effective_user:
            user_id = update.effective_user.id
            game_state = self.get_game_state(user_id)
            if game_state is None:
                # Start a new game
                number = random.randint(1, 100)
                self.set_game_state(user_id, number, 0)
                await update.message.reply_text(
                    "🎮 I've thought of a number between 1 and 100. Guess it! Send /guess <number>"
                )
            else:
                await update.message.reply_text(
                    "You already have a game in progress. Send /guess <number> to continue."
                )

    async def guess_handler(
        self, update: Update, context: ContextTypes.DEFAULT_TYPE
    ) -> None:
        if update.message and update.message.text and update.effective_user:
            user_id = update.effective_user.id
            game_state = self.get_game_state(user_id)
            if game_state:
                try:
                    guess = int(update.message.text.split()[1])
                    game_number, attempts = game_state
                    attempts += 1
                    if guess < game_number:
                        self.set_game_state(user_id, game_number, attempts)
                        await update.message.reply_text("Too low! Try again.")
                    elif guess > game_number:
                        self.set_game_state(user_id, game_number, attempts)
                        await update.message.reply_text("Too high! Try again.")
                    else:
                        await update.message.reply_text(
                            f"🎉 Correct! You guessed it in {attempts} attempts."
                        )
                        # Update stats
                        games_won = self.get_user_stats(user_id) + 1
                        self.update_user_stats(user_id, games_won)
                        self.clear_game_state(user_id)
                except (IndexError, ValueError):
                    await update.message.reply_text("Please send /guess <number>")
            else:
                await update.message.reply_text(
                    "No game in progress. Send /game to start."
                )

    async def stats_handler(
        self, update: Update, context: ContextTypes.DEFAULT_TYPE
    ) -> None:
        if update.message and update.effective_user:
            user_id = update.effective_user.id
            games_won = self.get_user_stats(user_id)
            await update.message.reply_text(f"📊 Your stats:\nGames won: {games_won}")

    async def admin_handler(
        self, update: Update, context: ContextTypes.DEFAULT_TYPE
    ) -> None:
        if update.message and update.effective_user:
            # Simple admin check: assume user id is admin
            admin_ids = self.get_admin_ids()
            if update.effective_user.id in admin_ids:
                await update.message.reply_text(
                    "Admin commands:\n/broadcast <message> - Send message to all users\n/setcommands - Set bot commands\n/restart - Restart the bot"
                )
            else:
                await update.message.reply_text(
                    f"You are not an admin. Your ID: {update.effective_user.id}"
                )

    async def broadcast_handler(
        self, update: Update, context: ContextTypes.DEFAULT_TYPE
    ) -> None:
        if update.message and update.message.text and update.effective_user:
            admin_ids = self.get_admin_ids()
            if update.effective_user.id in admin_ids:
                if not context.args:
                    await update.message.reply_text(
                        "Please provide a message to broadcast."
                    )
                    return
                message = " ".join(context.args)
                users = [
                    uid
                    for uid in self.get_all_users()
                    if uid != update.effective_user.id
                ]
                for user_id in users:
                    try:
                        await self.api.send_message(
                            chat_id=user_id, text=f"Broadcast: {message}"
                        )
                    except Exception as e:
                        logger.error(f"Failed to send to {user_id}: {e}")
                await update.message.reply_text(
                    f"Broadcasted to {len(users)} users: {message}"
                )
            else:
                await update.message.reply_text(
                    f"You are not an admin. Your ID: {update.effective_user.id}"
                )

    async def setcommands_handler(
        self, update: Update, context: ContextTypes.DEFAULT_TYPE
    ) -> None:
        if update.message and update.effective_user:
            admin_ids = self.get_admin_ids()
            if update.effective_user.id in admin_ids:
                commands = [
                    {"command": "start", "description": "Start the bot"},
                    {"command": "help", "description": "Show help"},
                    {"command": "learn", "description": "Learn how to use commands"},
                    {"command": "photo", "description": "Send test photo"},
                    {"command": "audio", "description": "Send test audio"},
                    {"command": "document", "description": "Send test document"},
                    {"command": "video", "description": "Send test video"},
                    {"command": "poll", "description": "Send test poll"},
                    {"command": "dice", "description": "Roll dice"},
                    {"command": "location", "description": "Send test location"},
                    {"command": "venue", "description": "Send test venue"},
                    {"command": "contact", "description": "Send test contact"},
                    {"command": "animation", "description": "Send test animation"},
                    {"command": "voice", "description": "Send test voice"},
                    {"command": "videonote", "description": "Send test video note"},
                    {"command": "mediagroup", "description": "Send media group"},
                    {"command": "chataction", "description": "Send chat action"},
                    {"command": "getchat", "description": "Get chat info"},
                    {"command": "getme", "description": "Get bot info"},
                    {"command": "game", "description": "Play guessing game"},
                    {"command": "guess", "description": "Guess number in game"},
                    {"command": "stats", "description": "Show game stats"},
                    {"command": "quiz", "description": "Take quiz"},
                    {"command": "joke", "description": "Get random joke"},
                    {"command": "quote", "description": "Get inspirational quote"},
                    {"command": "fact", "description": "Get random fact"},
                    {"command": "motivate", "description": "Get motivational message"},
                    {"command": "todo", "description": "Manage todos"},
                    {"command": "remind", "description": "Set reminder"},
                    {"command": "reminders", "description": "List reminders"},
                    {"command": "event", "description": "Manage events"},
                    {"command": "habit", "description": "Track habits"},
                    {"command": "addexpense", "description": "Add expense"},
                    {"command": "expenses", "description": "View expenses"},
                    {"command": "workout", "description": "Log workout"},
                    {"command": "workouts", "description": "View workouts"},
                    {"command": "recipe", "description": "Get recipe"},
                    {"command": "calc", "description": "Calculate expression"},
                    {"command": "convert", "description": "Convert currency"},
                    {"command": "unit", "description": "Convert units"},
                    {"command": "translate", "description": "Translate text"},
                    {"command": "define", "description": "Define word"},
                    {"command": "solve", "description": "Solve equation"},
                    {"command": "password", "description": "Generate password"},
                    {"command": "qr", "description": "Generate QR code"},
                    {"command": "weather", "description": "Get weather"},
                    {"command": "news", "description": "Get news"},
                    {"command": "timezone", "description": "Get timezone"},
                    {"command": "snippet", "description": "Manage code snippets"},
                    {"command": "admin", "description": "Admin commands"},
                    {"command": "broadcast", "description": "Broadcast message"},
                    {"command": "setcommands", "description": "Set bot commands"},
                    {
                        "command": "restart",
                        "description": "Restart the bot (admin only)",
                    },
                    {"command": "editmessage", "description": "Edit message demo"},
                    {"command": "deletemessage", "description": "Delete message demo"},
                    {"command": "echo", "description": "Echo text"},
                    {"command": "keyboard", "description": "Show keyboard"},
                ]
                await self.api.set_my_commands(commands=commands)
                await update.message.reply_text("Commands set! ✅")
            else:
                await update.message.reply_text(
                    f"You are not an admin. Your ID: {update.effective_user.id} ❌"
                )

    async def restart_handler(
        self, update: Update, context: ContextTypes.DEFAULT_TYPE
    ) -> None:
        if update.message and update.effective_user:
            admin_ids = self.get_admin_ids()
            if update.effective_user.id in admin_ids:
                await update.message.reply_text(
                    "🔄 Restarting bot... Please wait a moment."
                )
                logger.info(
                    f"Bot restart initiated by admin {update.effective_user.id}"
                )

                # Send restart confirmation
                try:
                    await update.message.reply_text(
                        "✅ Bot is restarting... Check back in a few seconds!"
                    )
                except:
                    pass  # Message might not send if bot is shutting down

                # Small delay to ensure message is sent
                await asyncio.sleep(1)

                # Close database connection
                if hasattr(self, "conn"):
                    self.conn.close()

                # Stop the application gracefully
                try:
                    await self.app.stop()
                    await self.app.shutdown()
                except Exception as e:
                    logger.error(f"Error stopping application: {e}")

                # Cancel all pending tasks to prevent "Task was destroyed but it is pending" error
                try:
                    loop = asyncio.get_running_loop()
                    current_task = asyncio.current_task(loop)
                    pending_tasks = [
                        t
                        for t in asyncio.all_tasks(loop)
                        if t != current_task and not t.done()
                    ]
                    for task in pending_tasks:
                        task.cancel()
                    # Don't wait for cancellation, just proceed to exit
                except Exception as e:
                    logger.error(f"Error cancelling tasks: {e}")

                # Wait a bit for cleanup
                await asyncio.sleep(0.1)

                # Force restart by creating a subprocess that will replace this one
                try:
                    import subprocess
                    import signal
                    import os

                    # Get the current Python executable and script path
                    python_exe = sys.executable
                    script_path = sys.argv[0]

                    # Start a new process
                    subprocess.Popen([python_exe, script_path], start_new_session=True)

                    # Terminate this process forcefully but cleanly
                    os._exit(0)

                except Exception as e:
                    logger.error(f"Failed to restart bot: {e}")
                    # If restart fails, at least exit gracefully
                    os._exit(1)
            else:
                await update.message.reply_text(
                    f"You are not an admin. Your ID: {update.effective_user.id} ❌"
                )

    async def editmessage_handler(
        self, update: Update, context: ContextTypes.DEFAULT_TYPE
    ) -> None:
        if update.message:
            sent_message = await update.message.reply_text(
                "This message will be edited in 3 seconds..."
            )
            await asyncio.sleep(3)
            await self.api.edit_message_text(
                chat_id=update.message.chat.id,
                message_id=sent_message.message_id,
                text="Edited message! ✏️",
            )

    async def deletemessage_handler(
        self, update: Update, context: ContextTypes.DEFAULT_TYPE
    ) -> None:
        if update.message:
            sent_message = await update.message.reply_text(
                "This message will be deleted in 3 seconds..."
            )
            await asyncio.sleep(3)
            await self.api.delete_message(
                chat_id=update.message.chat.id, message_id=sent_message.message_id
            )

    async def echo_handler(
        self, update: Update, context: ContextTypes.DEFAULT_TYPE
    ) -> None:
        if update.message and update.message.text:
            text = update.message.text
            if text.startswith("/echo "):
                echo_text = text[6:]
                await update.message.reply_text(echo_text)

    async def quiz_handler(
        self, update: Update, context: ContextTypes.DEFAULT_TYPE
    ) -> None:
        if update.message:
            question = "What is the capital of France?"
            options = ["Berlin", "London", "Paris", "Rome"]
            correct_option_id = 2  # Paris
            await self.api.send_poll(
                chat_id=update.message.chat.id,
                question=question,
                options=options,
                type="quiz",
                correct_option_id=correct_option_id,
                explanation="Paris is the capital of France.",
            )

    async def addexpense_handler(
        self, update: Update, context: ContextTypes.DEFAULT_TYPE
    ) -> None:
        if update.message and update.effective_user:
            if not context.args or len(context.args) < 2:
                await update.message.reply_text(
                    "Usage: /addexpense <amount> <category>"
                )
                return
            try:
                amount = float(context.args[0])
                category = " ".join(context.args[1:])
                self.add_expense(update.effective_user.id, amount, category)
                await update.message.reply_text(
                    f"Added expense: ${amount} for {category}"
                )
            except ValueError:
                await update.message.reply_text(
                    "Invalid amount. Please enter a number."
                )

    async def expenses_handler(
        self, update: Update, context: ContextTypes.DEFAULT_TYPE
    ) -> None:
        if update.message and update.effective_user:
            expenses = self.get_expenses(update.effective_user.id)
            if not expenses:
                await update.message.reply_text("No expenses recorded yet.")
                return
            text = "Your expenses:\n"
            for amount, category, date in expenses[:10]:
                text += f"- ${amount} on {category} ({date})\n"
            await update.message.reply_text(text)

    async def workout_handler(
        self, update: Update, context: ContextTypes.DEFAULT_TYPE
    ) -> None:
        if update.message and update.effective_user:
            if not context.args or len(context.args) < 2:
                await update.message.reply_text("Usage: /workout <exercise> <reps>")
                return
            try:
                exercise = context.args[0]
                reps = int(context.args[1])
                self.add_workout(update.effective_user.id, exercise, reps)
                await update.message.reply_text(f"Logged workout: {exercise} x {reps}")
            except ValueError:
                await update.message.reply_text("Invalid reps. Please enter a number.")

    async def workouts_handler(
        self, update: Update, context: ContextTypes.DEFAULT_TYPE
    ) -> None:
        if update.message and update.effective_user:
            workouts = self.get_workouts(update.effective_user.id)
            if not workouts:
                await update.message.reply_text("No workouts recorded yet.")
                return
            text = "Your workouts:\n"
            for exercise, reps, date in workouts[:10]:
                text += f"- {exercise} x {reps} ({date})\n"
            await update.message.reply_text(text)

    async def recipe_handler(
        self, update: Update, context: ContextTypes.DEFAULT_TYPE
    ) -> None:
        if update.message:
            if not context.args:
                await update.message.reply_text("Usage: /recipe <ingredient>")
                return
            ingredient = " ".join(context.args).lower()
            recipes = {
                "chicken": "Chicken Stir Fry: Cook chicken with veggies and soy sauce.",
                "pasta": "Pasta Carbonara: Mix pasta with eggs, cheese, and bacon.",
                "salad": "Caesar Salad: Romaine lettuce with dressing and croutons.",
            }
            recipe = recipes.get(ingredient, "No recipe found for that ingredient.")
            await update.message.reply_text(recipe)

    async def learn_handler(
        self, update: Update, context: ContextTypes.DEFAULT_TYPE
    ) -> None:
        if update.message:
            if not context.args:
                await update.message.reply_text(
                    "Usage: /learn <command>\nExample: /learn game"
                )
                return
            command = context.args[0].lower()
            help_dict = {
                "start": "🌟 **/start** - Your journey begins here!\n\n**How to use:** Simply type /start.\n\n**What it does:** Welcomes you with a fun message and shows an inline keyboard for quick actions.\n\n**User Journey:**\n1. Send /start to the bot.\n2. Enjoy the welcome message.\n3. Click buttons to explore features.\n\n**Example:** /start",
                "game": "🎮 **/game** - Start a fun number guessing game!\n\n**How to use:** Type /game to begin.\n\n**What it does:** Picks a random number between 1-100. You guess it with /guess.\n\n**User Journey:**\n1. Send /game to start.\n2. Bot says: 'I've thought of a number...'\n3. Use /guess <number> to play.\n4. Win and see your stats update!\n\n**Example:** /game then /guess 50",
                "addexpense": "💰 **/addexpense** - Track your spending!\n\n**How to use:** /addexpense <amount> <category>\n\n**What it does:** Logs your expense in the database.\n\n**User Journey:**\n1. Think of an expense (e.g., coffee).\n2. Send /addexpense 5 coffee.\n3. Bot confirms: 'Added expense: $5 for coffee'\n4. View with /expenses.\n\n**Example:** /addexpense 25 groceries",
                "workout": "🏋️ **/workout** - Log your exercises!\n\n**How to use:** /workout <exercise> <reps>\n\n**What it does:** Saves your workout to track progress.\n\n**User Journey:**\n1. Do an exercise (e.g., pushups).\n2. Send /workout pushups 20.\n3. Bot says: 'Logged workout: pushups x 20'\n4. Check history with /workouts.\n\n**Example:** /workout squats 15",
                "recipe": "🍳 **/recipe** - Get quick recipes!\n\n**How to use:** /recipe <ingredient>\n\n**What it does:** Provides a simple recipe based on the ingredient.\n\n**User Journey:**\n1. Craving something? Think of an ingredient.\n2. Send /recipe chicken.\n3. Bot gives: 'Chicken Stir Fry: ...'\n4. Cook and enjoy!\n\n**Example:** /recipe pasta",
                "help": "🤖 **/help** - Get all commands!\n\n**How to use:** Just /help.\n\n**What it does:** Lists every command with descriptions.\n\n**User Journey:**\n1. Need help? Send /help.\n2. Read the list.\n3. Try a command!\n\n**Example:** /help",
                "weather": "🌤️ **/weather** - Get weather information!\n\n**How to use:** /weather <city>\n\n**What it does:** Shows current weather for a city.\n\n**User Journey:**\n1. Want to know the weather?\n2. Send /weather London.\n3. Bot shows temperature and conditions.\n\n**Example:** /weather Tokyo",
                "news": "📰 **/news** - Get latest news headlines!\n\n**How to use:** Just /news.\n\n**What it does:** Shows current news headlines.\n\n**User Journey:**\n1. Want to stay informed?\n2. Send /news.\n3. Bot shows latest headlines.\n\n**Example:** /news",
                "convert": "💱 **/convert** - Convert currencies!\n\n**How to use:** /convert <amount> <from> <to>\n\n**What it does:** Converts between currencies.\n\n**User Journey:**\n1. Need to convert money?\n2. Send /convert 100 USD EUR.\n3. Bot shows the converted amount.\n\n**Example:** /convert 50 GBP USD",
                "remind": "⏰ **/remind** - Set personal reminders!\n\n**How to use:** /remind <time> <message>\n\n**What it does:** Sets a reminder for a specific time.\n\n**User Journey:**\n1. Need to remember something?\n2. Send /remind 2024-12-25T10:00 Buy gifts.\n3. Bot confirms the reminder.\n4. View with /reminders.\n\n**Example:** /remind 2024-12-25T10:00 Doctor appointment",
                "reminders": "📝 **/reminders** - List your reminders!\n\n**How to use:** Just /reminders.\n\n**What it does:** Shows all your set reminders.\n\n**User Journey:**\n1. Want to see your reminders?\n2. Send /reminders.\n3. Bot lists all your reminders.\n\n**Example:** /reminders",
                "todo": "📝 **/todo** - Manage your tasks!\n\n**How to use:** /todo add <task> | /todo list | /todo done <id>\n\n**What it does:** Helps you organize and track your todos.\n\n**User Journey:**\n1. Have a task? Add it with /todo add.\n2. Check your list with /todo list.\n3. Mark as done with /todo done <id>.\n\n**Example:** /todo add Buy groceries",
                "calc": "🧮 **/calc** - Calculate expressions!\n\n**How to use:** /calc <expression>\n\n**What it does:** Evaluates mathematical expressions.\n\n**User Journey:**\n1. Need to calculate something?\n2. Send /calc 2 + 2 * 3.\n3. Bot shows the result.\n\n**Example:** /calc (10 + 5) / 3",
                "translate": "🌐 **/translate** - Translate text!\n\n**How to use:** /translate <text> <from> <to>\n\n**What it does:** Translates between languages.\n\n**User Journey:**\n1. Need to translate something?\n2. Send /translate hello en es.\n3. Bot shows the translation.\n\n**Example:** /translate thank you en fr",
                "joke": "😂 **/joke** - Get a random joke!\n\n**How to use:** Just /joke.\n\n**What it does:** Shares a funny joke.\n\n**User Journey:**\n1. Feeling down? Need a laugh?\n2. Send /joke.\n3. Enjoy the humor!\n\n**Example:** /joke",
                "quote": "💭 **/quote** - Get an inspirational quote!\n\n**How to use:** Just /quote.\n\n**What it does:** Shares motivational quotes.\n\n**User Journey:**\n1. Need inspiration?\n2. Send /quote.\n3. Bot shares a wise quote.\n\n**Example:** /quote",
                "fact": "🤓 **/fact** - Get a random fact!\n\n**How to use:** Just /fact.\n\n**What it does:** Shares interesting facts.\n\n**User Journey:**\n1. Want to learn something new?\n2. Send /fact.\n3. Bot shares a fascinating fact.\n\n**Example:** /fact",
                "motivate": "🚀 **/motivate** - Get motivational message!\n\n**How to use:** Just /motivate.\n\n**What it does:** Provides encouragement.\n\n**User Journey:**\n1. Need motivation?\n2. Send /motivate.\n3. Bot gives you a boost!\n\n**Example:** /motivate",
                "timezone": "🕐 **/timezone** - Get timezone information!\n\n**How to use:** /timezone <city>\n\n**What it does:** Shows current time for cities.\n\n**User Journey:**\n1. Need to know time somewhere?\n2. Send /timezone Tokyo.\n3. Bot shows the current time.\n\n**Example:** /timezone New York",
                "unit": "🔄 **/unit** - Convert units!\n\n**How to use:** /unit <value> <from> <to>\n\n**What it does:** Converts between units.\n\n**User Journey:**\n1. Need unit conversion?\n2. Send /unit 100 celsius fahrenheit.\n3. Bot shows the converted value.\n\n**Example:** /unit 10 meters feet",
                "password": "🔐 **/password** - Generate secure passwords!\n\n**How to use:** /password <length>\n\n**What it does:** Creates strong passwords.\n\n**User Journey:**\n1. Need a secure password?\n2. Send /password 16.\n3. Use the generated password.\n\n**Example:** /password 12",
                "qr": "📱 **/qr** - Generate QR codes!\n\n**How to use:** /qr <text>\n\n**What it does:** Creates QR code for text/URLs.\n\n**User Journey:**\n1. Need a QR code?\n2. Send /qr https://example.com.\n3. Bot generates the QR code.\n\n**Example:** /qr https://github.com",
                "define": "📖 **/define** - Get word definitions!\n\n**How to use:** /define <word>\n\n**What it does:** Provides word meanings.\n\n**User Journey:**\n1. Don't know a word?\n2. Send /define algorithm.\n3. Bot explains the meaning.\n\n**Example:** /define python",
                "solve": "🧮 **/solve** - Solve math equations!\n\n**How to use:** /solve <equation>\n\n**What it does:** Solves mathematical equations.\n\n**User Journey:**\n1. Have an equation to solve?\n2. Send /solve 2x + 3 = 7.\n3. Bot shows the solution.\n\n**Example:** /solve x^2 = 4",
                "snippet": "💾 **/snippet** - Store code snippets!\n\n**How to use:** /snippet save <name> <code> | /snippet get <name>\n\n**What it does:** Saves and retrieves code snippets.\n\n**User Journey:**\n1. Have useful code? Save it.\n2. Need it later? Retrieve it.\n3. Share with others!\n\n**Example:** /snippet save hello print('Hello World!')",
                "event": "📅 **/event** - Manage your events!\n\n**How to use:** /event add <date> <event> | /event list\n\n**What it does:** Schedules and lists events.\n\n**User Journey:**\n1. Have an event? Add it.\n2. Send /event add 2024-12-25 Christmas.\n3. View with /event list.\n\n**Example:** /event add 2024-12-25 Christmas party",
                "habit": "🎯 **/habit** - Track your habits!\n\n**How to use:** /habit add <habit> | /habit check <habit> | /habit stats\n\n**What it does:** Helps you build and maintain habits.\n\n**User Journey:**\n1. Want to build a habit? Add it.\n2. Check it off daily.\n3. Watch your streak grow!\n\n**Example:** /habit add Exercise daily",
                "stats": "📊 **/stats** - View your game statistics!\n\n**How to use:** Just /stats.\n\n**What it does:** Shows your gaming performance.\n\n**User Journey:**\n1. Want to see your progress?\n2. Send /stats.\n3. Bot shows games won.\n\n**Example:** /stats",
                "expenses": "💰 **/expenses** - View your spending history!\n\n**How to use:** Just /expenses.\n\n**What it does:** Lists all your logged expenses.\n\n**User Journey:**\n1. Want to review spending?\n2. Send /expenses.\n3. Bot shows your expense history.\n\n**Example:** /expenses",
                "workouts": "🏋️ **/workouts** - View your workout history!\n\n**How to use:** Just /workouts.\n\n**What it does:** Lists all your logged workouts.\n\n**User Journey:**\n1. Want to see your fitness progress?\n2. Send /workouts.\n3. Bot shows your workout history.\n\n**Example:** /workouts",
                "quiz": "🧠 **/quiz** - Take a fun quiz!\n\n**How to use:** Just /quiz.\n\n**What it does:** Presents a quiz question.\n\n**User Journey:**\n1. Want to test your knowledge?\n2. Send /quiz.\n3. Answer the question!\n\n**Example:** /quiz",
                "echo": "🔊 **/echo** - Echo your message!\n\n**How to use:** /echo <text>\n\n**What it does:** Repeats your message back.\n\n**User Journey:**\n1. Want to test the bot?\n2. Send /echo Hello World.\n3. Bot echoes: Hello World.\n\n**Example:** /echo Testing 123",
                "keyboard": "⌨️ **/keyboard** - Show interactive keyboard!\n\n**How to use:** Just /keyboard.\n\n**What it does:** Displays a reply keyboard.\n\n**User Journey:**\n1. Want to use buttons?\n2. Send /keyboard.\n3. Click buttons to interact!\n\n**Example:** /keyboard",
                "admin": "👑 **/admin** - Admin commands!\n\n**How to use:** Just /admin.\n\n**What it does:** Shows admin options.\n\n**User Journey:**\n1. Are you an admin?\n2. Send /admin.\n3. Bot shows admin commands.\n\n**Example:** /admin",
                "broadcast": "📢 **/broadcast** - Send message to all users!\n\n**How to use:** /broadcast <message>\n\n**What it does:** Sends message to all users.\n\n**User Journey:**\n1. Need to announce something?\n2. Send /broadcast Important update!.\n3. All users receive the message.\n\n**Example:** /broadcast Server maintenance tonight",
                "setcommands": "⚙️ **/setcommands** - Set bot command menu!\n\n**How to use:** Just /setcommands.\n\n**What it does:** Updates Telegram's command menu.\n\n**User Journey:**\n1. Want to update command menu?\n2. Send /setcommands.\n3. Telegram shows updated commands.\n\n**Example:** /setcommands",
                "editmessage": "✏️ **/editmessage** - Edit message demo!\n\n**How to use:** Just /editmessage.\n\n**What it does:** Demonstrates message editing.\n\n**User Journey:**\n1. Want to see editing?\n2. Send /editmessage.\n3. Bot edits its own message.\n\n**Example:** /editmessage",
                "deletemessage": "🗑️ **/deletemessage** - Delete message demo!\n\n**How to use:** Just /deletemessage.\n\n**What it does:** Demonstrates message deletion.\n\n**User Journey:**\n1. Want to see deletion?\n2. Send /deletemessage.\n3. Bot deletes its own message.\n\n**Example:** /deletemessage",
                "photo": "📸 **/photo** - Send test photo!\n\n**How to use:** Just /photo.\n\n**What it does:** Sends a sample photo.\n\n**User Journey:**\n1. Want to see photo sending?\n2. Send /photo.\n3. Bot sends a test photo.\n\n**Example:** /photo",
                "audio": "🎵 **/audio** - Send test audio!\n\n**How to use:** Just /audio.\n\n**What it does:** Sends a sample audio file.\n\n**User Journey:**\n1. Want to hear audio?\n2. Send /audio.\n3. Bot sends test audio.\n\n**Example:** /audio",
                "document": "📄 **/document** - Send test document!\n\n**How to use:** Just /document.\n\n**What it does:** Sends a sample document.\n\n**User Journey:**\n1. Want to see document sending?\n2. Send /document.\n3. Bot sends test document.\n\n**Example:** /document",
                "video": "🎥 **/video** - Send test video!\n\n**How to use:** Just /video.\n\n**What it does:** Sends a sample video.\n\n**User Journey:**\n1. Want to watch video?\n2. Send /video.\n3. Bot sends test video.\n\n**Example:** /video",
                "poll": "📊 **/poll** - Send test poll!\n\n**How to use:** Just /poll.\n\n**What it does:** Creates a sample poll.\n\n**User Journey:**\n1. Want to create a poll?\n2. Send /poll.\n3. Bot creates a test poll.\n\n**Example:** /poll",
                "dice": "🎲 **/dice** - Roll a dice!\n\n**How to use:** Just /dice.\n\n**What it does:** Rolls an animated dice.\n\n**User Journey:**\n1. Want to roll dice?\n2. Send /dice.\n3. Bot rolls animated dice.\n\n**Example:** /dice",
                "location": "📍 **/location** - Send test location!\n\n**How to use:** Just /location.\n\n**What it does:** Sends a sample location.\n\n**User Journey:**\n1. Want to share location?\n2. Send /location.\n3. Bot sends test location.\n\n**Example:** /location",
                "venue": "🏢 **/venue** - Send test venue!\n\n**How to use:** Just /venue.\n\n**What it does:** Sends venue information.\n\n**User Journey:**\n1. Want to share venue?\n2. Send /venue.\n3. Bot sends test venue.\n\n**Example:** /venue",
                "contact": "📞 **/contact** - Send test contact!\n\n**How to use:** Just /contact.\n\n**What it does:** Sends contact information.\n\n**User Journey:**\n1. Want to share contact?\n2. Send /contact.\n3. Bot sends test contact.\n\n**Example:** /contact",
                "animation": "🎬 **/animation** - Send test animation!\n\n**How to use:** Just /animation.\n\n**What it does:** Sends animated GIF.\n\n**User Journey:**\n1. Want to see animation?\n2. Send /animation.\n3. Bot sends test animation.\n\n**Example:** /animation",
                "voice": "🎤 **/voice** - Send test voice message!\n\n**How to use:** Just /voice.\n\n**What it does:** Sends voice message.\n\n**User Journey:**\n1. Want to hear voice?\n2. Send /voice.\n3. Bot sends test voice.\n\n**Example:** /voice",
                "videonote": "📹 **/videonote** - Send test video note!\n\n**How to use:** Just /videonote.\n\n**What it does:** Sends circular video.\n\n**User Journey:**\n1. Want to see video note?\n2. Send /videonote.\n3. Bot sends test video note.\n\n**Example:** /videonote",
                "mediagroup": "🖼️ **/mediagroup** - Send media group!\n\n**How to use:** Just /mediagroup.\n\n**What it does:** Sends multiple media files.\n\n**User Journey:**\n1. Want to see media group?\n2. Send /mediagroup.\n3. Bot sends media album.\n\n**Example:** /mediagroup",
                "chataction": "⌨️ **/chataction** - Send chat action!\n\n**How to use:** Just /chataction.\n\n**What it does:** Shows typing indicator.\n\n**User Journey:**\n1. Want to see chat action?\n2. Send /chataction.\n3. Bot shows 'typing...'.\n\n**Example:** /chataction",
                "getchat": "ℹ️ **/getchat** - Get chat information!\n\n**How to use:** Just /getchat.\n\n**What it does:** Shows chat details.\n\n**User Journey:**\n1. Want chat info?\n2. Send /getchat.\n3. Bot shows chat information.\n\n**Example:** /getchat",
                "getme": "🤖 **/getme** - Get bot information!\n\n**How to use:** Just /getme.\n\n**What it does:** Shows bot details.\n\n**User Journey:**\n1. Want bot info?\n2. Send /getme.\n3. Bot shows its information.\n\n**Example:** /getme",
            }
            response = help_dict.get(
                command,
                f"Sorry, no detailed help for '{command}'. Try /help for all commands.",
            )
            await update.message.reply_text(response, parse_mode="Markdown")

    async def weather_handler(
        self, update: Update, context: ContextTypes.DEFAULT_TYPE
    ) -> None:
        if update.message:
            if not context.args:
                await update.message.reply_text(
                    "Usage: /weather <city>\nExample: /weather London"
                )
                return
            city = " ".join(context.args)
            # Mock weather data (in production, use a weather API)
            weather_data = {
                "london": "🌤️ London: 15°C, Partly cloudy",
                "new york": "🌧️ New York: 12°C, Rainy",
                "tokyo": "☀️ Tokyo: 22°C, Sunny",
                "paris": "⛅ Paris: 18°C, Cloudy",
            }
            weather = weather_data.get(
                city.lower(), f"❌ Weather data not available for {city}"
            )
            await update.message.reply_text(weather)

    async def news_handler(
        self, update: Update, context: ContextTypes.DEFAULT_TYPE
    ) -> None:
        if update.message:
            # Mock news headlines (in production, use a news API)
            headlines = [
                "🌍 Global Climate Summit Reaches Agreement",
                "💼 Tech Giant Announces New AI Breakthrough",
                "⚽ Local Team Wins Championship",
                "📰 Breaking: Major Scientific Discovery",
                "📈 Stock Market Hits Record High",
            ]
            news_text = "📰 **Latest News Headlines:**\n\n" + "\n".join(
                f"• {headline}" for headline in headlines
            )
            await update.message.reply_text(news_text, parse_mode="Markdown")

    async def convert_handler(
        self, update: Update, context: ContextTypes.DEFAULT_TYPE
    ) -> None:
        if update.message:
            if not context.args or len(context.args) < 3:
                await update.message.reply_text(
                    "Usage: /convert <amount> <from_currency> <to_currency>\nExample: /convert 100 USD EUR"
                )
                return
            try:
                amount = float(context.args[0])
                from_curr = context.args[1].upper()
                to_curr = context.args[2].upper()
                # Mock conversion rates (in production, use a currency API)
                rates = {
                    "USD": {"EUR": 0.85, "GBP": 0.73, "JPY": 110.0},
                    "EUR": {"USD": 1.18, "GBP": 0.86, "JPY": 129.0},
                    "GBP": {"USD": 1.37, "EUR": 1.16, "JPY": 150.0},
                    "JPY": {"USD": 0.0091, "EUR": 0.0078, "GBP": 0.0067},
                }
                if from_curr in rates and to_curr in rates[from_curr]:
                    converted = amount * rates[from_curr][to_curr]
                    await update.message.reply_text(
                        f"💱 {amount} {from_curr} = {converted:.2f} {to_curr}"
                    )
                else:
                    await update.message.reply_text(
                        "❌ Currency conversion not supported"
                    )
            except ValueError:
                await update.message.reply_text("❌ Invalid amount")

    async def remind_handler(
        self, update: Update, context: ContextTypes.DEFAULT_TYPE
    ) -> None:
        if update.message and update.effective_user:
            if not context.args or len(context.args) < 2:
                await update.message.reply_text(
                    "Usage: /remind <time> <message>\nExample: /remind 2024-12-25T10:00 Buy gifts"
                )
                return
            time_str = context.args[0]
            message = " ".join(context.args[1:])
            self.add_reminder(update.effective_user.id, message, time_str)
            await update.message.reply_text(
                f"⏰ Reminder set for {time_str}: {message}"
            )

    async def reminders_handler(
        self, update: Update, context: ContextTypes.DEFAULT_TYPE
    ) -> None:
        if update.message and update.effective_user:
            reminders = self.get_reminders(update.effective_user.id)
            if not reminders:
                await update.message.reply_text("📝 No reminders set")
                return
            text = "⏰ **Your Reminders:**\n\n"
            for reminder_id, message, remind_time in reminders:
                text += f"• ID {reminder_id}: {message} at {remind_time}\n"
            await update.message.reply_text(text, parse_mode="Markdown")

    async def todo_handler(
        self, update: Update, context: ContextTypes.DEFAULT_TYPE
    ) -> None:
        if update.message and update.effective_user:
            if not context.args:
                await update.message.reply_text(
                    "Usage: /todo add <task> | /todo list | /todo done <id>"
                )
                return
            action = context.args[0].lower()
            if action == "add" and len(context.args) > 1:
                task = " ".join(context.args[1:])
                self.add_todo(update.effective_user.id, task)
                await update.message.reply_text(f"✅ Added todo: {task}")
            elif action == "list":
                todos = self.get_todos(update.effective_user.id)
                if not todos:
                    await update.message.reply_text("📝 No todos")
                    return
                text = "📝 **Your Todos:**\n\n"
                for todo_id, task, completed in todos:
                    status = "✅" if completed else "⏳"
                    text += f"{status} ID {todo_id}: {task}\n"
                await update.message.reply_text(text, parse_mode="Markdown")
            elif action == "done" and len(context.args) > 1:
                try:
                    todo_id = int(context.args[1])
                    self.complete_todo(todo_id, update.effective_user.id)
                    await update.message.reply_text(f"✅ Marked todo {todo_id} as done")
                except ValueError:
                    await update.message.reply_text("❌ Invalid todo ID")
            else:
                await update.message.reply_text(
                    "Usage: /todo add <task> | /todo list | /todo done <id>"
                )

    async def calc_handler(
        self, update: Update, context: ContextTypes.DEFAULT_TYPE
    ) -> None:
        if update.message:
            if not context.args:
                await update.message.reply_text(
                    "Usage: /calc <expression>\nExample: /calc 2 + 2 * 3"
                )
                return
            expression = " ".join(context.args)
            try:
                # Safe evaluation (in production, use a proper math library)
                result = eval(expression, {"__builtins__": {}})
                await update.message.reply_text(f"🧮 {expression} = {result}")
            except:
                await update.message.reply_text("❌ Invalid expression")

    async def translate_handler(
        self, update: Update, context: ContextTypes.DEFAULT_TYPE
    ) -> None:
        if update.message:
            if not context.args or len(context.args) < 3:
                await update.message.reply_text(
                    "Usage: /translate <text> <from_lang> <to_lang>\nExample: /translate hello en es"
                )
                return
            text = context.args[0]
            from_lang = context.args[1]
            to_lang = context.args[2]
            # Mock translation (in production, use a translation API)
            translations = {
                ("hello", "en", "es"): "hola",
                ("world", "en", "es"): "mundo",
                ("thank you", "en", "fr"): "merci",
                ("good morning", "en", "de"): "guten morgen",
            }
            key = (text.lower(), from_lang.lower(), to_lang.lower())
            translated = translations.get(
                key,
                f"❌ Translation not available for '{text}' from {from_lang} to {to_lang}",
            )
            await update.message.reply_text(
                f"🌐 {text} ({from_lang}) → {translated} ({to_lang})"
            )

    async def joke_handler(
        self, update: Update, context: ContextTypes.DEFAULT_TYPE
    ) -> None:
        if update.message:
            jokes = [
                "Why don't scientists trust atoms? Because they make up everything! 😂",
                "What do you call fake spaghetti? An impasta! 🍝",
                "Why did the scarecrow win an award? Because he was outstanding in his field! 🌾",
                "What do you call a bear with no teeth? A gummy bear! 🐻",
                "Why don't eggs tell jokes? They'd crack each other up! 🥚",
            ]
            joke = random.choice(jokes)
            await update.message.reply_text(joke)

    async def quote_handler(
        self, update: Update, context: ContextTypes.DEFAULT_TYPE
    ) -> None:
        if update.message:
            quotes = [
                '"The only way to do great work is to love what you do." - Steve Jobs',
                '"Believe you can and you\'re halfway there." - Theodore Roosevelt',
                '"The future belongs to those who believe in the beauty of their dreams." - Eleanor Roosevelt',
                '"You miss 100% of the shots you don\'t take." - Wayne Gretzky',
                '"The best way to predict the future is to create it." - Peter Drucker',
            ]
            quote = random.choice(quotes)
            await update.message.reply_text(f"💭 {quote}")

    async def fact_handler(
        self, update: Update, context: ContextTypes.DEFAULT_TYPE
    ) -> None:
        if update.message:
            facts = [
                "🐘 A group of flamingos is called a 'flamboyance'",
                "🌍 The shortest war in history lasted only 38-45 minutes",
                "🧠 Octopuses have three hearts and blue blood",
                "🌟 A single bolt of lightning contains enough energy to toast 100,000 slices of bread",
                "🐝 Honey never spoils - archaeologists have found edible honey in ancient tombs",
            ]
            fact = random.choice(facts)
            await update.message.reply_text(f"🤓 Did you know? {fact}")

    async def motivate_handler(
        self, update: Update, context: ContextTypes.DEFAULT_TYPE
    ) -> None:
        if update.message:
            messages = [
                "🚀 You're capable of amazing things! Keep pushing forward!",
                "💪 Every expert was once a beginner. You're on the right path!",
                "🌟 Small progress is still progress. Celebrate your wins!",
                "🔥 You've got this! One step at a time.",
                "✨ Believe in yourself - you're stronger than you think!",
            ]
            message = random.choice(messages)
            await update.message.reply_text(message)

    async def timezone_handler(
        self, update: Update, context: ContextTypes.DEFAULT_TYPE
    ) -> None:
        if update.message:
            if not context.args:
                await update.message.reply_text(
                    "Usage: /timezone <city>\nExample: /timezone Tokyo"
                )
                return
            city = " ".join(context.args).lower()
            # Mock timezone data
            timezones = {
                "london": "🕐 London: GMT+0 (Current time: 14:30)",
                "new york": "🕐 New York: GMT-5 (Current time: 09:30)",
                "tokyo": "🕐 Tokyo: GMT+9 (Current time: 22:30)",
                "paris": "🕐 Paris: GMT+1 (Current time: 15:30)",
                "sydney": "🕐 Sydney: GMT+10 (Current time: 23:30)",
            }
            tz_info = timezones.get(city, f"❌ Timezone data not available for {city}")
            await update.message.reply_text(tz_info)

    async def unit_handler(
        self, update: Update, context: ContextTypes.DEFAULT_TYPE
    ) -> None:
        if update.message:
            if not context.args or len(context.args) < 3:
                await update.message.reply_text(
                    "Usage: /unit <value> <from_unit> <to_unit>\nExample: /unit 100 celsius fahrenheit"
                )
                return
            try:
                value = float(context.args[0])
                from_unit = context.args[1].lower()
                to_unit = context.args[2].lower()
                # Simple conversions
                conversions = {
                    ("celsius", "fahrenheit"): lambda x: (x * 9 / 5) + 32,
                    ("fahrenheit", "celsius"): lambda x: (x - 32) * 5 / 9,
                    ("meters", "feet"): lambda x: x * 3.281,
                    ("feet", "meters"): lambda x: x / 3.281,
                    ("kg", "lbs"): lambda x: x * 2.205,
                    ("lbs", "kg"): lambda x: x / 2.205,
                }
                key = (from_unit, to_unit)
                if key in conversions:
                    result = conversions[key](value)
                    await update.message.reply_text(
                        f"🔄 {value} {from_unit} = {result:.2f} {to_unit}"
                    )
                else:
                    await update.message.reply_text("❌ Unit conversion not supported")
            except ValueError:
                await update.message.reply_text("❌ Invalid value")

    async def password_handler(
        self, update: Update, context: ContextTypes.DEFAULT_TYPE
    ) -> None:
        if update.message:
            length = 12
            if context.args:
                try:
                    length = int(context.args[0])
                    length = max(4, min(length, 50))  # Limit between 4-50
                except ValueError:
                    pass
            chars = (
                "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789!@#$%^&*"
            )
            password = "".join(random.choice(chars) for _ in range(length))
            await update.message.reply_text(
                f"🔐 Generated password: `{password}`", parse_mode="Markdown"
            )

    async def qr_handler(
        self, update: Update, context: ContextTypes.DEFAULT_TYPE
    ) -> None:
        if update.message:
            if not context.args:
                await update.message.reply_text(
                    "Usage: /qr <text>\nExample: /qr https://example.com"
                )
                return
            text = " ".join(context.args)
            # In production, generate actual QR code and send as photo
            await update.message.reply_text(
                f"📱 QR Code for: {text}\n\n(In production, this would generate and send a QR code image)"
            )

    async def define_handler(
        self, update: Update, context: ContextTypes.DEFAULT_TYPE
    ) -> None:
        if update.message:
            if not context.args:
                await update.message.reply_text(
                    "Usage: /define <word>\nExample: /define algorithm"
                )
                return
            word = context.args[0].lower()
            # Mock dictionary (in production, use a dictionary API)
            definitions = {
                "algorithm": "📖 A process or set of rules to be followed in calculations or other problem-solving operations",
                "python": "📖 A high-level programming language, or a large snake",
                "bot": "📖 A software application that runs automated tasks over the internet",
                "ai": "📖 Artificial Intelligence - machines performing tasks that typically require human intelligence",
            }
            definition = definitions.get(word, f"❌ Definition not found for '{word}'")
            await update.message.reply_text(definition)

    async def solve_handler(
        self, update: Update, context: ContextTypes.DEFAULT_TYPE
    ) -> None:
        if update.message:
            if not context.args:
                await update.message.reply_text(
                    "Usage: /solve <equation>\nExample: /solve 2x + 3 = 7"
                )
                return
            equation = " ".join(context.args)
            # Mock math solver (in production, use a math solving library)
            solutions = {
                "2x + 3 = 7": "x = 2",
                "x^2 = 4": "x = 2 or x = -2",
                "2x = 10": "x = 5",
            }
            solution = solutions.get(
                equation,
                f"❌ Cannot solve: {equation}\n\n(This is a mock solver - in production, use a proper math library)",
            )
            await update.message.reply_text(f"🧮 Solving: {equation}\n{solution}")

    async def snippet_handler(
        self, update: Update, context: ContextTypes.DEFAULT_TYPE
    ) -> None:
        if update.message and update.effective_user:
            if not context.args or len(context.args) < 2:
                await update.message.reply_text(
                    "Usage: /snippet save <name> <code> | /snippet get <name>"
                )
                return
            action = context.args[0].lower()
            if action == "save" and len(context.args) > 2:
                name = context.args[1]
                code = " ".join(context.args[2:])
                self.save_snippet(update.effective_user.id, name, code)
                await update.message.reply_text(f"💾 Saved snippet '{name}'")
            elif action == "get" and len(context.args) > 1:
                name = context.args[1]
                code = self.get_snippet(update.effective_user.id, name)
                if code:
                    await update.message.reply_text(
                        f"📄 Snippet '{name}':\n```{code}```", parse_mode="Markdown"
                    )
                else:
                    await update.message.reply_text(f"❌ Snippet '{name}' not found")
            else:
                await update.message.reply_text(
                    "Usage: /snippet save <name> <code> | /snippet get <name>"
                )

    async def event_handler(
        self, update: Update, context: ContextTypes.DEFAULT_TYPE
    ) -> None:
        if update.message and update.effective_user:
            if not context.args:
                await update.message.reply_text(
                    "Usage: /event add <date> <event> | /event list\nExample: /event add 2024-12-25 Christmas"
                )
                return
            action = context.args[0].lower()
            if action == "add" and len(context.args) > 2:
                event_date = context.args[1]
                event_text = " ".join(context.args[2:])
                self.add_event(update.effective_user.id, event_date, event_text)
                await update.message.reply_text(
                    f"📅 Added event: {event_text} on {event_date}"
                )
            elif action == "list":
                events = self.get_events(update.effective_user.id)
                if not events:
                    await update.message.reply_text("📅 No events scheduled")
                    return
                text = "📅 **Your Events:**\n\n"
                for event_date, event_text in events:
                    text += f"• {event_date}: {event_text}\n"
                await update.message.reply_text(text, parse_mode="Markdown")
            else:
                await update.message.reply_text(
                    "Usage: /event add <date> <event> | /event list"
                )

    async def habit_handler(
        self, update: Update, context: ContextTypes.DEFAULT_TYPE
    ) -> None:
        if update.message and update.effective_user:
            if not context.args:
                await update.message.reply_text(
                    "Usage: /habit add <habit> | /habit check <habit> | /habit stats"
                )
                return
            action = context.args[0].lower()
            if action == "add" and len(context.args) > 1:
                habit_name = " ".join(context.args[1:])
                self.add_habit(update.effective_user.id, habit_name)
                await update.message.reply_text(f"🎯 Added habit: {habit_name}")
            elif action == "check" and len(context.args) > 1:
                habit_name = " ".join(context.args[1:])
                result = self.check_habit(update.effective_user.id, habit_name)
                await update.message.reply_text(result)
            elif action == "stats":
                habits = self.get_habit_stats(update.effective_user.id)
                if not habits:
                    await update.message.reply_text("🎯 No habits tracked yet")
                    return
                text = "🎯 **Your Habit Stats:**\n\n"
                for habit_name, streak in habits:
                    text += f"• {habit_name}: {streak} day streak\n"
                await update.message.reply_text(text, parse_mode="Markdown")
            else:
                await update.message.reply_text(
                    "Usage: /habit add <habit> | /habit check <habit> | /habit stats"
                )

    async def keyboard_handler(
        self, update: Update, context: ContextTypes.DEFAULT_TYPE
    ) -> None:
        if update.message:
            keyboard = [
                [
                    KeyboardButton("📸 Photo"),
                    KeyboardButton("🎵 Audio"),
                    KeyboardButton("🎮 Game"),
                ],
                [
                    KeyboardButton("📄 Document"),
                    KeyboardButton("🎥 Video"),
                    KeyboardButton("📊 Poll"),
                ],
                [
                    KeyboardButton("📍 Location"),
                    KeyboardButton("🏢 Venue"),
                    KeyboardButton("📞 Contact"),
                ],
                [
                    KeyboardButton("🎬 Animation"),
                    KeyboardButton("🎤 Voice"),
                    KeyboardButton("📹 Video Note"),
                ],
                [
                    KeyboardButton("🎥 Media Group"),
                    KeyboardButton("⌨️ Chat Action"),
                    KeyboardButton("ℹ️ Get Chat"),
                ],
                [
                    KeyboardButton("🤖 Get Me"),
                    KeyboardButton("🧠 Quiz"),
                    KeyboardButton("📊 Stats"),
                ],
                [
                    KeyboardButton("🌤️ Weather"),
                    KeyboardButton("📰 News"),
                    KeyboardButton("💱 Convert"),
                ],
                [
                    KeyboardButton("⏰ Remind"),
                    KeyboardButton("📝 Todo"),
                    KeyboardButton("🧮 Calc"),
                ],
                [
                    KeyboardButton("🌐 Translate"),
                    KeyboardButton("😂 Joke"),
                    KeyboardButton("💭 Quote"),
                ],
                [
                    KeyboardButton("🤓 Fact"),
                    KeyboardButton("🚀 Motivate"),
                    KeyboardButton("🕐 Timezone"),
                ],
                [
                    KeyboardButton("🔄 Unit"),
                    KeyboardButton("🔐 Password"),
                    KeyboardButton("📱 QR"),
                ],
                [
                    KeyboardButton("📖 Define"),
                    KeyboardButton("🧮 Solve"),
                    KeyboardButton("💾 Snippet"),
                ],
                [
                    KeyboardButton("📅 Event"),
                    KeyboardButton("🎯 Habit"),
                    KeyboardButton("🔄 Help"),
                ],
                [KeyboardButton("✏️ Edit Message"), KeyboardButton("🗑️ Delete Message")],
                [KeyboardButton("❌ Remove Keyboard")],
            ]
            reply_markup = ReplyKeyboardMarkup(
                keyboard, resize_keyboard=True, one_time_keyboard=False
            )
            await update.message.reply_text(
                "Choose an option:", reply_markup=reply_markup
            )

    async def message_handler(
        self, update: Update, context: ContextTypes.DEFAULT_TYPE
    ) -> None:
        if update.message and update.message.text:
            text = update.message.text
            if text == "📸 Photo":
                await self.photo_handler(update, context)
            elif text == "🎵 Audio":
                await self.audio_handler(update, context)
            elif text == "🎮 Game":
                await self.game_handler(update, context)
            elif text == "📄 Document":
                await self.document_handler(update, context)
            elif text == "🎥 Video":
                await self.video_handler(update, context)
            elif text == "📊 Poll":
                await self.poll_handler(update, context)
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
            elif text == "🧠 Quiz":
                await self.quiz_handler(update, context)
            elif text == "📊 Stats":
                await self.stats_handler(update, context)
            elif text == "🌤️ Weather":
                await self.weather_handler(update, context)
            elif text == "📰 News":
                await self.news_handler(update, context)
            elif text == "💱 Convert":
                await self.convert_handler(update, context)
            elif text == "⏰ Remind":
                await self.remind_handler(update, context)
            elif text == "📝 Todo":
                await self.todo_handler(update, context)
            elif text == "🧮 Calc":
                await self.calc_handler(update, context)
            elif text == "🌐 Translate":
                await self.translate_handler(update, context)
            elif text == "😂 Joke":
                await self.joke_handler(update, context)
            elif text == "💭 Quote":
                await self.quote_handler(update, context)
            elif text == "🤓 Fact":
                await self.fact_handler(update, context)
            elif text == "🚀 Motivate":
                await self.motivate_handler(update, context)
            elif text == "🕐 Timezone":
                await self.timezone_handler(update, context)
            elif text == "🔄 Unit":
                await self.unit_handler(update, context)
            elif text == "🔐 Password":
                await self.password_handler(update, context)
            elif text == "📱 QR":
                await self.qr_handler(update, context)
            elif text == "🔍 Define":
                await self.define_handler(update, context)
            elif text == "🧮 Solve":
                await self.solve_handler(update, context)
            elif text == "💾 Snippet":
                await self.snippet_handler(update, context)
            elif text == "📅 Event":
                await self.event_handler(update, context)
            elif text == "🎯 Habit":
                await self.habit_handler(update, context)
            elif text == "🔄 Help":
                await self.help_handler(update, context)
            elif text == "✏️ Edit Message":
                await self.editmessage_handler(update, context)
            elif text == "🗑️ Delete Message":
                await self.deletemessage_handler(update, context)
            elif text == "❌ Remove Keyboard":
                reply_markup = ReplyKeyboardMarkup(
                    [], resize_keyboard=True, one_time_keyboard=True
                )
                await update.message.reply_text(
                    "Keyboard removed.", reply_markup=reply_markup
                )

    def run(self):
        self.app.run_polling()


# Usage
if __name__ == "__main__":
    load_dotenv()

    TOKEN = os.getenv("TELEGRAM_BOT_TOKEN", "Unset")
    if TOKEN == "Unset":
        print("Error: TELEGRAM_BOT_TOKEN not found in environment variables")
        sys.exit(1)

    bot = TelegramBotApp(TOKEN)

    try:
        print("🤖 Bot started successfully! Press Ctrl+C to stop.")
        bot.run()
    except KeyboardInterrupt:
        print("\n🛑 Bot stopped by user (Ctrl+C)")
        # Ensure database connection is closed
        if hasattr(bot, "conn"):
            bot.conn.close()
            print("💾 Database connection closed")

        # Cancel all pending tasks to prevent "Task was destroyed but it is pending" error
        try:
            import asyncio

            loop = asyncio.get_event_loop()
            current_task = asyncio.current_task(loop)
            pending_tasks = [
                t for t in asyncio.all_tasks(loop) if t != current_task and not t.done()
            ]
            for task in pending_tasks:
                task.cancel()
        except Exception as e:
            print(f"Warning: Error cancelling tasks: {e}")

        # Give it a moment for cleanup
        import time

        time.sleep(0.1)

        print("👋 Bot shutdown complete")
        sys.exit(0)
    except Exception as e:
        print(f"❌ Bot crashed with error: {e}")
        # Ensure database connection is closed
        if hasattr(bot, "conn"):
            bot.conn.close()
            print("💾 Database connection closed")
        sys.exit(1)
