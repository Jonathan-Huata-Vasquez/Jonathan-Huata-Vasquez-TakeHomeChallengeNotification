import asyncio

import argon2

from app.user.application.commands.ports.password_hasher import PasswordHasher


class Argon2PasswordHasher(PasswordHasher):
    def __init__(self) -> None:
        self.ph: argon2.PasswordHasher = argon2.PasswordHasher()
        super().__init__()

    async def hash(self, password: str) -> str:
        hashed_password: str = await asyncio.to_thread(self.ph.hash, password)
        return hashed_password

    async def verify(self, password: str, password_hash: str) -> bool:
        try:
            await asyncio.to_thread(self.ph.verify, password_hash, password)
            return True
        except argon2.exceptions.VerifyMismatchError:
            return False
