import nextcord
import os
import a2s
import asyncio
from nextcord.ext import tasks
from dotenv import load_dotenv

load_dotenv()

TOKEN = os.getenv("DISCORD_TOKEN")
IP = os.getenv("SERVER_IP")
PORT = int(os.getenv("SERVER_PORT"))
MAX_PLAYERS = os.getenv("MAX_PLAYERS")

class NovaBot(nextcord.Client):
    def __init__(self):
        super().__init__()
        self.toggle = True

    async def on_ready(self):
        print(f"Bot prêt !")
        print(f"Serveur: {IP}:{PORT} | Max Joueurs: {MAX_PLAYERS}")
        self.update_status.start()

    @tasks.loop(seconds=3)
    async def update_status(self):
        try:
            info = await asyncio.to_thread(a2s.info, (IP, PORT), timeout=3.0)
            
            if self.toggle:
                status = f"{info.player_count}/{MAX_PLAYERS} Joueurs"
            else:
                ping_ms = round(info.ping * 1000)
                status = f"Ping: {ping_ms}ms"

            await self.change_presence(
                activity=nextcord.Activity(
                    type=nextcord.ActivityType.watching, 
                    name=status
                )
            )
            
            self.toggle = not self.toggle

        except Exception as e:
            print(f"Erreur de lecture: {e}")
            await self.change_presence(
                activity=nextcord.Activity(
                    type=nextcord.ActivityType.watching, 
                    name="Serveur en maintenance"
                )
            )

    @update_status.before_loop
    async def before_update(self):
        await self.wait_until_ready()

if __name__ == "__main__":
    bot = NovaBot()
    bot.run(TOKEN)