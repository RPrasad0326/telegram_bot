import re
import os
from openpyxl import Workbook, load_workbook
from telegram import Update
from telegram.ext import ApplicationBuilder, CommandHandler, MessageHandler, ConversationHandler, ContextTypes, filters

TOKEN = "8591183190:AAHiitn9fJdC-hCGSsAbfCoInG4Qg6jKZrk"

# Add multiple admins here
ADMIN_IDS = [1326951188]

FILE = "data.xlsx"

NAME, DOB, PAN, FATHER, MOTHER, MOBILE, EMAIL, COLLEGE, BRANCH = range(9)

if not os.path.exists(FILE):
    wb = Workbook()
    ws = wb.active
    ws.append(["Name","DOB","PAN","Father","Mother","Mobile","Email","College","Branch","TelegramID"])
    wb.save(FILE)

def is_admin(user_id):
    return user_id in ADMIN_IDS

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if is_admin(update.effective_user.id):
        await update.message.reply_text("Admin Mode.\nFill form or use /search name")
    else:
        await update.message.reply_text("Welcome! Enter Full Name:")
    return NAME

async def name(update: Update, context: ContextTypes.DEFAULT_TYPE):
    context.user_data["name"] = update.message.text
    await update.message.reply_text("Enter DOB (DD-MM-YYYY):")
    return DOB

async def dob(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not re.match(r"\d{2}-\d{2}-\d{4}$", update.message.text):
        await update.message.reply_text("Invalid DOB format!")
        return DOB
    context.user_data["dob"] = update.message.text
    await update.message.reply_text("Enter PAN:")
    return PAN

async def pan(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = update.message.text.upper()
    if not re.match(r"[A-Z]{5}[0-9]{4}[A-Z]$", text):
        await update.message.reply_text("Invalid PAN!")
        return PAN
    context.user_data["pan"] = text
    await update.message.reply_text("Enter Father Name:")
    return FATHER

async def father(update: Update, context: ContextTypes.DEFAULT_TYPE):
    context.user_data["father"] = update.message.text
    await update.message.reply_text("Enter Mother Name:")
    return MOTHER

async def mother(update: Update, context: ContextTypes.DEFAULT_TYPE):
    context.user_data["mother"] = update.message.text
    await update.message.reply_text("Enter Mobile:")
    return MOBILE

async def mobile(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not re.match(r"^[6-9]\d{9}$", update.message.text):
        await update.message.reply_text("Invalid Mobile!")
        return MOBILE
    context.user_data["mobile"] = update.message.text
    await update.message.reply_text("Enter Email:")
    return EMAIL

async def email(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not re.match(r"[^@]+@[^@]+\.[^@]+", update.message.text):
        await update.message.reply_text("Invalid Email!")
        return EMAIL
    context.user_data["email"] = update.message.text
    await update.message.reply_text("Enter College:")
    return COLLEGE

async def college(update: Update, context: ContextTypes.DEFAULT_TYPE):
    context.user_data["college"] = update.message.text
    await update.message.reply_text("Enter Branch:")
    return BRANCH

async def branch(update: Update, context: ContextTypes.DEFAULT_TYPE):
    context.user_data["branch"] = update.message.text

    wb = load_workbook(FILE)
    ws = wb.active

    ws.append([
        context.user_data["name"],
        context.user_data["dob"],
        context.user_data["pan"],
        context.user_data["father"],
        context.user_data["mother"],
        context.user_data["mobile"],
        context.user_data["email"],
        context.user_data["college"],
        context.user_data["branch"],
        update.effective_user.id
    ])

    wb.save(FILE)

    await update.message.reply_text("Data Saved Successfully ✅")
    return ConversationHandler.END

async def search(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not is_admin(update.effective_user.id):
        await update.message.reply_text("Admins only.")
        return

    keyword = " ".join(context.args).lower()

    wb = load_workbook(FILE)
    ws = wb.active

    results = []
    for row in ws.iter_rows(values_only=True):
        if row[0] and keyword in row[0].lower():
            results.append(row)

    if not results:
        await update.message.reply_text("No record found.")
        return

    msg = "\n\n".join(f"Name:{r[0]}\nMobile:{r[5]}\nEmail:{r[6]}" for r in results)
    await update.message.reply_text(msg)

app = ApplicationBuilder().token(TOKEN).build()

conv = ConversationHandler(
    entry_points=[CommandHandler("start", start)],
    states={
        NAME:[MessageHandler(filters.TEXT, name)],
        DOB:[MessageHandler(filters.TEXT, dob)],
        PAN:[MessageHandler(filters.TEXT, pan)],
        FATHER:[MessageHandler(filters.TEXT, father)],
        MOTHER:[MessageHandler(filters.TEXT, mother)],
        MOBILE:[MessageHandler(filters.TEXT, mobile)],
        EMAIL:[MessageHandler(filters.TEXT, email)],
        COLLEGE:[MessageHandler(filters.TEXT, college)],
        BRANCH:[MessageHandler(filters.TEXT, branch)],
    },
    fallbacks=[]
)

app.add_handler(conv)
app.add_handler(CommandHandler("search", search))

app.run_polling()
