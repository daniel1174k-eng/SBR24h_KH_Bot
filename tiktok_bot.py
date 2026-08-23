# ============ HIDE TOKEN FROM LOGS (MUST BE FIRST) ============
import logging
logging.getLogger("httpx").setLevel(logging.WARNING)

# ============ IMPORTS ============
import os
import asyncio
import threading
import requests
from flask import Flask
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes, CallbackQueryHandler

# ============ LOGGING ============
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)
logger = logging.getLogger(__name__)

# ============ ENVIRONMENT VARIABLES ============
TELEGRAM_TOKEN = os.getenv('TELEGRAM_BOT_TOKEN')
HUGGINGFACE_API_KEY = os.getenv('HUGGINGFACE_API_KEY')

if not TELEGRAM_TOKEN:
    raise ValueError("❌ No TELEGRAM_BOT_TOKEN set!")
if not HUGGINGFACE_API_KEY:
    raise ValueError("❌ No HUGGINGFACE_API_KEY set!")

# ============ HUGGING FACE API ============
API_URL = "https://api-inference.huggingface.co/models/mistralai/Mistral-7B-Instruct-v0.1"
hf_headers = {
    "Authorization": f"Bearer {HUGGINGFACE_API_KEY}",
    "Content-Type": "application/json"
}

def call_huggingface_api(prompt):
    try:
        payload = {
            "inputs": prompt,
            "parameters": {
                "max_new_tokens": 600,
                "temperature": 0.85,
                "top_p": 0.95,
                "do_sample": True,
                "return_full_text": False
            }
        }
        response = requests.post(API_URL, headers=hf_headers, json=payload, timeout=30)
        if response.status_code == 200:
            result = response.json()
            if isinstance(result, list) and len(result) > 0:
                return result[0].get('generated_text', 'No response')
            return str(result)
        else:
            return f"API Error {response.status_code}: {response.text}"
    except requests.exceptions.Timeout:
        return "⏰ The request took too long. Please try again."
    except Exception as e:
        return f"❌ Error: {str(e)}"

def parse_usernames(text):
    lines = text.strip().split('\n')
    usernames = []
    for line in lines:
        line = line.strip()
        if not line:
            continue
        if line and line[0].isdigit():
            parts = line.split('.', 1)
            if len(parts) > 1:
                name_part = parts[1].strip()
                if ' - ' in name_part:
                    name, reasoning = name_part.split(' - ', 1)
                    usernames.append({'name': name.strip(), 'reasoning': reasoning.strip()})
                elif ':' in name_part:
                    name, reasoning = name_part.split(':', 1)
                    usernames.append({'name': name.strip(), 'reasoning': reasoning.strip()})
                else:
                    usernames.append({'name': name_part, 'reasoning': ''})
    if not usernames:
        for line in lines:
            if line and not line.startswith('Here are') and not line.startswith('```'):
                clean_line = line.lstrip('•-* ').strip()
                if clean_line and len(clean_line) > 3:
                    usernames.append({'name': clean_line, 'reasoning': ''})
    return usernames if usernames else [{'name': text[:150] + '...', 'reasoning': 'Generated usernames'}]

# ============ FLASK - KEEPS RENDER ALIVE ============
flask_app = Flask(__name__)

@flask_app.route('/')
def health_check():
    return "🎬 TikTok Username Bot is running!", 200

# ============ COMMANDS ============

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    welcome_message = (
        f"🎬 <b>Welcome to TikTok Username Generator Bot!</b>\n\n"
        f"Hi {user.first_name}! I'll help you find the PERFECT TikTok username!\n\n"
        "✨ <b>How to use me:</b>\n"
        "Simply describe your content niche and I'll generate 10 creative username ideas!\n\n"
        "📝 <b>Examples:</b>\n"
        "• Gaming content creator focusing on FPS games\n"
        "• Fashion influencer sharing outfit ideas\n"
        "• Food reviewer trying street food\n"
        "• Fitness coach sharing workout routines\n\n"
        "📊 <b>Commands:</b>\n"
        "/start - Show this message\n"
        "/help - Get help and tips\n"
        "/niches - See popular content niches\n"
        "/about - Learn more about this bot\n\n"
        "<b>Ready to find your perfect username?</b> Describe your content! 🚀"
    )
    await update.message.reply_text(welcome_message, parse_mode='HTML')

async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    help_text = (
        "🆘 <b>How to get the best TikTok usernames:</b>\n\n"
        "1. Describe your content niche\n"
        "2. Get 10 creative username ideas\n"
        "3. Mix and match elements!\n\n"
        "📝 <b>Good descriptions:</b>\n"
        "• Travel vlogger exploring hidden gems\n"
        "• Tech reviewer testing the latest gadgets\n"
        "• Comedy skit creator making relatable content\n\n"
        "🎯 <b>Username tips:</b>\n"
        "• Use your niche keywords\n"
        "• Keep it short and memorable\n"
        "• Check if the username is available!\n\n"
        "Send /niches to see popular content categories!"
    )
    await update.message.reply_text(help_text, parse_mode='HTML')

async def niches_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    niches_text = (
        "🔥 <b>Popular TikTok Content Niches:</b>\n\n"
        "1. Gaming - FPS, RPG, Mobile, Strategy\n"
        "2. Fashion - Outfit ideas, Styling, Hauls\n"
        "3. Food - Reviews, Cooking, Street food\n"
        "4. Fitness - Workouts, Nutrition, Yoga\n"
        "5. Travel - Vlogs, Hidden gems, Adventures\n"
        "6. Tech - Reviews, Tutorials, Gadgets, AI\n"
        "7. Comedy - Skits, Pranks, Relatable content\n"
        "8. Music - Covers, Originals, Beatmaking\n"
        "9. Education - Study tips, History, Science\n"
        "10. Lifestyle - Daily vlogs, Productivity\n"
        "11. Beauty - Makeup, Skincare, Hair\n"
        "12. Pets - Cute animals, Training, Funny moments\n\n"
        "Pick your niche and describe your content to me!"
    )
    await update.message.reply_text(niches_text, parse_mode='HTML')

async def about_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    about_text = (
        "🤖 <b>About This Bot</b>\n\n"
async def about_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    about_text = (
        "🤖 <b>About This Bot</b>\n\n"
        "Uses AI to generate creative TikTok usernames based on your content niche.\n\n"
