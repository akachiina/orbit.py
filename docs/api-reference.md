# API Reference

Complete reference for the `orbit` package. All methods are async unless noted otherwise.

## Client

Create a client with `Client(private_key=None, *, base_url=DEFAULT_BASE_URL)`. If no private key is given, one is generated automatically.

### Login and registration

| Method | Description |
|---|---|
| `login(orbit_token) -> User` | Login with an existing Orbit JWT. Fetches the profile and dispatches `on_login`. |
| `login_email(email, password) -> User` | Firebase email/password login. Kept as a reference. Registration without Google requires facial verification in the app. |
| `register_email(email, password, name) -> User` | Create a Firebase account and log in. Kept as a reference. Same facial verification limitation. |
| `login_google() -> User` | Google OAuth browser flow. Raises `NotImplementedError`, the redirect URI is not registered in Google Cloud. |
| `login_with_firebase(firebase_token, *, uid, name, email, photo_url="", provider="google.com", birthdate=None) -> User` | Register the Ed25519 public key, exchange a Firebase ID token for an Orbit JWT, and fetch the profile. |

### Lifecycle

| Method | Description |
|---|---|
| `start(*, url=None, reconnect=True, reconnect_delay=5.0)` | Connect the WebSocket and dispatch events until the connection closes. Requires a prior login. |
| `stop()` | Close the WebSocket and drop the reference. |
| `close()` | Close the WebSocket and the HTTP session. |
| `user` (property) | Currently logged in user, or `None`. |
| `from_private_key_bytes(data, *, base_url=DEFAULT_BASE_URL) -> Client` | Classmethod. Build a client from 32 raw Ed25519 key bytes. |

The client also works as an async context manager. `__aexit__` calls `close()`.

### Helpers

| Function | Description |
|---|---|
| `generate_keypair() -> (Ed25519PrivateKey, str)` | Generate a keypair. Returns the private key and the base64 public key. |
| `private_key_to_bytes(key) -> bytes` | Serialize a private key to 32 raw bytes for saving to disk. |
| `private_key_from_bytes(data) -> Ed25519PrivateKey` | Load a private key from 32 raw bytes. |

## Resources

The client exposes one attribute per resource: `client.notifications`, `client.posts`, `client.users`, `client.chat`, `client.search`, `client.communities`, `client.shorts`, `client.media`, `client.status`, `client.store`, `client.testimonials`, `client.cinema`, `client.pets`, `client.games`, `client.dimensions`, `client.admin`, `client.calls`, `client.match`, `client.keys`, `client.sessions`, `client.config`, `client.auth`.

### notifications

| Method | Description |
|---|---|
| `fetch(limit=100, page=1, filter="all") -> list[Notification]` | Fetch notifications. Filter: `all`, `social`, `mentions`, `reactions`. |
| `mark_read(ids) -> None` | Mark specific notifications as read. |
| `mark_all_read() -> None` | Mark every unread notification as read. |
| `get_settings() -> dict` | Fetch notification settings. |
| `update_settings(settings) -> None` | Update notification settings. |
| `clear_all() -> None` | Clear all notifications. |

### posts

| Method | Description |
|---|---|
| `fetch_global(limit=50, offset=0) -> list[Post]` | Global post feed. |
| `get(post_id) -> Post` | Get a single post by ID. |
| `create(caption, *, visibility="public", image_url=None, community_id=None) -> Post` | Create a post. |
| `delete(post_id) -> None` | Delete a post. |
| `repost(post_id, caption="") -> Post` | Repost a post. |
| `bookmark(post_id) -> None` | Bookmark a post. |
| `edit(post_id, *, content="", caption="") -> None` | Edit a post. |
| `pin(post_id) -> None` | Pin a post to the profile. |
| `toggle_favorite(post_id) -> None` | Toggle favorite state. |
| `get_favorites() -> list[Post]` | Favorite posts. |
| `report(post_id, reason, description="") -> None` | Report a post. |
| `get_user_posts(user_id) -> list[Post]` | Posts by a user. |
| `get_feed(page=1) -> dict` | Main feed, returns raw data with pagination. |
| `create_poll(content, options, *, expires_at=None) -> Post` | Create a post with a poll. |
| `vote_poll(poll_id, option_id) -> None` | Vote on a poll. |
| `get_poll_voters(poll_id) -> list` | Poll voters. |
| `create_comment(post_id, content, *, parent_id=None) -> Comment` | Comment on a post, or reply with `parent_id`. |
| `get_comments(post_id) -> list[Comment]` | Comments on a post. |
| `edit_comment(comment_id, content) -> None` | Edit a comment. |
| `delete_comment(comment_id) -> None` | Delete a comment. |
| `pin_comment(comment_id) -> None` | Pin a comment. |
| `add_reaction(entity_id, reaction_type, entity_type="post") -> None` | Add a reaction. Accepts a `ReactionType` member or plain string (`"love"`). |
| `remove_reaction(entity_id, entity_type="post") -> None` | Remove your reaction. |
| `toggle_reaction(entity_id, reaction_type, entity_type="post") -> None` | Toggle a reaction. |
| `get_reactions(entity_id, entity_type="post") -> list[Reaction]` | List reactions. |

### users

Aggregator resource with sub-resources: `client.users.profile`, `client.users.friends`, `client.users.moderation`, `client.users.reputation`, `client.users.account`, `client.users.customization`, `client.users.visits`.

#### profile

| Method | Description |
|---|---|
| `get_me() -> User` | Current user's profile. |
| `get(uid) -> User` | User by UID, query param variant. |
| `get_by_path(uid) -> User` | User by UID, path param variant. |
| `update(**fields) -> None` | Update profile fields (name, bio, photo_url, gender, ...). |
| `search(query) -> list[User]` | Free text user search. |
| `search_by_username(username) -> User` | Exact username lookup. |
| `check_username(username) -> bool` | Username availability. |
| `get_all() -> list[User]` | All non anonymous users. |

#### friends

| Method | Description |
|---|---|
| `get_friends() -> list[User]` | Own friend list. |
| `get_user_friends(user_id) -> list[User]` | Another user's friends. |
| `add_friend(user_id) -> None` | Send a friend request. |
| `remove_friend(user_id) -> None` | Remove a friend. |
| `get_requests() -> list` | Pending friend requests. |
| `accept_request(user_id) -> None` | Accept a friend request. |

#### moderation

| Method | Description |
|---|---|
| `block(user_id) -> None` | Block a user. |
| `unblock(user_id) -> None` | Unblock a user. |
| `get_blocked() -> list[User]` | Blocked users. |
| `report(user_id, reason, description="") -> None` | Report a user. |

#### reputation

| Method | Description |
|---|---|
| `vote(user_id, reputation_type) -> None` | Vote on a profile. Types: `cool`, `fan`, `trusty`, `sexy`. |
| `get_voters(reputation_type="cool") -> list` | Who voted for a type on your profile. |

#### account

| Method | Description |
|---|---|
| `deactivate(reason) -> None` | Deactivate the account. |
| `deactivate_with_reason(reason) -> None` | Deactivate with a closure reason. |
| `reactivate() -> None` | Reactivate the account. |
| `delete_me() -> None` | Permanently delete the account. |
| `delete_with_reason(reason) -> None` | Delete with a closure reason. |
| `export_data() -> None` | Request an LGPD/GDPR data export. |

#### customization

| Method | Description |
|---|---|
| `upload_avatar(file_path) -> dict` | Upload a profile photo. |
| `upload_cover(file_path) -> dict` | Upload a cover photo. |
| `set_frame(frame_id) -> None` | Set a profile frame. |
| `equip_badge(badge_id) -> None` | Equip a badge. Empty string removes it. |
| `set_status(status) -> None` | Set the online status string. |
| `get_music() -> dict` | Profile music. |
| `register_fcm_token(fcm_token) -> None` | Register a push notification token. |
| `sync_premium() -> None` | Sync premium subscription. |
| `update_global_expiration() -> None` | Sync the global account expiration timestamp. |
| `verify_age_token() -> None` | Verify the age token with the server. |

#### visits

| Method | Description |
|---|---|
| `get_visitors() -> list` | Profile visitors. |
| `register(visited_user_id) -> None` | Register a profile visit. |
| `clear() -> None` | Clear visit history. |

### chat

| Method | Description |
|---|---|
| `get_conversations() -> list[Conversation]` | Conversation list. |
| `get_public() -> list` | Public/DM conversations. |
| `get_archived() -> list` | Archived conversations. |
| `get_pinned(conversation_id) -> list` | Pinned messages in a conversation. |
| `get_group_members(conversation_id) -> list` | Group members. |
| `get_active_call(conversation_id) -> dict` | Active call in a conversation. |
| `create_group(name, members) -> dict` | Create a group conversation. |
| `join_group(conversation_id) -> None` | Join a group. |
| `leave_group(conversation_id) -> None` | Leave a group. |
| `add_members(conversation_id, members) -> None` | Add members to a group. |
| `remove_member(conversation_id, user_id) -> None` | Remove a member. |
| `update_group(conversation_id, name="", photo="") -> None` | Update group info. |
| `set_member_role(conversation_id, user_id, role) -> None` | Set a member role. |
| `mute(conversation_id)` / `unmute(conversation_id)` | Mute and unmute a conversation. |
| `pin(conversation_id)` / `unpin(conversation_id)` | Pin and unpin a conversation. |
| `archive(conversation_id)` / `unarchive(conversation_id)` | Archive and unarchive a conversation. |
| `delete_conversation(conversation_id) -> None` | Delete a conversation. |
| `pin_message(conversation_id, message_id) -> None` | Pin a message. |
| `unpin_message(conversation_id, message_id) -> None` | Unpin a pinned message (message id required by the server). |
| `get_messages(conversation_id) -> list[Message]` | Full messages with rich data. |
| `get_lightweight_messages(conversation_id, limit=50) -> list` | Lightweight messages. |
| `get_starred(conversation_id) -> list[Message]` | Starred messages. |
| `send(conversation_id, content, *, message_type="text", reply_to_message_id=None) -> dict` | Send a message. |
| `edit(message_id, content) -> None` | Edit a message. |
| `delete_message(message_id) -> None` | Delete a message. |
| `react(message_id, emoji) -> None` | React to a message. |
| `star(message_id)` / `unstar(message_id)` | Star and unstar a message. |
| `typing(conversation_id) -> None` | Send a typing indicator. |
| `mark_read(conversation_id) -> None` | Mark a conversation as read. |
| `mark_unread(conversation_id, message_id) -> None` | Mark a conversation as unread. |
| `get_secret() -> dict` | E2E encryption secret for chats. |
| `update_expiration(conversation_id, expires_at) -> None` | Set a self destruct timer. |
| `update_screenshot_prohibition(conversation_id, enabled) -> None` | Block screenshots. |
| `generate_invite_link(conversation_id) -> dict` | Invite link. |
| `join_by_invite_link(link) -> dict` | Join with an invite link. |
| `get_invite_preview(link) -> dict` | Invite preview. |
| `respond_to_invite(conversation_id, accept) -> None` | Accept or reject an invite. |
| `reveal_match(conversation_id) -> None` | Reveal a match in a dating chat. |
| `mark_view_once_opened(message_id) -> None` | Mark a view once message as opened. |
| `update_transcription(message_id, transcription) -> None` | Set an audio transcription. |

### search

| Method | Description |
|---|---|
| `query(search_query) -> dict` | General search across users and posts. |
| `user(username) -> User` | Search a user by username. |
| `trending_hashtags() -> list` | Trending hashtags. |
| `music(query) -> list` | Music search via iTunes. |
| `get_global_forum_topics(page=1) -> dict` | Global forum topics. |

### communities

| Method | Description |
|---|---|
| `fetch(filter="mine") -> list[Community]` | List communities. Filter: `mine`, `all`. |
| `get(community_id) -> Community` | Single community. |
| `create(name, **kwargs) -> Community` | Create a community. |
| `join(community_id)` / `leave(community_id)` | Join and leave a community. |
| `read(community_id) -> None` | Mark a community as read. |
| `get_feed(community_id, *, page=1) -> list[CommunityPost]` | Community feed. |
| `get_forum_topics(community_id, *, page=1) -> dict` | Forum topics with pagination. |
| `get_polls(community_id) -> list` | Community polls. |
| `get_events(community_id) -> list` | Community events. |
| `get_members(community_id) -> list` | Community members. |
| `get_channels(community_id) -> list` | Community channels. |
| `vote_channel(channel_id, option_id) -> None` | Vote on a channel poll. |
| `get_channel_poll_voters(channel_id, poll_id) -> list` | Channel poll voters. |
| `get_posts(community_id) -> list` | Community posts. |
| `get_post_comments(post_id) -> list` | Comments on a community post. |
| `report_post(post_id, reason) -> None` | Report a community post. |
| `report(community_id, reason) -> None` | Report a community. |
| `get_global_forum_topics(page=1) -> dict` | Global forum topics. |

### shorts

Short videos, called Vaps in the app.

| Method | Description |
|---|---|
| `get_feed(limit=20, offset=0) -> list[Short]` | Shorts feed. |
| `get_user(user_id) -> list[Short]` | Shorts by a user. |
| `get(short_id) -> Short` | Single short. |
| `create(file_path, caption="") -> dict` | Upload and create a short. |
| `like(short_id)` / `unlike(short_id)` | Like and unlike a short. |
| `favorite(short_id) -> None` | Favorite a short. |
| `view(short_id) -> None` | Register a view. |
| `get_comments(short_id) -> list` | Short comments. |
| `add_comment(short_id, content) -> None` | Comment on a short. |
| `delete_comment(comment_id) -> None` | Delete a short comment. |
| `get_favorites(limit=20, offset=0) -> list[Short]` | Favorite shorts. |
| `get_user_likes(user_id) -> list[Short]` | Shorts liked by a user. |
| `get_user_stats(user_id) -> dict` | User shorts stats. |
| `delete(short_id) -> None` | Delete a short. |
| `report(short_id, reason) -> None` | Report a short. |
| `start_live() -> dict` | Start a live stream. |
| `end_live() -> dict` | End a live stream. |
| `get_active_lives() -> list` | Active live streams. |
| `join_live(live_id) -> dict` | Join a live stream. |
| `report_live(live_id, reason) -> None` | Report a live stream. |

### media

A single method maps to the matching `/upload/{type}` endpoint via `UploadType`.

| Method | Description |
|---|---|
| `upload(file_path, media_type=UploadType.IMAGE)` | Upload a media file. `media_type` accepts an `UploadType` member or a string (`image`, `video`, `audio`, `short`, `frame`, `document`, `community-image`, `cinema-cover`, `wiki-image`). Returns `{"publicUrl": "..."}` on success. |

Avatar/cover uploads live on `client.users.customization` (`/users/avatar`, `/users/cover`).

### status

Stories.

| Method | Description |
|---|---|
| `list(refresh=True) -> list[Status]` | Status list. |
| `create(content="", *, media_type, media_url) -> dict` | Create a status. Media is required by the server; `media_type` is one of `image`, `video`, `audio`. |
| `delete(status_id) -> None` | Delete a status. |
| `mark_viewed(status_id) -> None` | Mark a status as viewed. |
| `get_viewers(status_id) -> list` | Status viewers. |
| `toggle_reaction(status_id, reaction_type="like") -> None` | React to a status (sent as `reactionType`). |
| `get_replies(comment_id) -> list` | Replies to a status comment. |
| `get_reactions(status_id) -> list` | Status reactions. |
| `add_comment(status_id, content) -> None` | Comment on a status (sent as `commentText`). |
| `delete_comment(comment_id) -> None` | Delete a status comment. |
| `get_comments(status_id) -> list` | Status comments. |
| `report(status_id, reason) -> None` | Report a status. |

### store

| Method | Description |
|---|---|
| `get_items() -> list[StoreItem]` | Store items. |
| `get_categories() -> list` | Store categories. |
| `get_inventory() -> list[StoreItem]` | Owned items. |
| `buy(item_id) -> dict` | Buy an item. |
| `gift(item_id, user_id) -> dict` | Gift an item. |
| `buy_collection(collection_id) -> dict` | Buy a collection. |
| `buy_comets() -> dict` | Buy Comets (in app currency). |
| `gift_iap(item_id, user_id) -> dict` | Gift an in app purchase. |

### testimonials

| Method | Description |
|---|---|
| `create(recipient_username, message) -> dict` | Write a testimonial for a user (resolved by username). |
| `delete(testimonial_id) -> None` | Delete a testimonial. |
| `get_for_user(user_id) -> list[Testimonial]` | Testimonials for a user. |
| `get_received() -> list[Testimonial]` | Testimonials you received. |
| `get_sent() -> list[Testimonial]` | Testimonials you sent. |
| `get_pending() -> list[Testimonial]` | Pending approvals. |
| `approve(testimonial_id) -> None` | Approve a testimonial. |
| `reject(testimonial_id) -> None` | Reject a testimonial. |
| `search_users(query) -> list` | Find users to write for. |

### cinema

Shared watch rooms.

| Method | Description |
|---|---|
| `list() -> list` | Cinema rooms. |
| `get(cinema_id) -> dict` | Single room. |
| `create(name, description="") -> dict` | Create a room. |
| `update(cinema_id, name="", description="") -> None` | Update a room. |
| `delete(cinema_id) -> None` | Delete a room. |
| `join(cinema_id)` / `leave(cinema_id)` | Join and leave a room. |
| `get_admins(cinema_id) -> list` | Room admins. |
| `add_admin(cinema_id, user_id)` / `remove_admin(cinema_id, user_id)` | Manage admins. |
| `report(cinema_id, reason) -> None` | Report a room. |

### pets

| Method | Description |
|---|---|
| `list() -> list[Pet]` | Your pets. |
| `get(pet_id) -> Pet` | Single pet. |
| `create(name, species) -> Pet` | Create a pet. `species` is one of `terrina`, `luninha`, `martinho`, `jupito`, `saturnito`, `solzinho`. |
| `update(pet_id, name) -> None` | Rename a pet. |
| `delete(pet_id) -> None` | Delete a pet. |
| `interact(pet_id, action) -> dict` | Interact with a pet. |
| `buy_accessory(pet_id, accessory_id, price) -> dict` | Buy a pet accessory. |
| `invite(pet_id, user_id) -> None` | Invite a caregiver. |
| `get_invites() -> list` | Caregiver invites. |
| `respond_invite(invite_id, accept) -> None` | Accept or reject a caregiver invite. |
| `remove_caregiver(pet_id, user_id) -> None` | Remove a caregiver. |

### games

| Method | Description |
|---|---|
| `list() -> list` | Available games. |
| `get_ranking() -> dict` | Game ranking. |
| `submit_score(game_id, score) -> dict` | Submit a score. |
| `get_missions() -> list` | Missions. |
| `claim_mission(mission_id) -> dict` | Claim a mission reward. |

### dimensions

Collaborative spaces.

| Method | Description |
|---|---|
| `list() -> list[Dimension]` | Dimensions. |
| `list_paginated(offset=0) -> list[Dimension]` | Paginated dimensions. |
| `create(**kwargs) -> dict` | Create a dimension. |
| `report(dimension_id, reason) -> None` | Report a dimension. |

### admin

Requires admin permissions. The server checks roles per request.

| Method | Description |
|---|---|
| `get_config()` / `get_dashboard_stats()` / `get_recent_activity()` / `get_audit_logs()` | Dashboard data. |
| `list_admins()` / `list_roles()` / `set_role(user_id, role)` | Admin and role management. |
| `list_users(page=1)` / `search_users(query)` / `get_user(user_id)` | User lookup. |
| `update_user(user_id, **fields)` / `delete_user(user_id)` | User management. |
| `adjust_balance(user_id, amount)` / `give_item(user_id, item_id)` / `remove_item(user_id, item_id)` | Economy. |
| `list_reports(status="pending")` / `get_report_content(report_id)` | Reports. |
| `action_report(report_id, action)` / `update_report_status(report_id, status)` / `analyze_report_ai(report_id)` | Report handling. |
| `get_moderation_keywords()` / `issue_warning(user_id, reason)` | Moderation. |
| `list_bugs()` / `resolve_bug(bug_id)` | Bug reports. |
| `list_closure_reasons(page=1)` / `get_ban_stats()` / `get_interaction_stats(days=30)` / `get_weekly_signups()` / `list_subscriptions(page=1)` | Stats. |
| `list_announcements()` / `create_announcement(**kwargs)` | Announcements. |
| `get_redeem_info()` / `process_redeem(**kwargs)` | Redeem codes. |
| `revoke_session(session_id)` / `revoke_user_sessions(user_id)` | Sessions. |
| `create_store_item(**kwargs)` / `update_store_item(item_id, **fields)` / `delete_store_item(item_id)` / `set_global_discount(percentage)` | Store management. |

### calls

Voice and video calls.

| Method | Description |
|---|---|
| `create_session(conversation_id) -> dict` | Create a call session. |
| `get_active(conversation_id) -> dict` | Active call in a conversation. |
| `renegotiate(session_id) -> dict` | Renegotiate a session. |
| `add_track(session_id, track) -> dict` | Add a track to a session. |
| `close_track(session_id, track_id) -> dict` | Close a track. |
| `notify(conversation_id, user_id) -> None` | Notify a user about a call. |

### match

Matchmaking and dating.

| Method | Description |
|---|---|
| `enter_queue() -> dict` | Enter the matchmaking queue. |
| `leave_queue() -> dict` | Leave the matchmaking queue. |

### keys

E2E encryption keys.

| Method | Description |
|---|---|
| `get() -> dict` | Your E2E key. |
| `upload(public_key, encrypted_private_key, iv) -> dict` | Upload your E2E key bundle. |
| `restore() -> dict` | Restore keys. |
| `get_bulk(user_ids) -> dict` | Keys for a list of users. |
| `upload_pair(public_key, encrypted_private_key, iv="") -> dict` | Upload a key pair (private key must be encrypted client-side). |

### sessions

| Method | Description |
|---|---|
| `get_all() -> list` | Active sessions. |
| `revoke(session_id) -> None` | Revoke a session. |
| `revoke_all_other() -> None` | Revoke every other session. |

### config

| Method | Description |
|---|---|
| `get_app_config() -> dict` | App config, maintenance mode, forced update. |
| `get_sticker_packs() -> list` | Sticker packs. |
| `get_latest_announcements() -> list` | Latest announcements. |
| `get_feed(page=1) -> dict` | Config feed. |
| `get_ad_status() -> dict` | Ad availability. |
| `claim_ad_reward() -> dict` | Claim an ad reward. |
| `report_bug(description) -> None` | Report a bug. |
| `get_moderation_keywords() -> dict` | Platform moderation keyword blocklist (user level). |

### auth

| Method | Description |
|---|---|
| `logout() -> None` | End the current session. |
| `set_pin(pin) -> None` | Set an account PIN. |
| `verify_pin(pin) -> None` | Verify an account PIN. |
| `generate_custom_token() -> dict` | Generate a custom auth token. |

## Models

All models are dataclasses with a `from_data(data)` classmethod.

| Model | Key attributes |
|---|---|
| `User` | `uid`, `username`, `name`, `email`, `photo_url`, `bio`, `gender`, `birthdate`, `is_premium`, `is_verified`, `is_banned`, `role`, `friend_count`, `posts_count`, `balance_comets`, `online_status`, `cover_url`, `rating_fan`, `rating_trusty`, `rating_cool`, `rating_sexy`, `equipped_frame`, `equipped_badge`, `profile_music`, `is_deactivated`, `created_at` |
| `Post` | `id`, `user_id`, `author`, `username`, `avatar`, `caption`, `created_at`, `visibility`, `is_poll`, `community_id`, `comments_count`, `reactions_count`, `shares_count`, `image`, `images`, `audio_url`, `video_url`, `reposted_post_id` |
| `Comment` | `id`, `post_id`, `user_id`, `content`, `parent_id`, `created_at`, `author_name`, `author_username`, `author_avatar`, `reply_count`, `reaction_count`, `gif_url`, `audio_url`, `is_pinned`, `my_reaction` |
| `Notification` | `id`, `receiver_id`, `sender_id`, `type`, `message`, `entity_id`, `community_id`, `community_name`, `is_read`, `is_reply`, `created_at`, `sender_name`, `sender_avatar_url` |
| `Community` | `id`, `name`, `description`, `image_url`, `background_url`, `members`, `views`, `active_polls`, `events`, `user_role`, `is_member`, `has_channels`, `chat_unread_count` |
| `Short` | `id`, `user_id`, `username`, `author_name`, `video_url`, `thumbnail_url`, `caption`, `likes_count`, `comments_count`, `views_count`, `created_at` |
| `Message` | `id`, `conversation_id`, `text`, `message_type`, `sender_id`, `timestamp`, `is_edited`, `expires_at`, `reply_to_message_id`, `is_starred`, `reactions`, `image_url`, `audio_url`, `gif_url`, `document_url`, `video_url`, `transcription`, `forwarded_post_id` |
| `Reaction` | `type`, `created_at`, `uid`, `name`, `username`, `avatar`, `frame` |
| `ForumTopic` | `id`, `title`, `created_at`, `last_reply_at`, `post_count`, `author_name`, `last_reply_user_name`, `is_author` |
| `Conversation` | `id`, `name`, `type`, `photo_url`, `last_message`, `last_message_at`, `last_message_sender_id`, `unread_count`, `member_count`, `is_pinned`, `is_muted` |
| `CommunityPost` | `id`, `content`, `created_at`, `likes_count`, `comments_count`, `user_id`, `user_name`, `photo_url`, `media_url`, `media_type`, `is_liked`, `is_author`, `is_poll`, `poll_question`, `poll_options` |
| `Status` | `id`, `user_id`, `username`, `content`, `media_url`, `media_type`, `created_at`, `views_count`, `reactions_count`, `comments_count`, `is_viewed` |
| `StoreItem` | `id`, `name`, `description`, `price`, `category`, `image_url`, `type`, `is_limited` |
| `Pet` | `id`, `name`, `type`, `owner_id`, `level`, `happiness`, `image_url` |
| `Testimonial` | `id`, `content`, `author_id`, `author_name`, `author_avatar`, `target_id`, `created_at`, `is_approved` |
| `Dimension` | `id`, `name`, `description`, `owner_id`, `member_count`, `created_at` |

## Enums

| Enum | Values |
|---|---|
| `ReactionType` | `LOVE`, `LIKE`, `HAHA`, `WOW`, `SAD`, `ANGRY`, `NEUTRAL` |
| `NotificationType` | `FRIEND_POSTED_POST`, `FRIEND_POSTED_MOMENT`, `POST_REACTION`, `POST_COMMENT`, `COMMENT_REACTION`, `COMMENT_REPLY`, `FRIEND_REQUEST`, `FRIEND_ACCEPTED`, `MENTION`, `TESTIMONIAL`, `REPOST`, `PROFILE_VISIT`, `SHORT_REACTION`, `SHORT_COMMENT`, `CHANNEL_MESSAGE`, `COMMUNITY_POST` |
| `PostVisibility` | `PUBLIC`, `PRIVATE`, `FRIENDS`, `FOLLOWERS` |
| `OnlineStatus` | `ONLINE`, `OFFLINE`, `AWAY`, `DO_NOT_DISTURB` |
| `Gender` | `MAN`, `WOMAN`, `OTHER` |
| `NotificationFilter` | `ALL`, `SOCIAL`, `MENTIONS`, `REACTIONS` |
| `ReputationType` | `COOL`, `FAN`, `TRUSTY`, `SEXY` |
| `StatusMediaType` | `TEXT`, `IMAGE`, `VIDEO` |
| `UploadType` | `IMAGE`, `VIDEO`, `AUDIO`, `SHORT`, `FRAME`, `DOCUMENT`, `COMMUNITY_IMAGE`, `CINEMA_COVER`, `WIKI_IMAGE` |
| `MessageAction` | `SEND`, `DELETE`, `EDIT`, `REPLY` |

## Exceptions

| Exception | When |
|---|---|
| `OrbitException` | Base exception for all errors. |
| `HTTPException` | API returned a non success status. Has `status` and `message` attributes. |
| `Unauthorized` | HTTP 401, invalid or missing token. |
| `Forbidden` | HTTP 403, insufficient permissions. |
| `NotFound` | HTTP 404, resource not found. |
| `RateLimited` | HTTP 429, rate limit exceeded after max retries. |
| `AuthError` | Firebase or Google authentication failed. Has `code` and `message` attributes. |
