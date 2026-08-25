<p align="center">
  <img src="docs/logo.png" alt="Orbit" width="120">
</p>

<h1 align="center">orbit.py</h1>

<p align="center">
  Unofficial async Python wrapper for the <a href="https://redeorbit.com">Orbit</a> social network
</p>

<p align="center">
  <a href="#"><img src="https://img.shields.io/badge/python-3.10+-blue.svg" alt="Python"></a>
  <a href="#"><img src="https://img.shields.io/badge/license-MIT-green.svg" alt="License"></a>
  <a href="#"><img src="https://img.shields.io/badge/status-alpha-orange.svg" alt="Status"></a>
</p>

## About

An unofficial async Python wrapper for the [Orbit](https://redeorbit.com) social network, built in the style of discord.py.

> [!CAUTION]
> This project is for **educational purposes only**. It is not affiliated with or endorsed by Hendevs. Using it may violate the app's Terms of Service. The author takes no responsibility for how you use it. Use at your own risk.

## Contents

- [About](#about)
- [Features](#features)
- [Installation](#installation)
- [Quick Start](#quick-start)
- [Getting the Token](#getting-the-token)
- [Usage Examples](#usage-examples)
  - [Account Registration](#account-registration)
  - [Creating a Post](#creating-a-post)
  - [Polls](#polls)
  - [Reading the Feed](#reading-the-feed)
  - [Comments and Reactions](#comments-and-reactions)
  - [Communities](#communities)
  - [Shorts (Vaps)](#shorts-vaps)
  - [Status (Stories)](#status-stories)
  - [Chats and Messages](#chats-and-messages)
  - [Media Upload](#media-upload)
  - [Friends and Profile](#friends-and-profile)
  - [Search](#search)
  - [Store, Pets, Testimonials](#store-pets-testimonials)
  - [Match](#match)
- [Event System](#event-system)
- [Authentication](#authentication)
- [API Reference](#api-reference)
- [How the Signing Was Discovered](#how-the-signing-was-discovered)
- [Requirements](#requirements)
- [License](#license)
- [Disclaimer](#disclaimer)

## Features

- **Async everything** - built on `aiohttp`, no blocking calls
- **Ed25519 request signing** - reimplementation of the signature the app uses, discovered through reverse engineering
- **22 resources, 270+ endpoints** - posts, chat, communities, shorts, store, admin, and more; every route verified against the live API
- **Real-time events** - WebSocket support with a discord.py style event system
- **Firebase Auth integration** - email/password registration and Firebase ID token login
- **16 typed models** - dataclasses with `from_data()` parsing

## Installation

```bash
pip install git+https://github.com/akachiina/orbit.py.git
```

Dependencies (`aiohttp` and `cryptography`) are installed automatically.

```python
import asyncio
from orbit import Client

client = Client()

@client.event
async def on_ready():
    print(f"Connected as {client.user.username}")

async def main():
    async with client:
        await client.login("your_orbit_jwt_token")
        await client.start()  # connects the WebSocket, blocks until closed

asyncio.run(main())
```

## Getting the Token

The quickest way to get a token is to grab one from the app itself:

1. Set up an Android emulator with root access on your PC
2. Install [HTTP Toolkit](https://httptoolkit.com/) to intercept HTTP traffic
3. Open the Orbit app in the emulator and log in
4. Find any API request and copy the value of the `Authorization: Bearer <token>` header

> [!CAUTION]
> Treat your token as a secret. Do not share it publicly.

## Usage Examples

### Account Registration

> [!NOTE]
> This flow does not work right now. Registering without a Google account requires facial verification in the app, so `register_email()` is kept in the wrapper as a reference only.

```python
import asyncio
from orbit import Client

async def main():
    async with Client() as client:
        user = await client.register_email("you@example.com", "password123", "Your Name")
        print(f"Logged in as {user.username}")

asyncio.run(main())
```

### Creating a Post

```python
post = await client.posts.create(
    "Hello from orbit.py!",
    visibility="public",
)
```

### Polls

```python
post = await client.posts.create_poll(
    "What is your favorite color?",
    ["Red", "Blue", "Green"],
)

await client.posts.vote_poll(post.id, option_id)
```

### Reading the Feed

```python
feed = await client.posts.fetch_global(limit=20)
for post in feed:
    print(f"{post.author}: {post.caption}")
```

### Comments and Reactions

```python
from orbit import ReactionType

comment = await client.posts.create_comment(post_id, "Nice post!")

reply = await client.posts.create_comment(post_id, "I agree!", parent_id=comment.id)

comments = await client.posts.get_comments(post_id)
for c in comments:
    print(f"{c.author_name}: {c.content}")

await client.posts.add_reaction(post_id, ReactionType.LOVE)
await client.posts.remove_reaction(post_id)
```

### Communities

```python
communities = await client.communities.fetch(filter="all")
community = await client.communities.get(community_id)

await client.communities.join(community_id)
feed = await client.communities.get_feed(community_id)

topics = await client.communities.get_forum_topics(community_id)
```

### Shorts (Vaps)

```python
shorts = await client.shorts.get_feed(limit=10)
for short in shorts:
    print(f"{short.author_name}: {short.caption}")

await client.shorts.like(short_id)

# upload a new short
short = await client.shorts.create("clip.mp4", caption="my first vap")
```

### Status (Stories)

The API rejects text-only statuses, media is always required:

```python
media = await client.media.upload("photo.jpg", media_type="image")
status = await client.status.create(
    "Good morning!",
    media_type="image",
    media_url=media["publicUrl"],
)

statuses = await client.status.list()
await client.status.mark_viewed(status_id)
await client.status.toggle_reaction(status_id)
```

### Chats and Messages

```python
conversations = await client.chat.get_conversations()
for conv in conversations:
    print(f"{conv.name}: {conv.last_message}")

await client.chat.send(conversation_id, "Hello!")
await client.chat.typing(conversation_id)

messages = await client.chat.get_messages(conversation_id)
for msg in messages:
    print(f"{msg.text}")
```

### Media Upload

```python
media = await client.media.upload("photo.jpg", media_type="image")
print(media["publicUrl"])  # CDN url used by posts, statuses, etc.
```

`media_type` accepts an `UploadType` member or a string (`image`,
`video`, `audio`, `short`, `frame`, `document`, `community-image`,
`cinema-cover`, `wiki-image`). The server validates file magic bytes,
so the extension must match the real content.

### Friends and Profile

```python
me = await client.users.profile.get_me()
print(f"{me.username} - {me.friend_count} friends")

friends = await client.users.friends.get_friends()
await client.users.friends.add_friend(user_id)

await client.users.moderation.block(user_id)
```

### Search

```python
results = await client.search.query("python")

users = await client.users.profile.search("python")
hashtags = await client.search.trending_hashtags()
```

### Store, Pets, Testimonials

```python
items = await client.store.get_items()
await client.store.buy(item_id)

pets = await client.pets.list()
await client.pets.create("Rex", "terrinha")  # species: terrinha, luninha,
                                             # martinho, jupito, saturnito,
                                             # solzinho

await client.testimonials.create("salada", "Great friend!")  # by username
```

### Match

```python
await client.match.enter_queue()
await client.match.leave_queue()
```

## Event System

The client dispatches events from the WebSocket and from the login flow. Three decorators are available:

- `@client.event` - one handler per event, registering again replaces it
- `@client.listen` - multiple handlers for the same event
- `@client.once` - handler fires once and is removed

```python
client = Client()

@client.event
async def on_ready():
    print("Connected!")

@client.listen("on_message")
async def handle_message(data):
    print(f"New message: {data}")

@client.once
async def on_login(user):
    print(f"Welcome, {user.username}!")
```

WebSocket payloads come as raw JSON dicts, so you access fields with `data["..."]`. The `on_login` event is the exception, it receives a `User` model.

| Event | Payload |
|---|---|
| `on_login` | `User` |
| `on_ready` | none |
| `on_close` | none |
| `on_error` | `dict` |
| `on_message` | `dict` |
| `on_notification` | `dict` |
| `on_typing` | `dict` |
| `on_presence` | `dict` |

## Authentication

The only login flow that requires no external steps is `login()`, which takes an Orbit JWT you captured from the app.

For the Firebase flows, this is how things stand:

- `register_email()` and `login_email()` are kept as a reference. Even ignoring the Firebase REST API key issues (`API_KEY_ANDROID_APP_BLOCKED`), registering without a Google account requires facial verification in the app, which this wrapper cannot do.
- `login_with_firebase()` works when you already have a Firebase ID token. It registers your Ed25519 public key, exchanges the token for an Orbit JWT, and fetches your profile. This is the same flow the app uses.
- `login_google()` raises `NotImplementedError`. The redirect URI is a placeholder that was never registered in the Google Cloud Console, so the browser flow cannot complete. The module `orbit.auth` has a `local_google_auth()` helper that runs the Firebase JS SDK in a local browser popup, if you want to experiment with it.

## API Reference

Full method tables for the client, all 22 resources, models, enums, and exceptions live in [docs/api-reference.md](docs/api-reference.md).

## How the Signing Was Discovered

The Orbit API signs every request with an `X-Signature` header. Two things were needed to reimplement it: the algorithm and what gets signed.

The signature is always 128 hex characters, which is 64 bytes. That ruled out HMAC-SHA256 and pointed to an elliptic curve signature. String extraction from the app's `libapp.so` (the app is Flutter, so the Dart logic compiles to native code) found the strings `ed25519`, `buildSignature`, and `user_private_key_`, which confirmed Ed25519 and where the key lives.

The signed payload was found by observation. Every request carries an `X-Timestamp` in milliseconds, and the signature changes whenever the timestamp changes. The working hypothesis was `Ed25519Sign(str(timestamp_ms), private_key)`, and comparing generated signatures against captured traffic confirmed it.

The full flow:

1. The app generates an Ed25519 keypair on first login
2. `POST /v1/auth/register` sends the base64 public key along with the Firebase profile
3. Every request sends `X-Timestamp`, `X-Signature`, `X-App-Secret` (a fixed 256-bit value from the APK), `X-Client-Type: android-app`, and `Authorization: Bearer <jwt>`
4. `POST /v1/auth/token` exchanges a Firebase ID token for a 30 day Orbit JWT

## Requirements

- Python 3.10+
- `aiohttp`
- `cryptography`

## License

MIT License.

## Disclaimer

This library is not officially affiliated with or endorsed by Hendevs. It is an independent project created for educational purposes only.
