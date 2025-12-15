import os
from telegram import Update, InlineKeyboardMarkup, InlineKeyboardButton
from telegram.ext import (
    ApplicationBuilder,
    CommandHandler,
    ContextTypes,
    ConversationHandler,
    MessageHandler,
    CallbackQueryHandler,
    filters
)

# Ton token Telegram (mettre ton vrai token ici ou via variable d'environnement)
BOT_TOKEN = os.getenv("BOT_TOKEN")

# États de la conversation
CHOOSING, RESULT = range(2)

# Tarifs en gemmes
ITEMS = {
    "skin_rare": 29,
    "skin_super_rare": 79,
    "skin_epique": 149,
    "skin_mythique": 199,
    "skin_legendaire": 299,
    "skin_hypercharge": 499,
    "emote_commune": 9,
    "emote_rare": 19,
    "emote_epique": 39,
    "emote_collector": 39,
    "icone": 19,
    "tags": 19
}

# Taux de conversion
GEMMES_TOTAL = 2000
DOLLARS = 39.99

def gemmes_to_dollars(gemmes):
    return round((gemmes * DOLLARS) / GEMMES_TOTAL, 2)

# START
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "Salut !\n"
        "Ce bot a été créé par Hani Issa.\n"
        "Je peux convertir tes gemmes en dollars.\n\n"
        "Tape le nombre de gemmes que tu veux convertir."
    )
    return CHOOSING

# RECEVOIR GEMMES
async def receive_gemmes(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = update.message.text
    if not text.isdigit():
        await update.message.reply_text("Merci d'envoyer un nombre valide.")
        return CHOOSING

    gemmes = int(text)
    dollars = gemmes_to_dollars(gemmes)
    context.user_data['last_result'] = f"{gemmes} gemmes = {dollars}$"

    keyboard = [
        [InlineKeyboardButton("Recommencer 🔄", callback_data='recommencer')],
        [InlineKeyboardButton("Partager le résultat 📤", callback_data='partager')]
    ]
    await update.message.reply_text(
        f"Résultat : {gemmes} gemmes = {dollars}$\n— Bot créé par Hani Issa",
        reply_markup=InlineKeyboardMarkup(keyboard)
    )
    return RESULT

# GÉRER LES BOUTONS
async def button(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    if query.data == 'recommencer':
        await query.edit_message_text("Tape le nombre de gemmes que tu veux convertir :")
        return CHOOSING
    elif query.data == 'partager':
        result = context.user_data.get('last_result', 'Aucun résultat à partager.')
        await query.edit_message_text(f"Partage ce message à tes amis :\n{result}")
        return RESULT

# ANNULER
async def cancel(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("Conversation terminée. À bientôt ! 👋")
    return ConversationHandler.END

# MAIN
def main():
    app = ApplicationBuilder().token(BOT_TOKEN).build()

    conv_handler = ConversationHandler(
        entry_points=[CommandHandler('start', start)],
        states={
            CHOOSING: [MessageHandler(filters.TEXT & ~filters.COMMAND, receive_gemmes)],
            RESULT: [CallbackQueryHandler(button)]
        },
        fallbacks=[CommandHandler('cancel', cancel)]
    )

    app.add_handler(conv_handler)

    print("Bot lance...")
    app.run_polling()

if __name__ == "__main__":
    main()
