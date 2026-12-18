"""Async editable input with coordinated, acknowledged full-response output."""
import asyncio
from prompt_toolkit import PromptSession
from prompt_toolkit.application import run_in_terminal
from prompt_toolkit.application.current import set_app

class Terminal:
    def __init__(self,interactive):
        self.session=PromptSession() if interactive else None

    async def read(self):
        if self.session:return await self.session.prompt_async('Bạn: ')
        return await asyncio.to_thread(input,'\n> ')

    async def speak(self,text):
        def write():
            if self.session:
                output=self.session.app.output
                output.write('Mây: '+text+'\n');output.flush()
            else:print('Mây: '+text,flush=True)
        if self.session:
            with set_app(self.session.app):await run_in_terminal(write)
        else:write()
