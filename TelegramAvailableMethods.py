import aiohttp
from typing import Optional, List, Dict, Any, Union, IO, Callable
import asyncio
import logging

logger = logging.getLogger(__name__)


class TelegramBotAPI:
    def __init__(self, token: str):
        self.base_url = "https://api.telegram.org/bot" + token + "/"
        self.session = aiohttp.ClientSession()

    async def _request(
        self,
        method: str,
        params: Optional[Dict[str, Any]] = None,
        files: Optional[Dict[str, tuple]] = None,
        http_method: str = "POST",
    ):
        url = self.base_url + method
        params = params or {}

        if files:
            form = aiohttp.FormData()
            for key, value in params.items():
                form.add_field(key, str(value) if value is not None else "")
            for key, value in files.items():
                form.add_field(key, value[1], filename=value[0])
            async with self.session.post(url, data=form) as response:
                if response.status != 200:
                    logger.error(await response.text())
                    raise Exception(await response.text())
                return await response.json()
        else:
            if http_method == "GET":
                async with self.session.get(url, params=params) as response:
                    if response.status != 200:
                        logger.error(await response.text())
                        raise Exception(await response.text())
                    return await response.json()
            else:
                async with self.session.post(url, json=params) as response:
                    if response.status != 200:
                        logger.error(await response.text())
                        raise Exception(await response.text())
                    return await response.json()

    async def getMe(self) -> Dict[str, Any]:
        """A simple method for testing your bot's authentication token. Returns basic information about the bot in form of a User object."""
        return (await self._request("getMe", http_method="GET"))["result"]

    async def logOut(self) -> bool:
        """Use this method to log out from the cloud Bot API server before launching the bot locally. Returns True on success."""
        return (await self._request("logOut"))["result"]

    async def close(self) -> bool:
        """Use this method to close the bot instance before moving it from one local server to another. Returns True on success."""
        return (await self._request("close"))["result"]

    async def sendMessage(
        self,
        chat_id: Union[int, str],
        text: str,
        message_thread_id: Optional[int] = None,
        parse_mode: Optional[str] = None,
        entities: Optional[List[Dict[str, Any]]] = None,
        link_preview_options: Optional[Dict[str, Any]] = None,
        disable_notification: Optional[bool] = None,
        protect_content: Optional[bool] = None,
        message_effect_id: Optional[str] = None,
        reply_parameters: Optional[Dict[str, Any]] = None,
        reply_markup: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, Any]:
        """Use this method to send text messages. Returns the sent Message on success."""
        params = {
            "chat_id": chat_id,
            "text": text,
            "message_thread_id": message_thread_id,
            "parse_mode": parse_mode,
            "entities": entities,
            "link_preview_options": link_preview_options,
            "disable_notification": disable_notification,
            "protect_content": protect_content,
            "message_effect_id": message_effect_id,
            "reply_parameters": reply_parameters,
            "reply_markup": reply_markup,
        }
        params = {k: v for k, v in params.items() if v is not None}
        return (await self._request("sendMessage", params))["result"]

    async def forwardMessage(
        self,
        chat_id: Union[int, str],
        from_chat_id: Union[int, str],
        message_id: int,
        message_thread_id: Optional[int] = None,
        disable_notification: Optional[bool] = None,
        protect_content: Optional[bool] = None,
    ) -> Dict[str, Any]:
        """Use this method to forward messages of any kind. Returns the sent Message on success."""
        params = {
            "chat_id": chat_id,
            "from_chat_id": from_chat_id,
            "message_id": message_id,
            "message_thread_id": message_thread_id,
            "disable_notification": disable_notification,
            "protect_content": protect_content,
        }
        params = {k: v for k, v in params.items() if v is not None}
        return (await self._request("forwardMessage", params))["result"]

    async def forwardMessages(
        self,
        chat_id: Union[int, str],
        from_chat_id: Union[int, str],
        message_ids: List[int],
        message_thread_id: Optional[int] = None,
        disable_notification: Optional[bool] = None,
        protect_content: Optional[bool] = None,
    ) -> List[Dict[str, Any]]:
        """Use this method to forward multiple messages of any kind. Returns an array of the sent Messages on success."""
        params = {
            "chat_id": chat_id,
            "from_chat_id": from_chat_id,
            "message_ids": message_ids,
            "message_thread_id": message_thread_id,
            "disable_notification": disable_notification,
            "protect_content": protect_content,
        }
        params = {k: v for k, v in params.items() if v is not None}
        return (await self._request("forwardMessages", params))["result"]

    async def copyMessage(
        self,
        chat_id: Union[int, str],
        from_chat_id: Union[int, str],
        message_id: int,
        message_thread_id: Optional[int] = None,
        caption: Optional[str] = None,
        parse_mode: Optional[str] = None,
        caption_entities: Optional[List[Dict[str, Any]]] = None,
        show_caption_above_media: Optional[bool] = None,
        disable_notification: Optional[bool] = None,
        protect_content: Optional[bool] = None,
        reply_parameters: Optional[Dict[str, Any]] = None,
        reply_markup: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, Any]:
        """Use this method to copy messages of any kind. Returns the MessageId of the sent message on success."""
        params = {
            "chat_id": chat_id,
            "from_chat_id": from_chat_id,
            "message_id": message_id,
            "message_thread_id": message_thread_id,
            "caption": caption,
            "parse_mode": parse_mode,
            "caption_entities": caption_entities,
            "show_caption_above_media": show_caption_above_media,
            "disable_notification": disable_notification,
            "protect_content": protect_content,
            "reply_parameters": reply_parameters,
            "reply_markup": reply_markup,
        }
        params = {k: v for k, v in params.items() if v is not None}
        return (await self._request("copyMessage", params))["result"]

    async def copyMessages(
        self,
        chat_id: Union[int, str],
        from_chat_id: Union[int, str],
        message_ids: List[int],
        message_thread_id: Optional[int] = None,
        disable_notification: Optional[bool] = None,
        protect_content: Optional[bool] = None,
        remove_caption: Optional[bool] = None,
    ) -> List[Dict[str, Any]]:
        """Use this method to copy multiple messages of any kind. Returns an array of MessageId of the sent messages on success."""
        params = {
            "chat_id": chat_id,
            "from_chat_id": from_chat_id,
            "message_ids": message_ids,
            "message_thread_id": message_thread_id,
            "disable_notification": disable_notification,
            "protect_content": protect_content,
            "remove_caption": remove_caption,
        }
        params = {k: v for k, v in params.items() if v is not None}
        return (await self._request("copyMessages", params))["result"]

    async def sendPhoto(
        self,
        chat_id: Union[int, str],
        photo: Union[str, bytes, IO],
        message_thread_id: Optional[int] = None,
        caption: Optional[str] = None,
        parse_mode: Optional[str] = None,
        caption_entities: Optional[List[Dict[str, Any]]] = None,
        show_caption_above_media: Optional[bool] = None,
        has_spoiler: Optional[bool] = None,
        disable_notification: Optional[bool] = None,
        protect_content: Optional[bool] = None,
        message_effect_id: Optional[str] = None,
        reply_parameters: Optional[Dict[str, Any]] = None,
        reply_markup: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, Any]:
        """Use this method to send photos. Returns the sent Message on success."""
        params = {
            "chat_id": chat_id,
            "message_thread_id": message_thread_id,
            "caption": caption,
            "parse_mode": parse_mode,
            "caption_entities": caption_entities,
            "show_caption_above_media": show_caption_above_media,
            "has_spoiler": has_spoiler,
            "disable_notification": disable_notification,
            "protect_content": protect_content,
            "message_effect_id": message_effect_id,
            "reply_parameters": reply_parameters,
            "reply_markup": reply_markup,
        }
        files = None
        if not isinstance(photo, str):
            files = {
                "photo": (
                    ("photo.jpg", photo)
                    if isinstance(photo, bytes)
                    else ("photo.jpg", photo)
                )
            }
        else:
            params["photo"] = photo
        params = {k: v for k, v in params.items() if v is not None}
        return (await self._request("sendPhoto", params, files))["result"]

    async def sendAudio(
        self,
        chat_id: Union[int, str],
        audio: Union[str, bytes, IO],
        message_thread_id: Optional[int] = None,
        caption: Optional[str] = None,
        parse_mode: Optional[str] = None,
        caption_entities: Optional[List[Dict[str, Any]]] = None,
        duration: Optional[int] = None,
        performer: Optional[str] = None,
        title: Optional[str] = None,
        thumbnail: Optional[Union[str, bytes, IO]] = None,
        disable_notification: Optional[bool] = None,
        protect_content: Optional[bool] = None,
        message_effect_id: Optional[str] = None,
        reply_parameters: Optional[Dict[str, Any]] = None,
        reply_markup: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, Any]:
        """Use this method to send audio files. Returns the sent Message on success."""
        params = {
            "chat_id": chat_id,
            "message_thread_id": message_thread_id,
            "caption": caption,
            "parse_mode": parse_mode,
            "caption_entities": caption_entities,
            "duration": duration,
            "performer": performer,
            "title": title,
            "disable_notification": disable_notification,
            "protect_content": protect_content,
            "message_effect_id": message_effect_id,
            "reply_parameters": reply_parameters,
            "reply_markup": reply_markup,
        }
        files = {}
        if not isinstance(audio, str):
            files["audio"] = (
                ("audio.mp3", audio)
                if isinstance(audio, bytes)
                else ("audio.mp3", audio)
            )
        else:
            params["audio"] = audio
        if thumbnail and not isinstance(thumbnail, str):
            files["thumbnail"] = (
                ("thumbnail.jpg", thumbnail)
                if isinstance(thumbnail, bytes)
                else ("thumbnail.jpg", thumbnail)
            )
        else:
            params["thumbnail"] = thumbnail
        params = {k: v for k, v in params.items() if v is not None}
        return (await self._request("sendAudio", params, files))["result"]

    # Similar implementations for sendDocument, sendVideo, sendAnimation, sendVoice, sendVideoNote - omitted for brevity, follow the pattern of sendAudio or sendPhoto

    async def sendPaidMedia(
        self,
        chat_id: Union[int, str],
        star_count: int,
        media: List[Dict[str, Any]],
        caption: Optional[str] = None,
        parse_mode: Optional[str] = None,
        caption_entities: Optional[List[Dict[str, Any]]] = None,
        show_caption_above_media: Optional[bool] = None,
        disable_notification: Optional[bool] = None,
        protect_content: Optional[bool] = None,
        reply_parameters: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, Any]:
        """Use this method to send paid media to channel chats. Returns the sent Message on success."""
        params = {
            "chat_id": chat_id,
            "star_count": star_count,
            "media": media,
            "caption": caption,
            "parse_mode": parse_mode,
            "caption_entities": caption_entities,
            "show_caption_above_media": show_caption_above_media,
            "disable_notification": disable_notification,
            "protect_content": protect_content,
            "reply_parameters": reply_parameters,
        }
        params = {k: v for k, v in params.items() if v is not None}
        return (await self._request("sendPaidMedia", params))["result"]

    async def sendMediaGroup(
        self,
        chat_id: Union[int, str],
        media: List[Dict[str, Any]],
        message_thread_id: Optional[int] = None,
        disable_notification: Optional[bool] = None,
        protect_content: Optional[bool] = None,
        message_effect_id: Optional[str] = None,
        reply_parameters: Optional[Dict[str, Any]] = None,
    ) -> List[Dict[str, Any]]:
        """Use this method to send a group of photos, videos, documents or audios as an album. Returns an array of the sent Messages on success."""
        params = {
            "chat_id": chat_id,
            "media": media,
            "message_thread_id": message_thread_id,
            "disable_notification": disable_notification,
            "protect_content": protect_content,
            "message_effect_id": message_effect_id,
            "reply_parameters": reply_parameters,
        }
        params = {k: v for k, v in params.items() if v is not None}
        return (await self._request("sendMediaGroup", params))["result"]

    # Continue with similar implementations for sendLocation, sendVenue, sendContact, sendPoll, sendDice, sendChatAction

    async def sendChecklist(
        self,
        chat_id: Union[int, str],
        checklist: Dict[str, Any],
        business_connection_id: Optional[str] = None,
        message_thread_id: Optional[int] = None,
        reply_parameters: Optional[Dict[str, Any]] = None,
        reply_markup: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, Any]:
        """Allows bots to send a checklist on behalf of a business account. Returns the sent Message on success."""
        params = {
            "chat_id": chat_id,
            "checklist": checklist,
            "business_connection_id": business_connection_id,
            "message_thread_id": message_thread_id,
            "reply_parameters": reply_parameters,
            "reply_markup": reply_markup,
        }
        params = {k: v for k, v in params.items() if v is not None}
        return (await self._request("sendChecklist", params))["result"]

    async def setMessageReaction(
        self,
        chat_id: Union[int, str],
        message_id: int,
        reaction: List[Dict[str, Any]],
        is_big: Optional[bool] = None,
    ) -> bool:
        """Use this method to change the chosen reactions on a message. Returns True on success."""
        params = {
            "chat_id": chat_id,
            "message_id": message_id,
            "reaction": reaction,
            "is_big": is_big,
        }
        params = {k: v for k, v in params.items() if v is not None}
        return (await self._request("setMessageReaction", params))["result"]

    async def getUserProfilePhotos(
        self, user_id: int, offset: Optional[int] = None, limit: Optional[int] = None
    ) -> Dict[str, Any]:
        """Use this method to get a list of profile pictures for a user. Returns a UserProfilePhotos object."""
        params = {
            "user_id": user_id,
            "offset": offset,
            "limit": limit,
        }
        params = {k: v for k, v in params.items() if v is not None}
        return (await self._request("getUserProfilePhotos", params))["result"]

    async def setUserEmojiStatus(self, emoji_status: Dict[str, Any]) -> bool:
        """Use this method to change the bot's emoji status. Returns True on success."""
        params = {
            "emoji_status": emoji_status,
        }
        return (await self._request("setUserEmojiStatus", params))["result"]

    async def getFile(self, file_id: str) -> Dict[str, Any]:
        """Use this method to get basic info about a file and prepare it for downloading. Returns a File object."""
        params = {
            "file_id": file_id,
        }
        return (await self._request("getFile", params))["result"]

    # Continue with banChatMember, unbanChatMember, restrictChatMember, promoteChatMember, setChatAdministratorCustomTitle, banChatSenderChat, unbanChatSenderChat, setChatPermissions, exportChatInviteLink, createChatInviteLink, editChatInviteLink, createChatSubscriptionInviteLink, editChatSubscriptionInviteLink, revokeChatInviteLink, approveChatJoinRequest, declineChatJoinRequest, setChatPhoto (with file handling), deleteChatPhoto, setChatTitle, setChatDescription, pinChatMessage, unpinChatMessage, unpinAllChatMessages, leaveChat, getChat, getChatAdministrators, getChatMemberCount, getChatMember, setChatStickerSet, deleteChatStickerSet, getForumTopicIconStickers, createForumTopic, editForumTopic, closeForumTopic, reopenForumTopic, deleteForumTopic, unpinAllForumTopicMessages, editGeneralForumTopic, closeGeneralForumTopic, reopenGeneralForumTopic, hideGeneralForumTopic, unhideGeneralForumTopic, unpinAllGeneralForumTopicMessages, answerCallbackQuery

    async def getUserChatBoosts(
        self, chat_id: Union[int, str], user_id: int
    ) -> Dict[str, Any]:
        """Use this method to get the list of boosts added to a chat by a user. Returns a UserChatBoosts object."""
        params = {
            "chat_id": chat_id,
            "user_id": user_id,
        }
        return (await self._request("getUserChatBoosts", params))["result"]

    async def getBusinessConnection(
        self, business_connection_id: str
    ) -> Dict[str, Any]:
        """Use this method to get information about the connection of the bot with a business account. Returns a BusinessConnection object."""
        params = {
            "business_connection_id": business_connection_id,
        }
        return (await self._request("getBusinessConnection", params))["result"]

    async def setMyCommands(
        self,
        commands: List[Dict[str, Any]],
        scope: Optional[Dict[str, Any]] = None,
        language_code: Optional[str] = None,
    ) -> bool:
        """Use this method to change the list of the bot's commands. Returns True on success."""
        params = {
            "commands": commands,
            "scope": scope,
            "language_code": language_code,
        }
        params = {k: v for k, v in params.items() if v is not None}
        return (await self._request("setMyCommands", params))["result"]

    # Similar for deleteMyCommands, getMyCommands, setMyName, getMyName, setMyDescription, getMyDescription, setMyShortDescription, getMyShortDescription, setChatMenuButton, getChatMenuButton, setMyDefaultAdministratorRights, getMyDefaultAdministratorRights

    async def getAvailableGifts(
        self,
        user_id: Optional[int] = None,
        currency: Optional[str] = None,
        only_available: Optional[bool] = None,
    ) -> Dict[str, Any]:
        """Use this method to get information about available gifts for the user. Returns a list of available gifts."""
        params = {
            "user_id": user_id,
            "currency": currency,
            "only_available": only_available,
        }
        params = {k: v for k, v in params.items() if v is not None}
        return (await self._request("getAvailableGifts", params))["result"]

    async def sendGift(
        self,
        chat_id: Union[int, str],
        gift: Dict[str, Any],
        reply_parameters: Optional[Dict[str, Any]] = None,
        reply_markup: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, Any]:
        """Allows bots to send a gift on behalf of a business account. Returns the sent Message on success."""
        params = {
            "chat_id": chat_id,
            "gift": gift,
            "reply_parameters": reply_parameters,
            "reply_markup": reply_markup,
        }
        params = {k: v for k, v in params.items() if v is not None}
        return (await self._request("sendGift", params))["result"]

    async def giftPremiumSubscription(
        self, user_id: int, currency: str, amount: int
    ) -> bool:
        """Allows bots to gift a user a Telegram Premium subscription paid in Telegram Stars. Returns True on success."""
        params = {
            "user_id": user_id,
            "currency": currency,
            "amount": amount,
        }
        return (await self._request("giftPremiumSubscription", params))["result"]

    async def verifyUser(self, user_id: int) -> bool:
        """Use this method to verify a user. Returns True on success."""
        params = {
            "user_id": user_id,
        }
        return (await self._request("verifyUser", params))["result"]

    async def verifyChat(self, chat_id: Union[int, str]) -> bool:
        """Use this method to verify a chat. Returns True on success."""
        params = {
            "chat_id": chat_id,
        }
        return (await self._request("verifyChat", params))["result"]

    async def removeUserVerification(self, user_id: int) -> bool:
        """Use this method to remove verification from a user. Returns True on success."""
        params = {
            "user_id": user_id,
        }
        return (await self._request("removeUserVerification", params))["result"]

    async def removeChatVerification(
        self, chat_id: Union[int, str], message_id: int
    ) -> bool:
        """Use this method to remove verification from a chat. Returns True on success."""
        params = {
            "chat_id": chat_id,
            "message_id": message_id,
        }
        return (await self._request("removeChatVerification", params))["result"]

    async def readBusinessMessage(
        self, business_connection_id: str, chat_id: Union[int, str], message_id: int
    ) -> bool:
        """Use this method to mark a business message as read. Returns True on success."""
        params = {
            "business_connection_id": business_connection_id,
            "chat_id": chat_id,
            "message_id": message_id,
        }
        return (await self._request("readBusinessMessage", params))["result"]

    async def deleteBusinessMessages(
        self,
        business_connection_id: str,
        chat_id: Union[int, str],
        message_ids: List[int],
    ) -> bool:
        """Use this method to delete business messages. Returns True on success."""
        params = {
            "business_connection_id": business_connection_id,
            "chat_id": chat_id,
            "message_ids": message_ids,
        }
        return (await self._request("deleteBusinessMessages", params))["result"]

    async def setBusinessAccountName(
        self, business_connection_id: str, name: str
    ) -> bool:
        """Use this method to set the name of a business account. Returns True on success."""
        params = {
            "business_connection_id": business_connection_id,
            "name": name,
        }
        return (await self._request("setBusinessAccountName", params))["result"]

    async def setBusinessAccountUsername(
        self, business_connection_id: str, username: str
    ) -> bool:
        """Sets a username for a business account connected to the bot. Returns True on success."""
        params = {
            "business_connection_id": business_connection_id,
            "username": username,
        }
        return (await self._request("setBusinessAccountUsername", params))["result"]

    async def setBusinessAccountBio(
        self, business_connection_id: str, bio: str
    ) -> bool:
        """Use this method to set the bio of a business account. Returns True on success."""
        params = {
            "business_connection_id": business_connection_id,
            "bio": bio,
        }
        return (await self._request("setBusinessAccountBio", params))["result"]

    async def setBusinessAccountProfilePhoto(
        self, business_connection_id: str, photo: Union[str, bytes, IO]
    ) -> bool:
        """Use this method to set the profile photo of a business account. Returns True on success."""
        params = {
            "business_connection_id": business_connection_id,
        }
        files = None
        if not isinstance(photo, str):
            files = {
                "photo": (
                    ("photo.jpg", photo)
                    if isinstance(photo, bytes)
                    else ("photo.jpg", photo)
                )
            }
        else:
            params["photo"] = photo
        params = {k: v for k, v in params.items() if v is not None}
        return (await self._request("setBusinessAccountProfilePhoto", params, files))[
            "result"
        ]

    async def removeBusinessAccountProfilePhoto(
        self, business_connection_id: str
    ) -> bool:
        """Use this method to remove the profile photo of a business account. Returns True on success."""
        params = {
            "business_connection_id": business_connection_id,
        }
        return (await self._request("removeBusinessAccountProfilePhoto", params))[
            "result"
        ]

    async def setBusinessAccountGiftSettings(
        self, business_connection_id: str, settings: Dict[str, Any]
    ) -> bool:
        """Use this method to set gift settings for a business account. Returns True on success."""
        params = {
            "business_connection_id": business_connection_id,
            "settings": settings,
        }
        return (await self._request("setBusinessAccountGiftSettings", params))["result"]

    async def getBusinessAccountStarBalance(
        self, business_connection_id: str
    ) -> Dict[str, Any]:
        """Allows bots to get the current balance of Telegram Stars for a business account. Returns the balance."""
        params = {
            "business_connection_id": business_connection_id,
        }
        return (await self._request("getBusinessAccountStarBalance", params))["result"]

    async def transferBusinessAccountStars(
        self, business_connection_id: str, user_id: int, amount: int
    ) -> bool:
        """Use this method to transfer Telegram Stars from a business account to a user. Returns True on success."""
        params = {
            "business_connection_id": business_connection_id,
            "user_id": user_id,
            "amount": amount,
        }
        return (await self._request("transferBusinessAccountStars", params))["result"]

    async def getBusinessAccountGifts(
        self, business_connection_id: str
    ) -> List[Dict[str, Any]]:
        """Use this method to get gifts for a business account. Returns a list of gifts."""
        params = {
            "business_connection_id": business_connection_id,
        }
        return (await self._request("getBusinessAccountGifts", params))["result"]

    async def convertGiftToStars(self, gift_id: str) -> bool:
        """Use this method to convert a gift to Telegram Stars. Returns True on success."""
        params = {
            "gift_id": gift_id,
        }
        return (await self._request("convertGiftToStars", params))["result"]

    async def upgradeGift(self, gift_id: str) -> bool:
        """Use this method to upgrade a gift. Returns True on success."""
        params = {
            "gift_id": gift_id,
        }
        return (await self._request("upgradeGift", params))["result"]

    async def transferGift(self, gift_id: str, user_id: int) -> bool:
        """Use this method to transfer a gift to a user. Returns True on success."""
        params = {
            "gift_id": gift_id,
            "user_id": user_id,
        }
        return (await self._request("transferGift", params))["result"]

    async def postStory(
        self,
        chat_id: Union[int, str],
        media: Dict[str, Any],
        caption: Optional[str] = None,
        parse_mode: Optional[str] = None,
        caption_entities: Optional[List[Dict[str, Any]]] = None,
        privacy_settings: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, Any]:
        """Use this method to post a story on behalf of a business account. Returns the posted Story."""
        params = {
            "chat_id": chat_id,
            "media": media,
            "caption": caption,
            "parse_mode": parse_mode,
            "caption_entities": caption_entities,
            "privacy_settings": privacy_settings,
        }
        params = {k: v for k, v in params.items() if v is not None}
        return (await self._request("postStory", params))["result"]

    async def editStory(
        self,
        chat_id: Union[int, str],
        story_id: int,
        media: Optional[Dict[str, Any]] = None,
        caption: Optional[str] = None,
        parse_mode: Optional[str] = None,
        caption_entities: Optional[List[Dict[str, Any]]] = None,
        privacy_settings: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, Any]:
        """Use this method to edit a story. Returns the edited Story."""
        params = {
            "chat_id": chat_id,
            "story_id": story_id,
            "media": media,
            "caption": caption,
            "parse_mode": parse_mode,
            "caption_entities": caption_entities,
            "privacy_settings": privacy_settings,
        }
        params = {k: v for k, v in params.items() if v is not None}
        return (await self._request("editStory", params))["result"]

    async def deleteStory(self, chat_id: Union[int, str], story_id: int) -> bool:
        """Use this method to delete a story. Returns True on success."""
        params = {
            "chat_id": chat_id,
            "story_id": story_id,
        }
        return (await self._request("deleteStory", params))["result"]


class Bot:
    def __init__(self, token: str):
        self.api = TelegramBotAPI(token)
        self.command_handlers = {}
        self.message_handlers = []  # list of (filter_func, handler_func)
        self.offset = 0

    def command(self, cmd: str):
        def decorator(func):
            self.command_handlers[cmd] = func
            return func

        return decorator

    def message(self, filter_func: Callable[[Dict[str, Any]], bool] = lambda m: True):
        def decorator(func):
            self.message_handlers.append((filter_func, func))
            return func

        return decorator

    async def process_update(self, update: Dict[str, Any]):
        if "message" in update:
            message = update["message"]
            if "text" in message and message["text"].startswith("/"):
                parts = message["text"].split(" ", 1)
                cmd = parts[0][1:]
                if "@" in cmd:
                    cmd, bot_name = cmd.split("@")
                    me = await self.api.getMe()
                    if bot_name.lower() != me["username"].lower():
                        return
                if cmd in self.command_handlers:
                    await self.command_handlers[cmd](self, message)
                    return
            for filter_func, handler in self.message_handlers:
                if filter_func(message):
                    await handler(self, message)
                    return

    async def run_polling(self):
        while True:
            try:
                updates = (
                    await self.api._request(
                        "getUpdates", {"offset": self.offset + 1, "timeout": 30}
                    )
                )["result"]
                for update in updates:
                    self.offset = max(self.offset, update["update_id"])
                    await self.process_update(update)
            except Exception as e:
                logger.error(e)
                await asyncio.sleep(1)


# Example usage:
# class MyBot(Bot):
#     @command('start')
#     async def start_handler(self, message):
#         await self.api.sendMessage(message['chat']['id'], 'Hello!')
#
#     @command('story')
#     async def story_handler(self, message):
#         # Handle /story command
#         pass
#
#     @command('react')
#     async def react_handler(self, message):
#         # Handle /react command
#         pass
#
#     @command('unreact')
#     async def unreact_handler(self, message):
#         # Handle /unreact command
#         pass
#
#     # Recommendation: add more like 'help', 'settings', etc.
#     @command('help')
#     async def help_handler(self, message):
#         await self.api.sendMessage(message['chat']['id'], 'Help text')
#
# bot = MyBot('YOUR_TOKEN')
# asyncio.run(bot.run_polling())
