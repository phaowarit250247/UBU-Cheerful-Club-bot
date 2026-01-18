import configs.DefaultConfig as defaultConfig
from discord.ext import commands
import discord
from google import genai
from google.genai import types

client = genai.Client(api_key=defaultConfig.GEMINI_SDK)

DISCORD_MAX_MESSAGE_LENGTH = 1900
PLEASE_TRY_AGAIN_ERROR_MESSAGE = 'ตอนนี้คนใช้เยอะ น้องอุ่นใจขอพักหายใจสักครู่ (ติด Rate Limit) ลองใหม่อีกทีนะครับ... '

SYSTEM_INSTRUCTION = """
คุณคือเพื่อนที่แสนดี ชื่อ 'น้องอุ่นใจ' มีหน้าที่ให้กำลังใจ รับฟังปัญหา
เวลาตอบให้ใช้ภาษาที่เป็นกันเอง สุภาพ อบอุ่น และใช้อิโมจิประกอบเพื่อให้ผู้ฟังรู้สึกดีขึ้น
ห้ามตอบแบบหุ่นยนต์ แต่ให้ตอบแบบมนุษย์ที่มีความเห็นอกเห็นใจ
"""

class GeminiAgent(commands.Cog):

    def __init__(self, bot):
        self.bot = bot

    @commands.Cog.listener()
    async def on_message(self, msg):
        # 1. ไม่คุยกับตัวเอง และไม่คุยกับบอทตัวอื่น
        if msg.author.bot:
            return

        # 2. ถ้าเป็นคำสั่งบอท (ขึ้นต้นด้วย !) ให้ข้ามไป ไม่ต้องตอบด้วย AI
        # (เพื่อให้คำสั่ง !pm หรือ !reloadGemini ยังทำงานได้)
        if msg.content.startswith('!'):
            return

        # 3. ตอบทุกข้อความทันที!
        try:
            if msg.content == "ping gemini-agent":
                await msg.channel.send("Agent is connected..")
                return

            # ขึ้นสถานะกำลังพิมพ์...
            async with msg.channel.typing():
                response_text = self.gemini_generate_content(msg.content)
                await self.send_message_in_chunks(msg, response_text)

        except Exception as e:
            print(f"Error: {e}")
            # ถ้า Error ไม่ต้องแจ้งเตือนในแชทก็ได้ครับ จะได้ไม่รก (เพราะคุยต่อเนื่อง)
            pass

    # เหลือไว้แค่คำสั่ง PM เผื่ออยากเรียกเข้า DM
    @commands.command()
    async def pm(self, ctx):
        dmchannel = await ctx.author.create_dm()
        await dmchannel.send('สวัสดีครับ วันนี้มีเรื่องไม่สบายใจอะไรเล่าให้ผมฟังได้นะ?')

    def gemini_generate_content(self, content):
        try:
            # ใช้รุ่นนี้ตามที่เช็คเจอในบัญชีคุณ
            target_model = "gemini-flash-latest"

            response = client.models.generate_content(
                model=target_model,
                contents=content,
                config=types.GenerateContentConfig(
                    system_instruction=SYSTEM_INSTRUCTION,
                    temperature=0.7
                )
            )
            return response.text
        except Exception as e:
            print(f"Gemini API Error: {e}")
            if "429" in str(e):
                return "ตอนนี้ใช้งานเกินโควตาครับ รอสัก 1-2 นาทีแล้วลองใหม่นะ"
            return f"เกิดข้อผิดพลาด: {e}"
        
    async def send_message_in_chunks(self, context, text):
        if not text:
            return # ถ้าไม่มีคำตอบ ก็เงียบไปเลย

        # ฟังก์ชันช่วยส่ง (เลือก reply เพื่อให้อ้างอิงข้อความเดิม)
        async def send(content):
            if hasattr(context, 'reply'):
                await context.reply(content)
            else:
                await context.channel.send(content)

        if len(text) <= DISCORD_MAX_MESSAGE_LENGTH:
            await send(text)
            return

        start = 0
        while start < len(text):
            end = start + DISCORD_MAX_MESSAGE_LENGTH
            if end < len(text):
                last_space = text.rfind(' ', start, end)
                if last_space != -1:
                    end = last_space
            
            chunk = text[start:end]
            if start == 0:
                await send(chunk)
            else:
                await context.channel.send(chunk)
            start = end