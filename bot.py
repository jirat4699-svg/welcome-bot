# bot.py
import os
import discord
from discord.ext import commands
from flask import Flask
from threading import Thread

# --- 1. ระบบ Keep-Alive สำหรับโฮสต์บน Render ---
app = Flask('')

@app.route('/')
def home():
    return "Welcome & Goodbye Bot is Alive!"

def run_web():
    port = int(os.environ.get("PORT", 8080))
    app.run(host='0.0.0.0', port=port)

def keep_alive():
    t = Thread(target=run_web)
    t.start()

# --- 2. ตั้งค่า Discord Bot ---
intents = discord.Intents.default()
intents.message_content = True
intents.members = True  # เปิดสิทธิ์อ่านรายชื่อสมาชิกเข้า-ออก (สำคัญมาก)

bot = commands.Bot(command_prefix='?', intents=intents, help_command=None)

@bot.event
async def on_ready():
    print(f'✅ บอทต้อนรับออนไลน์แล้วในชื่อ: {bot.user}')
    await bot.change_presence(activity=discord.Game(name="ดูแลความเรียบร้อยในเซิร์ฟเวอร์"))

# --- 3. ระบบต้อนรับสมาชิกใหม่ (Welcome) ---
@bot.event
async def on_member_join(member):
    # กำหนดชื่อห้องที่จะให้ส่งข้อความต้อนรับ (เปลี่ยนเป็นชื่อห้องจริงในเซิร์ฟเวอร์ เช่น 'ต้อนรับ' หรือ 'general')
    welcome_channel_name = "ต้อนรับ" 
    
    channel = discord.utils.get(member.guild.text_channels, name=welcome_channel_name)
    if not channel:
        channel = member.guild.system_channel

    if channel:
        embed = discord.Embed(
            title="🎉 ยินดีต้อนรับสมาชิกใหม่!",
            description=(
                f"สวัสดีคุณ {member.mention} ยินดีต้อนรับสู่ **{member.guild.name}** ครับ!\n"
                f"ตอนนี้เรามีสมาชิกทั้งหมด **{member.guild.member_count}** คนแล้ว"
            ),
            color=discord.Color.green()
        )
        embed.set_thumbnail(url=member.display_avatar.url)
        embed.set_footer(text=f"ID: {member.id}")
        
        await channel.send(embed=embed)

# --- 4. ระบบบอกลาสมาชิก (Goodbye) ---
@bot.event
async def on_member_remove(member):
    # กำหนดชื่อห้องที่จะให้ส่งข้อความบอกลา
    goodbye_channel_name = "ลาก่อน" 
    
    channel = discord.utils.get(member.guild.text_channels, name=goodbye_channel_name)
    if not channel:
        channel = member.guild.system_channel

    if channel:
        embed = discord.Embed(
            title="👋 สมาชิกออกจากเซิร์ฟเวอร์",
            description=(
                f"คุณ **{member.name}** ได้ออกจากเซิร์ฟเวอร์ไปแล้ว\n"
                f"ไว้พบกันใหม่โอกาสหน้านะครับ! (เหลือสมาชิก {member.guild.member_count} คน)"
            ),
            color=discord.Color.red()
        )
        embed.set_thumbnail(url=member.display_avatar.url)
        
        await channel.send(embed=embed)

# --- 5. คำสั่งทดสอบสำหรับแอดมิน (?testwelcome / ?testbye) ---
@bot.command()
@commands.has_permissions(administrator=True)
async def testwelcome(ctx):
    await on_member_join(ctx.author)

@bot.command()
@commands.has_permissions(administrator=True)
async def testbye(ctx):
    await on_member_remove(ctx.author)

# --- 6. เริ่มต้นการทำงาน ---
if __name__ == "__main__":
    keep_alive()
    token = os.environ.get("DISCORD_TOKEN")
    if not token:
        print("❌ ERROR: ไม่พบค่า DISCORD_TOKEN ใน Environment Variables")
    else:
        bot.run(token)
      
