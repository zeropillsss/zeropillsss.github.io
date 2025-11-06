import logging
from telegram import InlineKeyboardButton, InlineKeyboardMarkup, Update
from telegram.ext import Application, CommandHandler, CallbackQueryHandler, ContextTypes

# --- CONFIGURAZIONE ---
# ⚠️ SOSTITUISCI QUESTO CON IL TUO TOKEN REALE ⚠️
TOKEN = "8363597334:AAHj2toRC2htFxm7fmQV53LgIRMUjzrL9jE" 

# Configurazione del logging
logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s", level=logging.INFO
)
logger = logging.getLogger(__name__)

# URL delle immagini
# Sostituisci questi URL con le tue immagini (devono essere accessibili pubblicamente)
MAIN_IMAGE_URL = 'https://www.instagram.com/p/DQu1DFcDHJT/?igsh=MWp0c3pvem84YmtmdQ==' # Immagine del menu principale
INFO_IMAGE_URL = 'https://www.instagram.com/p/DQu1DFcDHJT/?igsh=MWp0c3pvem84YmtmdQ==' # Puoi usare la stessa immagine o cambiarla

# --- TESTI DEI MESSAGGI ---

# Testo del Menu Principale
TESTO_START = (
    "**BUONGIORNO,BENVENUTI NEL VETRINA**\n"
    "QUA TROVERAI TUTTO L'ELENCO DEI PRODOTTI DISPONIBILI\n"
    "EK Melts\n\n"
    "TUTTE LE SELEZIONI DISPONIBILI IN BASSO"
)

# Testo della schermata "Informations" (adattato dalla tua immagine)
TESTO_INFO = """
**HashWarrior**\n
Dry Premium 190/73      ASK 4 MORE INFO\n\n
IceCreamCake X GaryPayton\n\n\n

FrozenSift 160u/90u     ASK 4 MORE INFO\n\n

Forbidden Fruit X Garlic Cocktail\n
ForbiddenFruit X BluPrint\n
Honey Buns\n\n\n\n\n
**HASBULLA FARM**\n
Ovetti\n\n
FrozenSift Mid   160\n\n
RS#11


✅ **DONAZIONI PER LA VETRINA IN CONTANTI** 💵 
✅ **DONAZIONI PER LA VETRINA IN CRYPTOVALUTA** 
"""

# --- GESTORE DEL COMANDO /START (Menu Principale) ---
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Invia il messaggio di benvenuto con l'immagine e il menu inline."""
    
    # 1. Tastiera del Menu Principale
    keyboard = [
        [
            InlineKeyboardButton("FROZEN SIFT", callback_data='MENU_INFO'), # Cambiato il dato a MENU_INFO
            InlineKeyboardButton("HASHWORK", callback_data='CONTACT_CLICK')
        ],
        [
            InlineKeyboardButton("SOON", url='') 
        ]
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)

    # 2. Invio della FOTO
    if update.message:
        await update.message.reply_photo(
            photo=MAIN_IMAGE_URL, 
            caption=TESTO_START, 
            reply_markup=reply_markup,
            parse_mode='Markdown'
        )
    # Se il bot è richiamato da un 'Indietro', edita il messaggio invece di inviarne uno nuovo
    else:
        query = update.callback_query
        try:
            # Modifica l'immagine, la didascalia e la tastiera
            await query.edit_message_caption(
                caption=TESTO_START, 
                reply_markup=reply_markup, 
                parse_mode='Markdown'
            )
        except Exception as e:
            logger.info(f"Errore nella modifica del messaggio: {e}")

# --- GESTORE DELLA SCHERMATA INFORMAZIONI ---
async def show_info_menu(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Modifica il messaggio per mostrare il testo delle informazioni e il pulsante Indietro."""
    
    query = update.callback_query
    await query.answer()

    # Tastiera "Indietro"
    keyboard = [
        [InlineKeyboardButton("Retour", callback_data='MENU_START')] 
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)

    try:
        # Modifica l'immagine, la didascalia e la tastiera
        await query.edit_message_media(
            media=query.message.photo[-1].file_id if query.message.photo else INFO_IMAGE_URL, # Mantiene l'immagine se già presente, altrimenti usa l'URL
            caption=TESTO_INFO, 
            reply_markup=reply_markup, 
            parse_mode='Markdown'
        )
    except Exception as e:
        # Questo catch è necessario se l'immagine deve essere modificata o mantenuta.
        logger.info(f"Errore nella modifica della media, provo a modificare la caption: {e}")
        
        # Se c'è un errore nell'edit_media (es. l'immagine non cambia), prova a editare solo la didascalia
        await query.edit_message_caption(
            caption=TESTO_INFO, 
            reply_markup=reply_markup, 
            parse_mode='Markdown'
        )

# --- GESTORE DEL CLICK SUI PULSANTI INLINE ---
async def button_callback(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Gestisce la pressione dei pulsanti inline e indirizza le azioni."""
    
    query = update.callback_query
    data = query.data

    if data == 'MENU_INFO':
        # Vai alla schermata Informazioni
        await show_info_menu(update, context)
    elif data == 'MENU_START':
        # Torna al menu principale
        # Passiamo l'update alla funzione start() per farla comportare come "Indietro"
        await start(update, context) 
    elif data == 'CONTACT_CLICK':
        await query.answer("Azione Contatti Selezionata!")
        risposta = "📧 **Contatti**: Scrivici su Telegram a @username_supporto (esempio)."
        await query.edit_message_caption(caption=risposta, parse_mode='Markdown', reply_markup=query.message.reply_markup)
    else:
        await query.answer("Azione non riconosciuta.")
        
# --- FUNZIONE PRINCIPALE PER AVVIARE IL BOT ---
def main() -> None:
    """Avvia il bot."""
    application = Application.builder().token(TOKEN).build()

    # Collega il gestore di tutti i click sui pulsanti inline a 'button_callback'
    application.add_handler(CallbackQueryHandler(button_callback))
    
    # Collega il comando /start
    application.add_handler(CommandHandler("start", start))
    
    print("Bot avviato e in ascolto. Premi Ctrl+C per fermare.")
    application.run_polling(allowed_updates=Update.ALL_TYPES)


if __name__ == '__main__':
    main()
