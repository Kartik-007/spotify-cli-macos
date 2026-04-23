"""Token storage and refresh using OS keychain via keyring."""

import json
import time
from dataclasses import dataclass

import keyring

_SERVICE = "spotify-cli"
_KEY_TOKENS = "tokens"
_KEY_CLIENT_ID = "client_id"


@dataclass
class TokenSet:
    access_token: str
    refresh_token: str
    expires_at: float  # unix timestamp

    def is_expired(self) -> bool:
        return time.time() >= self.expires_at - 60  # 60s buffer


def save_tokens(access_token: str, refresh_token: str, expires_in: int) -> None:
    data = {
        "access_token": access_token,
        "refresh_token": refresh_token,
        "expires_at": time.time() + expires_in,
    }
    keyring.set_password(_SERVICE, _KEY_TOKENS, json.dumps(data))


def load_tokens() -> TokenSet | None:
    raw = keyring.get_password(_SERVICE, _KEY_TOKENS)
    if not raw:
        return None
    data = json.loads(raw)
    return TokenSet(**data)


def clear_tokens() -> None:
    try:
        keyring.delete_password(_SERVICE, _KEY_TOKENS)
    except keyring.errors.PasswordDeleteError:
        pass


def save_client_id(client_id: str) -> None:
    keyring.set_password(_SERVICE, _KEY_CLIENT_ID, client_id)


def load_client_id() -> str | None:
    return keyring.get_password(_SERVICE, _KEY_CLIENT_ID)


def clear_client_id() -> None:
    try:
        keyring.delete_password(_SERVICE, _KEY_CLIENT_ID)
    except keyring.errors.PasswordDeleteError:
        pass
