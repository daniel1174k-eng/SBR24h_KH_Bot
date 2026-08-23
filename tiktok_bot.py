import os
import logging
import requests
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes, CallbackQueryHandler

# Enable logging
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)
logger = logging.getLogger(__name__)

# Get tokens from environment variables
TELEGRAM_TOKEN = os.getenv('TELEGRAM_BOT_TOKEN')
HUGGINGFACE_API_KEY = os.getenv('HUGGINGFACE_API_KEY')

# Hugging Face API setup
API_URL = "https://api-inference.huggingface.co/models/mistralai/Mistral-7B-Instruct-v0.1"
headers = {
    "Authorization": f"Bearer {HUGGINGFACE_API_KEY}",
    "Content-Type": "application/json"
}

def call_huggingface_api(prompt):
    """Call Hugging Face API to generate TikTok usernames"""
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

        logger.info("Calling Hugging Face API...")
        response = requests.post(API_URL, headers=headers, json=payload, timeout=30)

        if response.status_code == 200:
            result = response.json()
            if isinstance(result, list) and len(result) > 0:
                return result[0].get('generated_text', 'No response')
            return str(result)
        else:
            return f"API Error {response.status_code}: {response.text}"

    except requests.exceptions.Timeout:
        return "⏰ The request took too long. Please try again with a shorter description."
    except Exception as e:
        return f"❌ Error: {str(e)}"

def parse_usernames(text):
    """Parse the AI response into a list of usernames with reasoning"""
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

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Send a welcome message when /start is issued."""
    user = update.effective_user
    
    welcome_message = f"""
🎬 *Welcome to TikTok Username Generator Bot!*

Hi {user.first_name}! I'll help you find the PERFECT TikTok username for your content!

✨ *How to use me:*
Simply describe your content niche and I'll generate 10 creative TikTok username ideas!

📝 *Examples of content descriptions:*
• "Gaming content creator focusing on FPS games like Valorant and CS:GO"
• "Fashion influencer sharing outfit ideas and styling tips"
• "Food reviewer trying street food and restaurants"
• "Fitness coach sharing workout routines and nutrition tips"

💡 *Tips for great usernames:*
• Keep it short and memorable
• Use keywords from your niche
• Add personality
• Make it easy to spell

📊 *Commands:*
/start - Show this welcome message
/help - Get help and tips
/niches - See popular content niches
/about - Learn more about this bot

*Ready to find your perfect username?* Describe your content! 🚀
"""

    await update.message.reply_text(
        welcome_message,
        parse_mode='Markdown'
    )

async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Send a help message."""
    help_text = """
🆘 *How to get the best TikTok usernames:*

1️⃣ *Describe your content*
Tell me what kind of content you create.

2️⃣ *Get username ideas*
I'll generate 10 creative username options.

3️⃣ *Mix and match*
Combine elements from different suggestions!

📝 *Good content descriptions:*
• "Travel vlogger exploring hidden gems around the world"
• "Tech reviewer testing the latest gadgets and phones"
• "Comedy skit creator making relatable content"
• "Music artist sharing original songs and covers"

🎯 *Username tips:*
• Use your niche keywords
• Add numbers if needed (avoid obvious ones like 2024)
• Use underscores or dots sparingly
• Check if the username is available!

❗ *Need inspiration?* Send /niches to see popular content categories!
"""

    await update.message.reply_text(
        help_text,
        parse_mode='Markdown'
    )

async def niches_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Send popular content niches."""
    niches_text = """
🔥 *Popular TikTok Content Niches:*

1️⃣ *Gaming* - FPS, RPG, Mobile, Strategy, Speedrunning
2️⃣ *Fashion* - Outfit ideas, Styling, Thrift hauls, Designer
3️⃣ *Food* - Reviews, Cooking, Street food, Recipes, Mukbang
4️⃣ *Fitness* - Workouts, Nutrition, Transformation, Yoga
5️⃣ *Travel* - Vlogs, Hidden gems, Budget travel, Adventures
6️⃣ *Tech* - Reviews, Tutorials, Gadgets, AI, Programming
7️⃣ *Comedy* - Skits, Pranks, Relatable content, Impressions
8️⃣ *Music* - Covers, Originals, Beatmaking, Singing
9️⃣ *Education* - Study tips, History, Science, Language
🔟 *Lifestyle* - Daily vlogs, Productivity, Self-care
1️⃣1️⃣ *Beauty* - Makeup, Skincare, Hair, Tutorials
1️⃣2️⃣ *Pets* - Cute animals, Training, Funny moments

💡 *Pick your niche and describe your content to me!*
"""

    await update.message.reply_text(
        niches_text,
        parse_mode='Markdown'
    )

async def about_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Send about message."""
    about_text = """
🤖 *About This Bot*

This bot uses AI to generate creative TikTok usernames based on your content niche.

⚙️ *How it works:*
1. You describe your content
2. AI analyzes your description
3. Generates 10 unique username ideas
4. Each with explanation of why it works

🔧 *Technology:*
• Hugging Face AI models
• Mistral 7B for username generation
• Python Telegram Bot framework

💡 *Perfect for:*
• New content creators
• Rebranding existing channels
• Getting inspiration
• Finding available usernames

📱 *Share this bot!*
Forward to friends who need TikTok username ideas!

Made with ❤️ for content creators!
"""

    await update.message.reply_text(
        about_text,
        parse_mode='Markdown'
    )

async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle content description messages."""
    description = update.message.text.strip()

    if not HUGGINGFACE_API_KEY or HUGGINGFACE_API_KEY == 'hf_YOUR_TOKEN_HERE':
        await update.message.reply_text(
            "❌ *Bot not configured properly!*\n\nThe Hugging Face API key is missing.",
            parse_mode='Markdown'
        )
        return

    thinking_message = await update.message.reply_text(
        "🎯 *Generating creative TikTok usernames...*\n\n"
        "Analyzing your content niche and creating unique username ideas.\n"
        "This may take 10-20 seconds...\n\n"
        f"📝 *Your content:*\n_{description[:100]}{'...' if len(description) > 100 else ''}_",
        parse_mode='Markdown'
    )

    try:
        prompt = f"""<|system|>
You are a creative TikTok username generator. Generate unique, catchy, and memorable usernames for content creators.

<|user|>
Generate 10 creative TikTok usernames for a content creator with this niche: {description}

The usernames should be:
- Short and memorable (under 20 characters if possible)
- Easy to spell and pronounce
- Related to their content niche
- Creative and unique
- Available-style (not using obvious numbers like 2024 or 123)

Format your response as a numbered list (1-10). For each username, provide a brief explanation of why it works.

<|assistant|>
Here are 10 creative TikTok usernames for "{description}":

"""

        raw_response = call_huggingface_api(prompt)
        usernames_list = parse_usernames(raw_response)

        if usernames_list:
            response_text = "🔥 *Your TikTok Username Ideas:*\n\n"
            
            for idx, name_data in enumerate(usernames_list[:10], 1):
                name = name_data.get('name', 'Unknown')
                reasoning = name_data.get('reasoning', '')
                
                # Clean up the username (remove @ if present)
                clean_name = name.replace('@', '').strip()
                
                response_text += f"{idx}. *@{clean_name}*\n"
                if reasoning:
                    response_text += f"   💡 {reasoning}\n"
                response_text += "\n"
            
            response_text += "\n💡 *Pro Tips:*\n"
            response_text += "• Check if the username is available on TikTok!\n"
            response_text += "• Try variations if taken\n"
            response_text += "• Combine elements from different suggestions\n"
            response_text += "• Keep it short and memorable\n"
            
            keyboard = [
                [
                    InlineKeyboardButton("🔄 Try Again", callback_data="retry"),
                    InlineKeyboardButton("📝 Niches", callback_data="niches")
                ],
                [
                    InlineKeyboardButton("📊 Help", callback_data="help"),
                    InlineKeyboardButton("ℹ️ About", callback_data="about")
                ]
            ]
            reply_markup = InlineKeyboardMarkup(keyboard)
            
            await thinking_message.edit_text(
                response_text,
                parse_mode='Markdown',
                reply_markup=reply_markup
            )
        else:
            await thinking_message.edit_text(
                "❌ Sorry, I couldn't generate usernames. Please try:\n"
                "1. Using a more specific description\n"
                "2. Including your content niche\n"
                "3. Mentioning your target audience\n\n"
                f"Raw response: {raw_response[:200]}...",
                parse_mode='Markdown'
            )

    except Exception as e:
        logger.error(f"Error: {str(e)}")
        await thinking_message.edit_text(
            f"❌ *Oops! Something went wrong.*\n\n"
            f"Error: {str(e)}\n\n"
            "Please try again with a different description.",
            parse_mode='Markdown'
        )

async def button_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle button presses."""
    query = update.callback_query
    await query.answer()
    
    if query.data == "retry":
        await query.edit_message_text(
            "🔄 *Ready to try again!*\n\n"
            "Send me a new content description and I'll generate more username ideas!",
            parse_mode='Markdown'
        )
    
    elif query.data == "niches":
        niches_text = """
🔥 *Popular TikTok Content Niches:*

1️⃣ *Gaming* - FPS, RPG, Mobile, Strategy, Speedrunning
2️⃣ *Fashion* - Outfit ideas, Styling, Thrift hauls, Designer
3️⃣ *Food* - Reviews, Cooking, Street food, Recipes, Mukbang
4️⃣ *Fitness* - Workouts, Nutrition, Transformation, Yoga
5️⃣ *Travel* - Vlogs, Hidden gems, Budget travel, Adventures
6️⃣ *Tech* - Reviews, Tutorials, Gadgets, AI, Programming
7️⃣ *Comedy* - Skits, Pranks, Relatable content, Impressions
8️⃣ *Music* - Covers, Originals, Beatmaking, Singing
9️⃣ *Education* - Study tips, History, Science, Language
🔟 *Lifestyle* - Daily vlogs, Productivity, Self-care

💡 *Pick one and describe your content to me!*
"""
        await query.edit_message_text(
            niches_text,
            parse_mode='Markdown'
        )
    
    elif query.data == "help":
        help_text = """
🆘 *Quick Help:*

1. Describe your content niche
2. I'll generate 10 creative usernames
3. Check availability on TikTok!

📝 *Example description:*
"Gaming content creator focusing on Valorant and CS:GO"

🎯 *Tips for better usernames:*
• Be specific about your content
• Include your target audience
• Mention your unique style

Commands:
/start - Welcome
/help - This guide
/niches - Content ideas
/about - About the bot
"""
        await query.edit_message_text(
            help_text,
            parse_mode='Markdown'
        )
    
    elif query.data == "about":
        about_text = """
🤖 *TikTok Username Generator Bot*

Creates 10 creative TikTok usernames using AI!

✨ *Features:*
• Niche-based suggestions
• Each with reasoning
• Memorable and unique
• Completely free

🔧 *Powered by:* Hugging Face AI

💡 *Perfect for content creators!*

Ready to find your username? Describe your content!
"""
        await query.edit_message_text(
            about_text,
            parse_mode='Markdown'
        )

def main():
    """Start the bot."""
    try:
        application = Application.builder().token(TELEGRAM_TOKEN).build()
    except AttributeError:
        try:
            from telegram.ext import Updater
            updater = Updater(TELEGRAM_TOKEN)
            application = updater.application
        except Exception as e:
            print(f"Error creating application: {e}")
            application = Application.builder().token(TELEGRAM_TOKEN).build()

    application.add_handler(CommandHandler("start", start))
    application.add_handler(CommandHandler("help", help_command))
    application.add_handler(CommandHandler("niches", niches_command))
    application.add_handler(CommandHandler("about", about_command))
    application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))
    application.add_handler(CallbackQueryHandler(button_callback))

    print("🎬 TikTok Username Generator Bot is running!")
    print("📱 Find your bot on Telegram and send /start")
    application.run_polling()

if __name__ == '__main__':
    if not TELEGRAM_TOKEN:
        print("❌ ERROR: TELEGRAM_BOT_TOKEN not found in environment variables!")
        exit(1)
    if not HUGGINGFACE_API_KEY:
        print("❌ ERROR: HUGGINGFACE_API_KEY not found in environment variables!")
        exit(1)
    print("✅ All tokens found. Starting bot...")
    main()
