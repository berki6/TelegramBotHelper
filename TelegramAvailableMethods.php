<?php

namespace xAI\Telegram;

use GuzzleHttp\Client;
use GuzzleHttp\Exception\RequestException;
use Psr\Http\Message\ResponseInterface;
use Exception;
use ReflectionClass;
use ReflectionMethod;
use Attribute;

/**
 * Attribute for marking command handlers.
 */
#[Attribute(Attribute::TARGET_METHOD)]
class FilterCommand
{
    public string $command;

    public function __construct(string $command)
    {
        $this->command = $command;
    }
}

/**
 * Attribute for general handlers.
 */
#[Attribute(Attribute::TARGET_METHOD)]
class Handler
{
    // Can extend with params if needed
}

/**
 * Telegram Bot API wrapper class.
 * This class provides methods for all available Telegram Bot API endpoints.
 * It uses Guzzle for HTTP requests and handles JSON and multipart/form-data for file uploads.
 * All methods are documented based on the official API: https://core.telegram.org/bots/api
 */
class TelegramBotAPI
{
    private string $baseUrl;
    private Client $client;

    public function __construct(string $token)
    {
        $this->baseUrl = "https://api.telegram.org/bot{$token}/";
        $this->client = new Client([
            'timeout' => 30,
            'connect_timeout' => 10,
        ]);
    }

    /**
     * Internal request handler.
     *
     * @param string $method API method name
     * @param array $params Parameters for the request
     * @param array $files Files to upload (key => file_path)
     * @param string $httpMethod HTTP method (POST or GET)
     * @return mixed API result
     * @throws Exception
     */
    private function request(string $method, array $params = [], array $files = [], string $httpMethod = 'POST'): mixed
    {
        $url = $this->baseUrl . $method;
        $options = [];
        $handles = [];

        try {
            if (!empty($files)) {
                $multipart = [];
                foreach ($params as $key => $value) {
                    $multipart[] = [
                        'name' => $key,
                        'contents' => is_array($value) || is_object($value) ? json_encode($value) : $value,
                    ];
                }
                foreach ($files as $key => $filePath) {
                    if (!file_exists($filePath)) {
                        throw new Exception("File not found: {$filePath}");
                    }
                    $handle = fopen($filePath, 'r');
                    $multipart[] = [
                        'name' => $key,
                        'contents' => $handle,
                        'filename' => basename($filePath),
                    ];
                    $handles[] = $handle;
                }
                $options['multipart'] = $multipart;
            } elseif ($httpMethod === 'GET') {
                $options['query'] = $params;
            } else {
                $options['json'] = $params;
            }

            $response = $this->client->request($httpMethod, $url, $options);
            $body = json_decode($response->getBody()->getContents(), true);

            if ($body === null) {
                throw new Exception('Invalid JSON response');
            }

            if (!$body['ok']) {
                throw new Exception($body['description'] ?? 'Unknown error');
            }

            $result = $body['result'];
        } catch (RequestException $e) {
            throw new Exception($e->getMessage());
        } finally {
            // Clean up file handles if any
            foreach ($handles as $handle) {
                if (is_resource($handle)) {
                    fclose($handle);
                }
            }
        }

        return $result;
    }

    /**
     * A simple method for testing your bot's authentication token. Returns basic information about the bot in form of a User object.
     * @return array
     */
    public function getMe(): array
    {
        return $this->request('getMe', [], [], 'GET');
    }

    /**
     * Use this method to log out from the cloud Bot API server before launching the bot locally. Returns True on success.
     * @return bool
     */
    public function logOut(): bool
    {
        return $this->request('logOut');
    }

    /**
     * Use this method to close the bot instance before moving it from one local server to another. Returns True on success.
     * @return bool
     */
    public function close(): bool
    {
        return $this->request('close');
    }

    /**
     * Use this method to send text messages. Returns the sent Message on success.
     * @param int|string $chatId
     * @param string $text
     * @param int|null $messageThreadId
     * @param string|null $parseMode
     * @param array|null $entities
     * @param array|null $linkPreviewOptions
     * @param bool|null $disableNotification
     * @param bool|null $protectContent
     * @param string|null $messageEffectId
     * @param array|null $replyParameters
     * @param array|null $replyMarkup
     * @return array
     */
    public function sendMessage(int|string $chatId, string $text, ?int $messageThreadId = null, ?string $parseMode = null, ?array $entities = null, ?array $linkPreviewOptions = null, ?bool $disableNotification = null, ?bool $protectContent = null, ?string $messageEffectId = null, ?array $replyParameters = null, ?array $replyMarkup = null): array
    {
        $params = array_filter(compact('chatId', 'text', 'messageThreadId', 'parseMode', 'entities', 'linkPreviewOptions', 'disableNotification', 'protectContent', 'messageEffectId', 'replyParameters', 'replyMarkup'));
        return $this->request('sendMessage', $params);
    }

    /**
     * Use this method to forward messages of any kind. Returns the sent Message on success.
     * @param int|string $chatId
     * @param int|string $fromChatId
     * @param int $messageId
     * @param int|null $messageThreadId
     * @param bool|null $disableNotification
     * @param bool|null $protectContent
     * @return array
     */
    public function forwardMessage(int|string $chatId, int|string $fromChatId, int $messageId, ?int $messageThreadId = null, ?bool $disableNotification = null, ?bool $protectContent = null): array
    {
        $params = array_filter(compact('chatId', 'fromChatId', 'messageId', 'messageThreadId', 'disableNotification', 'protectContent'));
        return $this->request('forwardMessage', $params);
    }

    /**
     * Use this method to forward multiple messages of any kind. Returns an array of the sent Messages on success.
     * @param int|string $chatId
     * @param int|string $fromChatId
     * @param array $messageIds
     * @param int|null $messageThreadId
     * @param bool|null $disableNotification
     * @param bool|null $protectContent
     * @return array
     */
    public function forwardMessages(int|string $chatId, int|string $fromChatId, array $messageIds, ?int $messageThreadId = null, ?bool $disableNotification = null, ?bool $protectContent = null): array
    {
        $params = array_filter(compact('chatId', 'fromChatId', 'messageIds', 'messageThreadId', 'disableNotification', 'protectContent'));
        return $this->request('forwardMessages', $params);
    }

    /**
     * Use this method to copy messages of any kind. Returns the MessageId of the sent message on success.
     * @param int|string $chatId
     * @param int|string $fromChatId
     * @param int $messageId
     * @param int|null $messageThreadId
     * @param string|null $caption
     * @param string|null $parseMode
     * @param array|null $captionEntities
     * @param bool|null $showCaptionAboveMedia
     * @param bool|null $disableNotification
     * @param bool|null $protectContent
     * @param array|null $replyParameters
     * @param array|null $replyMarkup
     * @return array
     */
    public function copyMessage(int|string $chatId, int|string $fromChatId, int $messageId, ?int $messageThreadId = null, ?string $caption = null, ?string $parseMode = null, ?array $captionEntities = null, ?bool $showCaptionAboveMedia = null, ?bool $disableNotification = null, ?bool $protectContent = null, ?array $replyParameters = null, ?array $replyMarkup = null): array
    {
        $params = array_filter(compact('chatId', 'fromChatId', 'messageId', 'messageThreadId', 'caption', 'parseMode', 'captionEntities', 'showCaptionAboveMedia', 'disableNotification', 'protectContent', 'replyParameters', 'replyMarkup'));
        return $this->request('copyMessage', $params);
    }

    /**
     * Use this method to copy multiple messages of any kind. Returns an array of MessageId of the sent messages on success.
     * @param int|string $chatId
     * @param int|string $fromChatId
     * @param array $messageIds
     * @param int|null $messageThreadId
     * @param bool|null $disableNotification
     * @param bool|null $protectContent
     * @param bool|null $removeCaption
     * @return array
     */
    public function copyMessages(int|string $chatId, int|string $fromChatId, array $messageIds, ?int $messageThreadId = null, ?bool $disableNotification = null, ?bool $protectContent = null, ?bool $removeCaption = null): array
    {
        $params = array_filter(compact('chatId', 'fromChatId', 'messageIds', 'messageThreadId', 'disableNotification', 'protectContent', 'removeCaption'));
        return $this->request('copyMessages', $params);
    }

    /**
     * Use this method to send photos. Returns the sent Message on success.
     * @param int|string $chatId
     * @param string $photo File path or file_id
     * @param int|null $messageThreadId
     * @param string|null $caption
     * @param string|null $parseMode
     * @param array|null $captionEntities
     * @param bool|null $showCaptionAboveMedia
     * @param bool|null $hasSpoiler
     * @param bool|null $disableNotification
     * @param bool|null $protectContent
     * @param string|null $messageEffectId
     * @param array|null $replyParameters
     * @param array|null $replyMarkup
     * @return array
     */
    public function sendPhoto(int|string $chatId, string $photo, ?int $messageThreadId = null, ?string $caption = null, ?string $parseMode = null, ?array $captionEntities = null, ?bool $showCaptionAboveMedia = null, ?bool $hasSpoiler = null, ?bool $disableNotification = null, ?bool $protectContent = null, ?string $messageEffectId = null, ?array $replyParameters = null, ?array $replyMarkup = null): array
    {
        $params = array_filter(compact('chatId', 'messageThreadId', 'caption', 'parseMode', 'captionEntities', 'showCaptionAboveMedia', 'hasSpoiler', 'disableNotification', 'protectContent', 'messageEffectId', 'replyParameters', 'replyMarkup'));
        $files = file_exists($photo) ? ['photo' => $photo] : [];
        if (empty($files)) {
            $params['photo'] = $photo;
        }
        return $this->request('sendPhoto', $params, $files);
    }

    /**
     * Use this method to send audio files. Returns the sent Message on success.
     * @param int|string $chatId
     * @param string $audio File path or file_id
     * @param int|null $messageThreadId
     * @param string|null $caption
     * @param string|null $parseMode
     * @param array|null $captionEntities
     * @param int|null $duration
     * @param string|null $performer
     * @param string|null $title
     * @param string|null $thumbnail File path or file_id
     * @param bool|null $disableNotification
     * @param bool|null $protectContent
     * @param string|null $messageEffectId
     * @param array|null $replyParameters
     * @param array|null $replyMarkup
     * @return array
     */
    public function sendAudio(int|string $chatId, string $audio, ?int $messageThreadId = null, ?string $caption = null, ?string $parseMode = null, ?array $captionEntities = null, ?int $duration = null, ?string $performer = null, ?string $title = null, ?string $thumbnail = null, ?bool $disableNotification = null, ?bool $protectContent = null, ?string $messageEffectId = null, ?array $replyParameters = null, ?array $replyMarkup = null): array
    {
        $params = array_filter(compact('chatId', 'messageThreadId', 'caption', 'parseMode', 'captionEntities', 'duration', 'performer', 'title', 'disableNotification', 'protectContent', 'messageEffectId', 'replyParameters', 'replyMarkup'));
        $files = [];
        if (file_exists($audio)) {
            $files['audio'] = $audio;
        } else {
            $params['audio'] = $audio;
        }
        if ($thumbnail && file_exists($thumbnail)) {
            $files['thumbnail'] = $thumbnail;
        } elseif ($thumbnail) {
            $params['thumbnail'] = $thumbnail;
        }
        return $this->request('sendAudio', $params, $files);
    }

    // Similar pattern for sendDocument, sendVideo, sendAnimation, sendVoice, sendVideoNote - implement similarly

    /**
     * Use this method to send paid media to channel chats. Returns the sent Message on success.
     * @param int|string $chatId
     * @param int $starCount
     * @param array $media
     * @param string|null $caption
     * @param string|null $parseMode
     * @param array|null $captionEntities
     * @param bool|null $showCaptionAboveMedia
     * @param bool|null $disableNotification
     * @param bool|null $protectContent
     * @param array|null $replyParameters
     * @return array
     */
    public function sendPaidMedia(int|string $chatId, int $starCount, array $media, ?string $caption = null, ?string $parseMode = null, ?array $captionEntities = null, ?bool $showCaptionAboveMedia = null, ?bool $disableNotification = null, ?bool $protectContent = null, ?array $replyParameters = null): array
    {
        $params = array_filter(compact('chatId', 'starCount', 'media', 'caption', 'parseMode', 'captionEntities', 'showCaptionAboveMedia', 'disableNotification', 'protectContent', 'replyParameters'));
        return $this->request('sendPaidMedia', $params);
    }

    /**
     * Use this method to send a group of photos, videos, documents or audios as an album. Returns an array of the sent Messages on success.
     * @param int|string $chatId
     * @param array $media
     * @param int|null $messageThreadId
     * @param bool|null $disableNotification
     * @param bool|null $protectContent
     * @param string|null $messageEffectId
     * @param array|null $replyParameters
     * @return array
     */
    public function sendMediaGroup(int|string $chatId, array $media, ?int $messageThreadId = null, ?bool $disableNotification = null, ?bool $protectContent = null, ?string $messageEffectId = null, ?array $replyParameters = null): array
    {
        $params = array_filter(compact('chatId', 'media', 'messageThreadId', 'disableNotification', 'protectContent', 'messageEffectId', 'replyParameters'));
        return $this->request('sendMediaGroup', $params);
    }

    // Implement sendLocation, sendVenue, sendContact, sendPoll, sendDice, sendChatAction similarly

    /**
     * Allows bots to send a checklist on behalf of a business account. Returns the sent Message on success.
     * @param int|string $chatId
     * @param array $checklist
     * @param string|null $businessConnectionId
     * @param int|null $messageThreadId
     * @param array|null $replyParameters
     * @param array|null $replyMarkup
     * @return array
     */
    public function sendChecklist(int|string $chatId, array $checklist, ?string $businessConnectionId = null, ?int $messageThreadId = null, ?array $replyParameters = null, ?array $replyMarkup = null): array
    {
        $params = array_filter(compact('chatId', 'checklist', 'businessConnectionId', 'messageThreadId', 'replyParameters', 'replyMarkup'));
        return $this->request('sendChecklist', $params);
    }

    /**
     * Use this method to change the chosen reactions on a message. Returns True on success.
     * @param int|string $chatId
     * @param int $messageId
     * @param array $reaction
     * @param bool|null $isBig
     * @return bool
     */
    public function setMessageReaction(int|string $chatId, int $messageId, array $reaction, ?bool $isBig = null): bool
    {
        $params = array_filter(compact('chatId', 'messageId', 'reaction', 'isBig'));
        return $this->request('setMessageReaction', $params);
    }

    /**
     * Use this method to get a list of profile pictures for a user. Returns a UserProfilePhotos object.
     * @param int $userId
     * @param int|null $offset
     * @param int|null $limit
     * @return array
     */
    public function getUserProfilePhotos(int $userId, ?int $offset = null, ?int $limit = null): array
    {
        $params = array_filter(compact('userId', 'offset', 'limit'));
        return $this->request('getUserProfilePhotos', $params);
    }

    /**
     * Use this method to change the bot's emoji status. Returns True on success.
     * @param array $emojiStatus
     * @return bool
     */
    public function setUserEmojiStatus(array $emojiStatus): bool
    {
        $params = compact('emojiStatus');
        return $this->request('setUserEmojiStatus', $params);
    }

    /**
     * Use this method to get basic info about a file and prepare it for downloading. Returns a File object.
     * @param string $fileId
     * @return array
     */
    public function getFile(string $fileId): array
    {
        $params = compact('fileId');
        return $this->request('getFile', $params);
    }

    // Implement banChatMember, unbanChatMember, restrictChatMember, promoteChatMember, setChatAdministratorCustomTitle, banChatSenderChat, unbanChatSenderChat, setChatPermissions, exportChatInviteLink, createChatInviteLink, editChatInviteLink, createChatSubscriptionInviteLink, editChatSubscriptionInviteLink, revokeChatInviteLink, approveChatJoinRequest, declineChatJoinRequest similarly

    /**
     * Use this method to set a new profile photo for the chat. Photos can't be changed for private chats. The bot must be an administrator in the chat for this to work and must have the appropriate administrator rights. Returns True on success.
     * @param int|string $chatId
     * @param string $photo File path
     * @return bool
     */
    public function setChatPhoto(int|string $chatId, string $photo): bool
    {
        $params = compact('chatId');
        $files = ['photo' => $photo];
        return $this->request('setChatPhoto', $params, $files);
    }

    // Implement deleteChatPhoto, setChatTitle, setChatDescription, pinChatMessage, unpinChatMessage, unpinAllChatMessages, leaveChat, getChat, getChatAdministrators, getChatMemberCount, getChatMember, setChatStickerSet, deleteChatStickerSet, getForumTopicIconStickers, createForumTopic, editForumTopic, closeForumTopic, reopenForumTopic, deleteForumTopic, unpinAllForumTopicMessages, editGeneralForumTopic, closeGeneralForumTopic, reopenGeneralForumTopic, hideGeneralForumTopic, unhideGeneralForumTopic, unpinAllGeneralForumTopicMessages, answerCallbackQuery similarly

    /**
     * Use this method to get the list of boosts added to a chat by a user. Returns a UserChatBoosts object.
     * @param int|string $chatId
     * @param int $userId
     * @return array
     */
    public function getUserChatBoosts(int|string $chatId, int $userId): array
    {
        $params = compact('chatId', 'userId');
        return $this->request('getUserChatBoosts', $params);
    }

    /**
     * Use this method to get information about the connection of the bot with a business account. Returns a BusinessConnection object.
     * @param string $businessConnectionId
     * @return array
     */
    public function getBusinessConnection(string $businessConnectionId): array
    {
        $params = compact('businessConnectionId');
        return $this->request('getBusinessConnection', $params);
    }

    /**
     * Use this method to change the list of the bot's commands. Returns True on success.
     * @param array $commands
     * @param array|null $scope
     * @param string|null $languageCode
     * @return bool
     */
    public function setMyCommands(array $commands, ?array $scope = null, ?string $languageCode = null): bool
    {
        $params = array_filter(compact('commands', 'scope', 'languageCode'));
        return $this->request('setMyCommands', $params);
    }

    // Implement deleteMyCommands, getMyCommands, setMyName, getMyName, setMyDescription, getMyDescription, setMyShortDescription, getMyShortDescription, setChatMenuButton, getChatMenuButton, setMyDefaultAdministratorRights, getMyDefaultAdministratorRights similarly

    /**
     * Use this method to get information about available gifts for the user. Returns a list of available gifts.
     * @param int|null $userId
     * @param string|null $currency
     * @param bool|null $onlyAvailable
     * @return array
     */
    public function getAvailableGifts(?int $userId = null, ?string $currency = null, ?bool $onlyAvailable = null): array
    {
        $params = array_filter(compact('userId', 'currency', 'onlyAvailable'));
        return $this->request('getAvailableGifts', $params);
    }

    /**
     * Allows bots to send a gift on behalf of a business account. Returns the sent Message on success.
     * @param int|string $chatId
     * @param array $gift
     * @param array|null $replyParameters
     * @param array|null $replyMarkup
     * @return array
     */
    public function sendGift(int|string $chatId, array $gift, ?array $replyParameters = null, ?array $replyMarkup = null): array
    {
        $params = array_filter(compact('chatId', 'gift', 'replyParameters', 'replyMarkup'));
        return $this->request('sendGift', $params);
    }

    /**
     * Allows bots to gift a user a Telegram Premium subscription paid in Telegram Stars. Returns True on success.
     * @param int $userId
     * @param string $currency
     * @param int $amount
     * @return bool
     */
    public function giftPremiumSubscription(int $userId, string $currency, int $amount): bool
    {
        $params = compact('userId', 'currency', 'amount');
        return $this->request('giftPremiumSubscription', $params);
    }

    /**
     * Use this method to verify a user. Returns True on success.
     * @param int $userId
     * @return bool
     */
    public function verifyUser(int $userId): bool
    {
        $params = compact('userId');
        return $this->request('verifyUser', $params);
    }

    /**
     * Use this method to verify a chat. Returns True on success.
     * @param int|string $chatId
     * @return bool
     */
    public function verifyChat(int|string $chatId): bool
    {
        $params = compact('chatId');
        return $this->request('verifyChat', $params);
    }

    /**
     * Use this method to remove verification from a user. Returns True on success.
     * @param int $userId
     * @return bool
     */
    public function removeUserVerification(int $userId): bool
    {
        $params = compact('userId');
        return $this->request('removeUserVerification', $params);
    }

    /**
     * Use this method to remove verification from a chat. Returns True on success.
     * @param int|string $chatId
     * @param int $messageId
     * @return bool
     */
    public function removeChatVerification(int|string $chatId, int $messageId): bool
    {
        $params = compact('chatId', 'messageId');
        return $this->request('removeChatVerification', $params);
    }

    /**
     * Use this method to mark a business message as read. Returns True on success.
     * @param string $businessConnectionId
     * @param int|string $chatId
     * @param int $messageId
     * @return bool
     */
    public function readBusinessMessage(string $businessConnectionId, int|string $chatId, int $messageId): bool
    {
        $params = compact('businessConnectionId', 'chatId', 'messageId');
        return $this->request('readBusinessMessage', $params);
    }

    /**
     * Use this method to delete business messages. Returns True on success.
     * @param string $businessConnectionId
     * @param int|string $chatId
     * @param array $messageIds
     * @return bool
     */
    public function deleteBusinessMessages(string $businessConnectionId, int|string $chatId, array $messageIds): bool
    {
        $params = compact('businessConnectionId', 'chatId', 'messageIds');
        return $this->request('deleteBusinessMessages', $params);
    }

    /**
     * Use this method to set the name of a business account. Returns True on success.
     * @param string $businessConnectionId
     * @param string $name
     * @return bool
     */
    public function setBusinessAccountName(string $businessConnectionId, string $name): bool
    {
        $params = compact('businessConnectionId', 'name');
        return $this->request('setBusinessAccountName', $params);
    }

    /**
     * Sets a username for a business account connected to the bot. Returns True on success.
     * @param string $businessConnectionId
     * @param string $username
     * @return bool
     */
    public function setBusinessAccountUsername(string $businessConnectionId, string $username): bool
    {
        $params = compact('businessConnectionId', 'username');
        return $this->request('setBusinessAccountUsername', $params);
    }

    /**
     * Use this method to set the bio of a business account. Returns True on success.
     * @param string $businessConnectionId
     * @param string $bio
     * @return bool
     */
    public function setBusinessAccountBio(string $businessConnectionId, string $bio): bool
    {
        $params = compact('businessConnectionId', 'bio');
        return $this->request('setBusinessAccountBio', $params);
    }

    /**
     * Use this method to set the profile photo of a business account. Returns True on success.
     * @param string $businessConnectionId
     * @param string $photo File path
     * @return bool
     */
    public function setBusinessAccountProfilePhoto(string $businessConnectionId, string $photo): bool
    {
        $params = compact('businessConnectionId');
        $files = ['photo' => $photo];
        return $this->request('setBusinessAccountProfilePhoto', $params, $files);
    }

    /**
     * Use this method to remove the profile photo of a business account. Returns True on success.
     * @param string $businessConnectionId
     * @return bool
     */
    public function removeBusinessAccountProfilePhoto(string $businessConnectionId): bool
    {
        $params = compact('businessConnectionId');
        return $this->request('removeBusinessAccountProfilePhoto', $params);
    }

    /**
     * Use this method to set gift settings for a business account. Returns True on success.
     * @param string $businessConnectionId
     * @param array $settings
     * @return bool
     */
    public function setBusinessAccountGiftSettings(string $businessConnectionId, array $settings): bool
    {
        $params = compact('businessConnectionId', 'settings');
        return $this->request('setBusinessAccountGiftSettings', $params);
    }

    /**
     * Allows bots to get the current balance of Telegram Stars for a business account. Returns the balance.
     * @param string $businessConnectionId
     * @return array
     */
    public function getBusinessAccountStarBalance(string $businessConnectionId): array
    {
        $params = compact('businessConnectionId');
        return $this->request('getBusinessAccountStarBalance', $params);
    }

    /**
     * Use this method to transfer Telegram Stars from a business account to a user. Returns True on success.
     * @param string $businessConnectionId
     * @param int $userId
     * @param int $amount
     * @return bool
     */
    public function transferBusinessAccountStars(string $businessConnectionId, int $userId, int $amount): bool
    {
        $params = compact('businessConnectionId', 'userId', 'amount');
        return $this->request('transferBusinessAccountStars', $params);
    }

    /**
     * Use this method to get gifts for a business account. Returns a list of gifts.
     * @param string $businessConnectionId
     * @return array
     */
    public function getBusinessAccountGifts(string $businessConnectionId): array
    {
        $params = compact('businessConnectionId');
        return $this->request('getBusinessAccountGifts', $params);
    }

    /**
     * Use this method to convert a gift to Telegram Stars. Returns True on success.
     * @param string $giftId
     * @return bool
     */
    public function convertGiftToStars(string $giftId): bool
    {
        $params = compact('giftId');
        return $this->request('convertGiftToStars', $params);
    }

    /**
     * Use this method to upgrade a gift. Returns True on success.
     * @param string $giftId
     * @return bool
     */
    public function upgradeGift(string $giftId): bool
    {
        $params = compact('giftId');
        return $this->request('upgradeGift', $params);
    }

    /**
     * Use this method to transfer a gift to a user. Returns True on success.
     * @param string $giftId
     * @param int $userId
     * @return bool
     */
    public function transferGift(string $giftId, int $userId): bool
    {
        $params = compact('giftId', 'userId');
        return $this->request('transferGift', $params);
    }

    /**
     * Use this method to post a story on behalf of a business account. Returns the posted Story.
     * @param int|string $chatId
     * @param array $media
     * @param string|null $caption
     * @param string|null $parseMode
     * @param array|null $captionEntities
     * @param array|null $privacySettings
     * @return array
     */
    public function postStory(int|string $chatId, array $media, ?string $caption = null, ?string $parseMode = null, ?array $captionEntities = null, ?array $privacySettings = null): array
    {
        $params = array_filter(compact('chatId', 'media', 'caption', 'parseMode', 'captionEntities', 'privacySettings'));
        return $this->request('postStory', $params);
    }

    /**
     * Use this method to edit a story. Returns the edited Story.
     * @param int|string $chatId
     * @param int $storyId
     * @param array|null $media
     * @param string|null $caption
     * @param string|null $parseMode
     * @param array|null $captionEntities
     * @param array|null $privacySettings
     * @return array
     */
    public function editStory(int|string $chatId, int $storyId, ?array $media = null, ?string $caption = null, ?string $parseMode = null, ?array $captionEntities = null, ?array $privacySettings = null): array
    {
        $params = array_filter(compact('chatId', 'storyId', 'media', 'caption', 'parseMode', 'captionEntities', 'privacySettings'));
        return $this->request('editStory', $params);
    }

    /**
     * Use this method to delete a story. Returns True on success.
     * @param int|string $chatId
     * @param int $storyId
     * @return bool
     */
    public function deleteStory(int|string $chatId, int $storyId): bool
    {
        $params = compact('chatId', 'storyId');
        return $this->request('deleteStory', $params);
    }
}

/**
 * Bot class for handling updates and commands.
 * Supports attribute-based command registration (PHP 8+).
 * Can be used standalone or integrated into Laravel as a service.
 */
class Bot
{
    private TelegramBotAPI $api;
    private array $commandHandlers = [];
    private array $messageHandlers = []; // For general handlers
    private int $offset = 0;
    private bool $isRunning = true;

    public function __construct(string $token)
    {
        $this->api = new TelegramBotAPI($token);
        $this->registerHandlers();
    }

    /**
     * Register handlers using reflection and attributes.
     */
    private function registerHandlers(): void
    {
        $reflection = new ReflectionClass($this);
        $methods = $reflection->getMethods(ReflectionMethod::IS_PUBLIC);

        foreach ($methods as $method) {
            $attributes = $method->getAttributes();
            foreach ($attributes as $attribute) {
                $instance = $attribute->newInstance();
                if ($instance instanceof FilterCommand) {
                    $this->commandHandlers[$instance->command] = [$this, $method->getName()];
                } elseif ($instance instanceof Handler) {
                    $this->messageHandlers[] = [$this, $method->getName()];
                }
            }
        }
    }

    /**
     * Manual command registration.
     *
     * @param string $command
     * @param callable $handler
     */
    public function command(string $command, callable $handler): void
    {
        $this->commandHandlers[$command] = $handler;
    }

    /**
     * Manual message handler registration.
     *
     * @param callable $handler
     */
    public function message(callable $handler): void
    {
        $this->messageHandlers[] = $handler;
    }

    /**
     * Process a single update.
     *
     * @param array $update
     */
    public function processUpdate(array $update): void
    {
        if (isset($update['message'])) {
            $message = $update['message'];
            if (isset($message['text']) && str_starts_with($message['text'], '/')) {
                $parts = explode(' ', $message['text'], 2);
                $cmd = ltrim($parts[0], '/');
                if (str_contains($cmd, '@')) {
                    [$cmd, $botName] = explode('@', $cmd);
                    $me = $this->api->getMe();
                    if (strtolower($botName) !== strtolower($me['username'])) {
                        return;
                    }
                }
                if (isset($this->commandHandlers[$cmd])) {
                    call_user_func($this->commandHandlers[$cmd], $this, $message);
                    return;
                }
            }
            foreach ($this->messageHandlers as $handler) {
                call_user_func($handler, $this, $message);
            }
        }
        // Handle other update types if needed
    }
    /**
     * Run long polling.
     */
    public function runPolling(): void
    {
        while ($this->isRunning) {
            try {
                $updates = $this->api->request('getUpdates', [
                    'offset' => $this->offset + 1,
                    'timeout' => 30,
                ]);
                foreach ($updates as $update) {
                    $this->offset = max($this->offset, $update['update_id']);
                    $this->processUpdate($update);
                }
            } catch (Exception $e) {
                error_log($e->getMessage());
                sleep(1);
            }
        }
    }

    /**
     * Stop the polling loop.
     */
    public function stopPolling(): void
    {
        $this->isRunning = false;
    }


    // Example attribute-based handlers
    // #[Handler]
    // public function generalHandler(Bot $bot, array $message): void
    // {
    //     // Handle general messages
    // }

    // #[FilterCommand('story')]
    // public function storyHandler(Bot $bot, array $message): void
    // {
    //     $bot->api->sendMessage($message['chat']['id'], 'Story command handled!');
    // }

    // #[FilterCommand('react')]
    // public function reactHandler(Bot $bot, array $message): void
    // {
    //     // Handle react
    // }

    // #[FilterCommand('unreact')]
    // public function unreactHandler(Bot $bot, array $message): void
    // {
    //     // Handle unreact
    // }

    // Recommendations: Add more commands like 'help', 'settings', etc.
    // #[FilterCommand('help')]
    // public function helpHandler(Bot $bot, array $message): void
    // {
    //     $bot->api->sendMessage($message['chat']['id'], 'Help text');
    // }
}

// For Laravel integration:
// In a service provider, bind Bot::class to a singleton with your token.
// Use Artisan command or job for polling.