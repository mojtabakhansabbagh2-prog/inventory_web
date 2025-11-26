from flask import Flask, render_template, request, redirect, url_for, session
import json, os
from datetime import datetime

app = Flask(__name__)
app.secret_key = "change-this-secret"  # اگر خواستی جاشو عوض کن

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_FILE = os.path.join(BASE_DIR, "data.json")


def load_data():
    if os.path.exists(DATA_FILE):
        try:
            with open(DATA_FILE, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception:
            pass
    return {
        "users": {},
        "tickets": []
    }


def save_data(d):
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(d, f, ensure_ascii=False, indent=2)


data = load_data()

# یوزر ادمین
admin_username = "matkaster"
admin_password = "@K86143k86143"

admin_user = data["users"].get(admin_username)
if not admin_user or admin_user.get("password") != admin_password:
    shopping_list = []
    if admin_user and isinstance(admin_user.get("shopping_list"), list):
        shopping_list = admin_user["shopping_list"]
    data["users"][admin_username] = {
        "password": admin_password,
        "shopping_list": shopping_list
    }
    save_data(data)

# اطلاعات زبان‌ها (برای منوی بالا)
LANG_META = [
    {"code": "en", "flag": "🇬🇧", "native": "English", "english": "English", "dir": "ltr"},
    {"code": "fa", "flag": "🇮🇷", "native": "فارسی", "english": "Persian", "dir": "rtl"},
    {"code": "fr", "flag": "🇫🇷", "native": "Français", "english": "French", "dir": "ltr"},
    {"code": "es", "flag": "🇪🇸", "native": "Español", "english": "Spanish", "dir": "ltr"},
    {"code": "ar", "flag": "🇸🇦", "native": "العربية", "english": "Arabic", "dir": "rtl"},
    {"code": "hi", "flag": "🇮🇳", "native": "हिन्दी", "english": "Hindi", "dir": "ltr"},
    {"code": "tr", "flag": "🇹🇷", "native": "Türkçe", "english": "Turkish", "dir": "ltr"},
    {"code": "ru", "flag": "🇷🇺", "native": "Русский", "english": "Russian", "dir": "ltr"},
    {"code": "pt", "flag": "🇵🇹", "native": "Português", "english": "Portuguese", "dir": "ltr"},
]

# دیکشنری ترجمه‌ها
T = {
    "en": {
        "dir": "ltr",
        "app_title": "Smart Shopping List",
        "greeting": "Hello, {username}",
        "menu_home": "Shopping list",
        "menu_tickets": "Support tickets",
        "menu_account": "Account",
        "menu_contact": "Contact us",
        "menu_admin_tickets": "Admin: tickets",
        "logout": "Log out",

        "add_item_title": "Add item to your shopping list",
        "item_name_label": "Item name",
        "amount_label": "Amount",
        "add_button": "Add to list",
        "status_default": "No message.",
        "list_title": "My shopping list",
        "th_item": "Item",
        "th_amount": "Amount",
        "th_purchase": "Purchase",
        "purchase_button": "Mark as bought",
        "empty_list": "Your list is empty.",

        "login_title": "Log in",
        "login_header": "Log in",
        "username_label": "Username",
        "password_label": "Password",
        "login_button": "Log in",
        "no_account": "No account?",
        "register_here": "Register here",

        "register_title": "Register",
        "register_header": "Create a new account",
        "confirm_password_label": "Confirm password",
        "register_button": "Register",
        "have_account": "Already have an account?",
        "login_here": "Log in",

        "contact_title": "Contact us",
        "contact_text": "If you have any questions or suggestions about the app, send an email to this address.",
        "contact_email_label": "Support email",
        "back_to_home": "Back to shopping list",

        "account_title": "Account information",
        "account_info": "This page shows basic information about your account.",
        "account_username_label": "Username:",

        "tickets_title": "Support tickets",
        "tickets_intro": "You can send us a ticket about problems, suggestions or questions.",
        "tickets_list_title": "Your tickets",
        "ticket_subject_label": "Subject",
        "ticket_body_label": "Message",
        "ticket_submit_button": "Send ticket",
        "ticket_status_answered": "Answer",
        "ticket_status_open": "Waiting for answer",
        "no_tickets": "You don't have any tickets yet.",
        "ticket_from": "User",
        "ticket_reply_label": "Reply",
        "ticket_reply_button": "Save reply",
        "admin_tickets_title": "All users' tickets (admin)",
        "no_permission": "You do not have permission to view this page.",

        "tickets_filter_label": "Search:",
        "ticket_sort_label": "Sort by:",
        "tickets_sort_newest": "Newest first",
        "tickets_sort_oldest": "Oldest first",
        "ticket_date_label": "Created at",

        "msg_missing_name_or_amount": "Please enter item name and amount.",
        "msg_amount_positive": "Amount must be a positive number.",
        "msg_amount_integer": "Amount must be an integer.",
        "msg_item_added": "Item has been added to your list.",
        "msg_purchase_full": "Item fully purchased and removed from the list.",
        "msg_purchase_partial": "Purchased amount has been registered.",
        "msg_item_not_found": "This item was not found in your shopping list.",

        "login_error_invalid": "Incorrect username or password.",
        "register_error_missing": "Please enter username and password.",
        "register_error_mismatch": "Password and confirmation do not match.",
        "register_error_exists": "This username is already taken.",
    },

    "fa": {
        "dir": "rtl",
        "app_title": "لیست خرید هوشمند",
        "greeting": "سلام، {username}",
        "menu_home": "لیست خرید",
        "menu_tickets": "تیکت‌های پشتیبانی",
        "menu_account": "حساب کاربری",
        "menu_contact": "تماس با ما",
        "menu_admin_tickets": "مدیریت تیکت‌ها (مدیر)",
        "logout": "خروج از حساب",

        "add_item_title": "افزودن کالا به لیست خرید",
        "item_name_label": "نام کالا",
        "amount_label": "تعداد",
        "add_button": "افزودن به لیست خرید",
        "status_default": "پیامی برای نمایش وجود ندارد.",
        "list_title": "لیست خرید من",
        "th_item": "کالا",
        "th_amount": "تعداد",
        "th_purchase": "خرید",
        "purchase_button": "ثبت خرید",
        "empty_list": "لیست خرید شما خالی است.",

        "login_title": "ورود",
        "login_header": "ورود به حساب کاربری",
        "username_label": "نام کاربری",
        "password_label": "رمز عبور",
        "login_button": "ورود",
        "no_account": "حساب کاربری ندارید؟",
        "register_here": "ثبت‌نام کنید",

        "register_title": "ثبت‌نام",
        "register_header": "ساخت حساب کاربری جدید",
        "confirm_password_label": "تکرار رمز عبور",
        "register_button": "ثبت‌نام",
        "have_account": "از قبل حساب دارید؟",
        "login_here": "وارد شوید",

        "contact_title": "تماس با ما",
        "contact_text": "اگر پیشنهادی برای بهتر شدن برنامه دارید یا مشکلی دیدید، به این ایمیل پیام بدهید.",
        "contact_email_label": "ایمیل پشتیبانی",
        "back_to_home": "بازگشت به لیست خرید",

        "account_title": "اطلاعات حساب کاربری",
        "account_info": "در این صفحه اطلاعات کلی حساب کاربری شما نمایش داده می‌شود.",
        "account_username_label": "نام کاربری:",

        "tickets_title": "تیکت‌های پشتیبانی",
        "tickets_intro": "اگر مشکلی، پیشنهاد یا سوالی درباره‌ی برنامه دارید، اینجا برای ما تیکت بزنید.",
        "tickets_list_title": "تیکت‌های شما",
        "ticket_subject_label": "عنوان",
        "ticket_body_label": "متن پیام",
        "ticket_submit_button": "ارسال تیکت",
        "ticket_status_answered": "پاسخ",
        "ticket_status_open": "در انتظار پاسخ",
        "no_tickets": "هنوز هیچ تیکتی ثبت نکرده‌اید.",
        "ticket_from": "کاربر",
        "ticket_reply_label": "پاسخ",
        "ticket_reply_button": "ذخیره پاسخ",
        "admin_tickets_title": "تیکت‌های همه‌ی کاربران (مدیر)",
        "no_permission": "شما اجازه‌ی دسترسی به این صفحه را ندارید.",

        "tickets_filter_label": "جستجو:",
        "ticket_sort_label": "مرتب‌سازی:",
        "tickets_sort_newest": "جدیدترین اول",
        "tickets_sort_oldest": "قدیمی‌ترین اول",
        "ticket_date_label": "تاریخ ثبت",

        "msg_missing_name_or_amount": "نام کالا یا تعداد وارد نشده است.",
        "msg_amount_positive": "تعداد باید عدد مثبت باشد.",
        "msg_amount_integer": "تعداد باید عدد صحیح باشد.",
        "msg_item_added": "کالا به لیست خرید اضافه شد.",
        "msg_purchase_full": "کالا به طور کامل خریداری و از لیست حذف شد.",
        "msg_purchase_partial": "تعداد خریداری‌شده ثبت شد.",
        "msg_item_not_found": "این کالا در لیست خرید شما پیدا نشد.",

        "login_error_invalid": "نام کاربری یا رمز عبور اشتباه است.",
        "register_error_missing": "نام کاربری و رمز عبور را وارد کنید.",
        "register_error_mismatch": "رمز عبور و تکرار آن یکسان نیست.",
        "register_error_exists": "این نام کاربری قبلاً ثبت شده است.",
    },

    "fr": {
        "dir": "ltr",
        "app_title": "Liste de courses intelligente",
        "greeting": "Bonjour, {username}",
        "menu_home": "Liste de courses",
        "menu_tickets": "Tickets de support",
        "menu_account": "Compte",
        "menu_contact": "Contact",
        "menu_admin_tickets": "Admin : tickets",
        "logout": "Déconnexion",

        "add_item_title": "Ajouter un article à la liste",
        "item_name_label": "Nom de l’article",
        "amount_label": "Quantité",
        "add_button": "Ajouter à la liste",
        "status_default": "Aucun message.",
        "list_title": "Ma liste de courses",
        "th_item": "Article",
        "th_amount": "Quantité",
        "th_purchase": "Achat",
        "purchase_button": "Marquer comme acheté",
        "empty_list": "Votre liste est vide.",

        "login_title": "Connexion",
        "login_header": "Connexion",
        "username_label": "Nom d’utilisateur",
        "password_label": "Mot de passe",
        "login_button": "Connexion",
        "no_account": "Pas de compte ?",
        "register_here": "Créer un compte",

        "register_title": "Inscription",
        "register_header": "Créer un nouveau compte",
        "confirm_password_label": "Confirmer le mot de passe",
        "register_button": "S’inscrire",
        "have_account": "Vous avez déjà un compte ?",
        "login_here": "Se connecter",

        "contact_title": "Contact",
        "contact_text": "Pour toute question ou suggestion, envoyez un e-mail à cette adresse.",
        "contact_email_label": "E-mail du support",
        "back_to_home": "Retour à la liste",

        "account_title": "Informations du compte",
        "account_info": "Cette page affiche les informations de base de votre compte.",
        "account_username_label": "Nom d’utilisateur :",

        "tickets_title": "Tickets de support",
        "tickets_intro": "Vous pouvez envoyer un ticket pour vos problèmes, suggestions ou questions.",
        "tickets_list_title": "Vos tickets",
        "ticket_subject_label": "Sujet",
        "ticket_body_label": "Message",
        "ticket_submit_button": "Envoyer le ticket",
        "ticket_status_answered": "Réponse",
        "ticket_status_open": "En attente de réponse",
        "no_tickets": "Vous n’avez encore aucun ticket.",
        "ticket_from": "Utilisateur",
        "ticket_reply_label": "Réponse",
        "ticket_reply_button": "Enregistrer la réponse",
        "admin_tickets_title": "Tous les tickets (admin)",
        "no_permission": "Vous n’avez pas la permission d’accéder à cette page.",

        "tickets_filter_label": "Recherche :",
        "ticket_sort_label": "Trier par :",
        "tickets_sort_newest": "Plus récents d’abord",
        "tickets_sort_oldest": "Plus anciens d’abord",
        "ticket_date_label": "Date de création",

        "msg_missing_name_or_amount": "Veuillez saisir le nom et la quantité.",
        "msg_amount_positive": "La quantité doit être un nombre positif.",
        "msg_amount_integer": "La quantité doit être un entier.",
        "msg_item_added": "L’article a été ajouté à votre liste.",
        "msg_purchase_full": "Article acheté et supprimé de la liste.",
        "msg_purchase_partial": "Quantité achetée enregistrée.",
        "msg_item_not_found": "Cet article n’a pas été trouvé dans votre liste.",

        "login_error_invalid": "Nom d’utilisateur ou mot de passe incorrect.",
        "register_error_missing": "Veuillez saisir un nom d’utilisateur et un mot de passe.",
        "register_error_mismatch": "Le mot de passe et sa confirmation ne correspondent pas.",
        "register_error_exists": "Ce nom d’utilisateur est déjà utilisé.",
    },

    "es": {
        "dir": "ltr",
        "app_title": "Lista de compras inteligente",
        "greeting": "Hola, {username}",
        "menu_home": "Lista de compras",
        "menu_tickets": "Tickets de soporte",
        "menu_account": "Cuenta",
        "menu_contact": "Contacto",
        "menu_admin_tickets": "Admin: tickets",
        "logout": "Cerrar sesión",

        "add_item_title": "Agregar artículo a la lista",
        "item_name_label": "Nombre del artículo",
        "amount_label": "Cantidad",
        "add_button": "Agregar a la lista",
        "status_default": "Sin mensaje.",
        "list_title": "Mi lista de compras",
        "th_item": "Artículo",
        "th_amount": "Cantidad",
        "th_purchase": "Compra",
        "purchase_button": "Marcar como comprado",
        "empty_list": "Tu lista está vacía.",

        "login_title": "Iniciar sesión",
        "login_header": "Iniciar sesión",
        "username_label": "Usuario",
        "password_label": "Contraseña",
        "login_button": "Entrar",
        "no_account": "¿No tienes cuenta?",
        "register_here": "Regístrate aquí",

        "register_title": "Registro",
        "register_header": "Crear una cuenta nueva",
        "confirm_password_label": "Confirmar contraseña",
        "register_button": "Registrarse",
        "have_account": "¿Ya tienes cuenta?",
        "login_here": "Inicia sesión",

        "contact_title": "Contacto",
        "contact_text": "Si tienes preguntas o sugerencias, envía un correo a esta dirección.",
        "contact_email_label": "Correo de soporte",
        "back_to_home": "Volver a la lista",

        "account_title": "Información de la cuenta",
        "account_info": "Esta página muestra la información básica de tu cuenta.",
        "account_username_label": "Usuario:",

        "tickets_title": "Tickets de soporte",
        "tickets_intro": "Puedes enviarnos un ticket sobre problemas, sugerencias o preguntas.",
        "tickets_list_title": "Tus tickets",
        "ticket_subject_label": "Asunto",
        "ticket_body_label": "Mensaje",
        "ticket_submit_button": "Enviar ticket",
        "ticket_status_answered": "Respuesta",
        "ticket_status_open": "Esperando respuesta",
        "no_tickets": "Todavía no tienes tickets.",
        "ticket_from": "Usuario",
        "ticket_reply_label": "Respuesta",
        "ticket_reply_button": "Guardar respuesta",
        "admin_tickets_title": "Todos los tickets (admin)",
        "no_permission": "No tienes permiso para ver esta página.",

        "tickets_filter_label": "Buscar:",
        "ticket_sort_label": "Ordenar por:",
        "tickets_sort_newest": "Más nuevos primero",
        "tickets_sort_oldest": "Más antiguos primero",
        "ticket_date_label": "Fecha de creación",

        "msg_missing_name_or_amount": "Introduce nombre y cantidad.",
        "msg_amount_positive": "La cantidad debe ser un número positivo.",
        "msg_amount_integer": "La cantidad debe ser un número entero.",
        "msg_item_added": "El artículo se ha añadido a tu lista.",
        "msg_purchase_full": "Artículo comprado y eliminado de la lista.",
        "msg_purchase_partial": "Cantidad comprada registrada.",
        "msg_item_not_found": "Ese artículo no está en tu lista.",

        "login_error_invalid": "Usuario o contraseña incorrectos.",
        "register_error_missing": "Introduce usuario y contraseña.",
        "register_error_mismatch": "La contraseña y la confirmación no coinciden.",
        "register_error_exists": "Ese nombre de usuario ya existe.",
    },

    "ar": {
        "dir": "rtl",
        "app_title": "قائمة التسوق الذكية",
        "greeting": "مرحباً، {username}",
        "menu_home": "قائمة التسوق",
        "menu_tickets": "تذاكر الدعم",
        "menu_account": "الحساب",
        "menu_contact": "اتصل بنا",
        "menu_admin_tickets": "المدير: التذاكر",
        "logout": "تسجيل الخروج",

        "add_item_title": "إضافة عنصر إلى قائمة التسوق",
        "item_name_label": "اسم العنصر",
        "amount_label": "الكمية",
        "add_button": "إضافة إلى القائمة",
        "status_default": "لا توجد رسالة.",
        "list_title": "قائمة التسوق الخاصة بي",
        "th_item": "العنصر",
        "th_amount": "الكمية",
        "th_purchase": "الشراء",
        "purchase_button": "تسجيل الشراء",
        "empty_list": "قائمتك فارغة.",

        "login_title": "تسجيل الدخول",
        "login_header": "تسجيل الدخول",
        "username_label": "اسم المستخدم",
        "password_label": "كلمة المرور",
        "login_button": "دخول",
        "no_account": "ليس لديك حساب؟",
        "register_here": "سجّل هنا",

        "register_title": "إنشاء حساب",
        "register_header": "إنشاء حساب جديد",
        "confirm_password_label": "تأكيد كلمة المرور",
        "register_button": "تسجيل",
        "have_account": "هل لديك حساب؟",
        "login_here": "تسجيل الدخول",

        "contact_title": "اتصل بنا",
        "contact_text": "إذا كان لديك أي أسئلة أو اقتراحات، أرسل رسالة إلى هذا البريد.",
        "contact_email_label": "بريد الدعم",
        "back_to_home": "العودة إلى قائمة التسوق",

        "account_title": "معلومات الحساب",
        "account_info": "هذه الصفحة تعرض معلومات حسابك الأساسية.",
        "account_username_label": "اسم المستخدم:",

        "tickets_title": "تذاكر الدعم",
        "tickets_intro": "يمكنك إرسال تذكرة عن المشاكل أو الاقتراحات أو الأسئلة.",
        "tickets_list_title": "تذاكرك",
        "ticket_subject_label": "العنوان",
        "ticket_body_label": "الرسالة",
        "ticket_submit_button": "إرسال التذكرة",
        "ticket_status_answered": "الرد",
        "ticket_status_open": "بانتظار الرد",
        "no_tickets": "ليس لديك أي تذاكر بعد.",
        "ticket_from": "المستخدم",
        "ticket_reply_label": "الرد",
        "ticket_reply_button": "حفظ الرد",
        "admin_tickets_title": "كل التذاكر (المدير)",
        "no_permission": "ليست لديك صلاحية للوصول إلى هذه الصفحة.",

        "tickets_filter_label": "بحث:",
        "ticket_sort_label": "الترتيب حسب:",
        "tickets_sort_newest": "الأحدث أولاً",
        "tickets_sort_oldest": "الأقدم أولاً",
        "ticket_date_label": "تاريخ الإنشاء",

        "msg_missing_name_or_amount": "الرجاء إدخال الاسم والكمية.",
        "msg_amount_positive": "يجب أن تكون الكمية عدداً موجباً.",
        "msg_amount_integer": "يجب أن تكون الكمية عدداً صحيحاً.",
        "msg_item_added": "تمت إضافة العنصر إلى قائمتك.",
        "msg_purchase_full": "تم شراء العنصر وحذفه من القائمة.",
        "msg_purchase_partial": "تم تسجيل الكمية المشتراة.",
        "msg_item_not_found": "هذا العنصر غير موجود في قائمتك.",

        "login_error_invalid": "اسم المستخدم أو كلمة المرور غير صحيح.",
        "register_error_missing": "الرجاء إدخال اسم المستخدم وكلمة المرور.",
        "register_error_mismatch": "كلمة المرور وتأكيدها غير متطابقين.",
        "register_error_exists": "اسم المستخدم هذا مستخدم من قبل.",
    },

    "hi": {
        "dir": "ltr",
        "app_title": "स्मार्ट शॉपिंग सूची",
        "greeting": "नमस्ते, {username}",
        "menu_home": "शॉपिंग लिस्ट",
        "menu_tickets": "सपोर्ट टिकट",
        "menu_account": "अकाउंट",
        "menu_contact": "संपर्क करें",
        "menu_admin_tickets": "एडमिन: टिकट",
        "logout": "लॉग आउट",

        "add_item_title": "अपनी शॉपिंग लिस्ट में सामान जोड़ें",
        "item_name_label": "सामान का नाम",
        "amount_label": "मात्रा",
        "add_button": "सूची में जोड़ें",
        "status_default": "कोई संदेश नहीं।",
        "list_title": "मेरी शॉपिंग लिस्ट",
        "th_item": "सामान",
        "th_amount": "मात्रा",
        "th_purchase": "खरीद",
        "purchase_button": "खरीद दर्ज करें",
        "empty_list": "आपकी सूची खाली है।",

        "login_title": "लॉग इन",
        "login_header": "लॉग इन",
        "username_label": "यूज़रनेम",
        "password_label": "पासवर्ड",
        "login_button": "लॉग इन",
        "no_account": "अकाउंट नहीं है?",
        "register_here": "रजिस्टर करें",

        "register_title": "रजिस्ट्रेशन",
        "register_header": "नया अकाउंट बनाएं",
        "confirm_password_label": "पासवर्ड दोबारा",
        "register_button": "रजिस्टर",
        "have_account": "पहले से अकाउंट है?",
        "login_here": "यहाँ लॉग इन करें",

        "contact_title": "संपर्क करें",
        "contact_text": "अगर आपके पास कोई सवाल या सुझाव है तो इस ईमेल पर मैसेज भेजें।",
        "contact_email_label": "सपोर्ट ईमेल",
        "back_to_home": "शॉपिंग लिस्ट पर वापस जाएँ",

        "account_title": "अकाउंट जानकारी",
        "account_info": "यह पेज आपके अकाउंट की बेसिक जानकारी दिखाता है।",
        "account_username_label": "यूज़रनेम:",

        "tickets_title": "सपोर्ट टिकट",
        "tickets_intro": "आप यहाँ समस्याओं, सुझावों या सवालों के लिए टिकट भेज सकते हैं।",
        "tickets_list_title": "आपके टिकट",
        "ticket_subject_label": "विषय",
        "ticket_body_label": "संदेश",
        "ticket_submit_button": "टिकट भेजें",
        "ticket_status_answered": "जवाब",
        "ticket_status_open": "जवाब का इंतज़ार",
        "no_tickets": "आपके पास अभी कोई टिकट नहीं है।",
        "ticket_from": "यूज़र",
        "ticket_reply_label": "जवाब",
        "ticket_reply_button": "जवाब सेव करें",
        "admin_tickets_title": "सभी टिकट (एडमिन)",
        "no_permission": "आपको इस पेज की अनुमति नहीं है।",

        "tickets_filter_label": "खोज:",
        "ticket_sort_label": "सॉर्ट:",
        "tickets_sort_newest": "नए पहले",
        "tickets_sort_oldest": "पुराने पहले",
        "ticket_date_label": "बनने की तारीख",

        "msg_missing_name_or_amount": "कृपया नाम और मात्रा दर्ज करें।",
        "msg_amount_positive": "मात्रा पॉज़िटिव संख्या होनी चाहिए।",
        "msg_amount_integer": "मात्रा पूर्णांक होनी चाहिए।",
        "msg_item_added": "सामान आपकी सूची में जोड़ दिया गया है।",
        "msg_purchase_full": "सामान खरीदा गया और सूची से हटा दिया गया।",
        "msg_purchase_partial": "खरीदी गई मात्रा दर्ज कर ली गई।",
        "msg_item_not_found": "यह सामान आपकी सूची में नहीं मिला।",

        "login_error_invalid": "यूज़रनेम या पासवर्ड गलत है।",
        "register_error_missing": "यूज़रनेम और पासवर्ड दर्ज करें।",
        "register_error_mismatch": "पासवर्ड और कन्फर्मेशन मेल नहीं खाते।",
        "register_error_exists": "यह यूज़रनेम पहले से मौजूद है.",
    },

    "tr": {
        "dir": "ltr",
        "app_title": "Akıllı alışveriş listesi",
        "greeting": "Merhaba, {username}",
        "menu_home": "Alışveriş listesi",
        "menu_tickets": "Destek talepleri",
        "menu_account": "Hesap",
        "menu_contact": "İletişim",
        "menu_admin_tickets": "Yönetici: talepler",
        "logout": "Çıkış yap",

        "add_item_title": "Listeye ürün ekle",
        "item_name_label": "Ürün adı",
        "amount_label": "Miktar",
        "add_button": "Listeye ekle",
        "status_default": "Mesaj yok.",
        "list_title": "Alışveriş listem",
        "th_item": "Ürün",
        "th_amount": "Miktar",
        "th_purchase": "Satın alma",
        "purchase_button": "Satın alındı olarak işaretle",
        "empty_list": "Listen boş.",

        "login_title": "Giriş yap",
        "login_header": "Giriş yap",
        "username_label": "Kullanıcı adı",
        "password_label": "Şifre",
        "login_button": "Giriş",
        "no_account": "Hesabın yok mu?",
        "register_here": "Kayıt ol",

        "register_title": "Kayıt ol",
        "register_header": "Yeni hesap oluştur",
        "confirm_password_label": "Şifreyi doğrula",
        "register_button": "Kayıt ol",
        "have_account": "Zaten hesabın var mı?",
        "login_here": "Giriş yap",

        "contact_title": "İletişim",
        "contact_text": "Uygulama hakkında soru veya önerin varsa bu adrese e-posta gönder.",
        "contact_email_label": "Destek e-postası",
        "back_to_home": "Alışveriş listesine dön",

        "account_title": "Hesap bilgileri",
        "account_info": "Bu sayfa hesabınla ilgili temel bilgileri gösterir.",
        "account_username_label": "Kullanıcı adı:",

        "tickets_title": "Destek talepleri",
        "tickets_intro": "Sorun, öneri veya soruların için buradan talep oluşturabilirsin.",
        "tickets_list_title": "Taleplerin",
        "ticket_subject_label": "Konu",
        "ticket_body_label": "Mesaj",
        "ticket_submit_button": "Talep gönder",
        "ticket_status_answered": "Cevap",
        "ticket_status_open": "Cevap bekleniyor",
        "no_tickets": "Henüz hiç talebin yok.",
        "ticket_from": "Kullanıcı",
        "ticket_reply_label": "Cevap",
        "ticket_reply_button": "Cevabı kaydet",
        "admin_tickets_title": "Tüm talepler (yönetici)",
        "no_permission": "Bu sayfaya erişim iznin yok.",

        "tickets_filter_label": "Ara:",
        "ticket_sort_label": "Sırala:",
        "tickets_sort_newest": "En yeni önce",
        "tickets_sort_oldest": "En eski önce",
        "ticket_date_label": "Oluşturma tarihi",

        "msg_missing_name_or_amount": "Lütfen ürün adı ve miktar gir.",
        "msg_amount_positive": "Miktar pozitif bir sayı olmalı.",
        "msg_amount_integer": "Miktar tam sayı olmalı.",
        "msg_item_added": "Ürün listenize eklendi.",
        "msg_purchase_full": "Ürün satın alındı ve listeden silindi.",
        "msg_purchase_partial": "Satın alınan miktar kaydedildi.",
        "msg_item_not_found": "Bu ürün listende bulunamadı.",

        "login_error_invalid": "Kullanıcı adı veya şifre yanlış.",
        "register_error_missing": "Lütfen kullanıcı adı ve şifre gir.",
        "register_error_mismatch": "Şifre ve doğrulaması uyuşmuyor.",
        "register_error_exists": "Bu kullanıcı adı zaten kullanılıyor.",
    },

    "ru": {
        "dir": "ltr",
        "app_title": "Умный список покупок",
        "greeting": "Привет, {username}",
        "menu_home": "Список покупок",
        "menu_tickets": "Тикеты поддержки",
        "menu_account": "Аккаунт",
        "menu_contact": "Контакты",
        "menu_admin_tickets": "Админ: тикеты",
        "logout": "Выйти",

        "add_item_title": "Добавить товар в список",
        "item_name_label": "Название товара",
        "amount_label": "Количество",
        "add_button": "Добавить в список",
        "status_default": "Нет сообщения.",
        "list_title": "Мой список покупок",
        "th_item": "Товар",
        "th_amount": "Количество",
        "th_purchase": "Покупка",
        "purchase_button": "Отметить как купленное",
        "empty_list": "Ваш список пуст.",

        "login_title": "Вход",
        "login_header": "Вход",
        "username_label": "Логин",
        "password_label": "Пароль",
        "login_button": "Войти",
        "no_account": "Нет аккаунта?",
        "register_here": "Зарегистрироваться",

        "register_title": "Регистрация",
        "register_header": "Создать новый аккаунт",
        "confirm_password_label": "Подтверждение пароля",
        "register_button": "Зарегистрироваться",
        "have_account": "Уже есть аккаунт?",
        "login_here": "Войти",

        "contact_title": "Контакты",
        "contact_text": "Если у вас есть вопросы или предложения, отправьте письмо на этот адрес.",
        "contact_email_label": "Почта поддержки",
        "back_to_home": "Назад к списку",

        "account_title": "Информация об аккаунте",
        "account_info": "Эта страница показывает основную информацию о вашем аккаунте.",
        "account_username_label": "Логин:",

        "tickets_title": "Тикеты поддержки",
        "tickets_intro": "Вы можете отправить тикет с проблемами, предложениями или вопросами.",
        "tickets_list_title": "Ваши тикеты",
        "ticket_subject_label": "Тема",
        "ticket_body_label": "Сообщение",
        "ticket_submit_button": "Отправить тикет",
        "ticket_status_answered": "Ответ",
        "ticket_status_open": "Ожидает ответа",
        "no_tickets": "У вас пока нет тикетов.",
        "ticket_from": "Пользователь",
        "ticket_reply_label": "Ответ",
        "ticket_reply_button": "Сохранить ответ",
        "admin_tickets_title": "Все тикеты (админ)",
        "no_permission": "У вас нет прав для доступа к этой странице.",

        "tickets_filter_label": "Поиск:",
        "ticket_sort_label": "Сортировать:",
        "tickets_sort_newest": "Сначала новые",
        "tickets_sort_oldest": "Сначала старые",
        "ticket_date_label": "Дата создания",

        "msg_missing_name_or_amount": "Введите название товара и количество.",
        "msg_amount_positive": "Количество должно быть положительным числом.",
        "msg_amount_integer": "Количество должно быть целым числом.",
        "msg_item_added": "Товар добавлен в ваш список.",
        "msg_purchase_full": "Товар куплен и удалён из списка.",
        "msg_purchase_partial": "Купленное количество сохранено.",
        "msg_item_not_found": "Этот товар не найден в вашем списке.",

        "login_error_invalid": "Неверный логин или пароль.",
        "register_error_missing": "Введите логин и пароль.",
        "register_error_mismatch": "Пароль и подтверждение не совпадают.",
        "register_error_exists": "Этот логин уже используется.",
    },

    "pt": {
        "dir": "ltr",
        "app_title": "Lista de compras inteligente",
        "greeting": "Olá, {username}",
        "menu_home": "Lista de compras",
        "menu_tickets": "Tickets de suporte",
        "menu_account": "Conta",
        "menu_contact": "Contato",
        "menu_admin_tickets": "Admin: tickets",
        "logout": "Sair",

        "add_item_title": "Adicionar item à lista",
        "item_name_label": "Nome do item",
        "amount_label": "Quantidade",
        "add_button": "Adicionar à lista",
        "status_default": "Nenhuma mensagem.",
        "list_title": "Minha lista de compras",
        "th_item": "Item",
        "th_amount": "Quantidade",
        "th_purchase": "Compra",
        "purchase_button": "Marcar como comprado",
        "empty_list": "Sua lista está vazia.",

        "login_title": "Login",
        "login_header": "Login",
        "username_label": "Usuário",
        "password_label": "Senha",
        "login_button": "Entrar",
        "no_account": "Não tem conta?",
        "register_here": "Registre-se aqui",

        "register_title": "Registro",
        "register_header": "Criar nova conta",
        "confirm_password_label": "Confirmar senha",
        "register_button": "Registrar",
        "have_account": "Já tem conta?",
        "login_here": "Entrar",

        "contact_title": "Contato",
        "contact_text": "Se tiver dúvidas ou sugestões, envie um e-mail para este endereço.",
        "contact_email_label": "E-mail de suporte",
        "back_to_home": "Voltar à lista",

        "account_title": "Informações da conta",
        "account_info": "Esta página mostra as informações básicas da sua conta.",
        "account_username_label": "Usuário:",

        "tickets_title": "Tickets de suporte",
        "tickets_intro": "Você pode enviar um ticket sobre problemas, sugestões ou perguntas.",
        "tickets_list_title": "Seus tickets",
        "ticket_subject_label": "Assunto",
        "ticket_body_label": "Mensagem",
        "ticket_submit_button": "Enviar ticket",
        "ticket_status_answered": "Resposta",
        "ticket_status_open": "Aguardando resposta",
        "no_tickets": "Você ainda não tem tickets.",
        "ticket_from": "Usuário",
        "ticket_reply_label": "Resposta",
        "ticket_reply_button": "Salvar resposta",
        "admin_tickets_title": "Todos os tickets (admin)",
        "no_permission": "Você não tem permissão para ver esta página.",

        "tickets_filter_label": "Pesquisar:",
        "ticket_sort_label": "Ordenar por:",
        "tickets_sort_newest": "Mais novos primeiro",
        "tickets_sort_oldest": "Mais antigos primeiro",
        "ticket_date_label": "Data de criação",

        "msg_missing_name_or_amount": "Digite o nome e a quantidade.",
        "msg_amount_positive": "A quantidade deve ser um número positivo.",
        "msg_amount_integer": "A quantidade deve ser um número inteiro.",
        "msg_item_added": "O item foi adicionado à sua lista.",
        "msg_purchase_full": "Item comprado e removido da lista.",
        "msg_purchase_partial": "Quantidade comprada registrada.",
        "msg_item_not_found": "Esse item não está na sua lista.",

        "login_error_invalid": "Usuário ou senha incorretos.",
        "register_error_missing": "Digite usuário e senha.",
        "register_error_mismatch": "Senha e confirmação não coincidem.",
        "register_error_exists": "Esse nome de usuário já existe.",
    },
}


def get_lang():
    lang = session.get("lang", "en")
    if lang not in T:
        lang = "en"
    return lang


def get_current_lang_meta(code):
    for meta in LANG_META:
        if meta["code"] == code:
            return meta
    return LANG_META[0]


@app.route("/lang/<code>")
def set_lang(code):
    if code in T:
        session["lang"] = code
    return redirect(request.referrer or url_for("home"))


@app.route("/")
def home():
    if "username" not in session:
        return redirect(url_for("login"))

    lang = get_lang()
    t = T[lang]
    current_lang = get_current_lang_meta(lang)
    username = session["username"]

    user = data["users"].get(username, {})
    shopping_list = user.get("shopping_list", [])

    message = request.args.get("msg", "")

    return render_template(
        "index.html",
        t=t,
        lang=lang,
        languages=LANG_META,
        current_lang=current_lang,
        username=username,
        shopping_list=shopping_list,
        message=message,
    )


@app.route("/add_item", methods=["POST"])
def add_item():
    if "username" not in session:
        return redirect(url_for("login"))

    lang = get_lang()
    t = T[lang]

    username = session["username"]
    name = request.form.get("name", "").strip()
    amount_text = request.form.get("amount", "").strip()
    msg = ""

    if not name or not amount_text:
        msg = t["msg_missing_name_or_amount"]
    else:
        try:
            amount = int(amount_text)
            if amount <= 0:
                msg = t["msg_amount_positive"]
            else:
                user = data["users"].setdefault(username, {"password": "", "shopping_list": []})
                shopping_list = user.setdefault("shopping_list", [])

                for row in shopping_list:
                    if row["item"].lower() == name.lower():
                        row["amount"] += amount
                        break
                else:
                    shopping_list.append({"item": name, "amount": amount})

                save_data(data)
                msg = t["msg_item_added"]
        except ValueError:
            msg = t["msg_amount_integer"]

    return redirect(url_for("home", msg=msg))


@app.route("/purchase_item", methods=["POST"])
def purchase_item():
    if "username" not in session:
        return redirect(url_for("login"))

    lang = get_lang()
    t = T[lang]

    username = session["username"]
    name = request.form.get("item_name", "").strip()
    amount_text = request.form.get("amount", "").strip()
    msg = ""

    user = data["users"].setdefault(username, {"password": "", "shopping_list": []})
    shopping_list = user.setdefault("shopping_list", [])

    if not name or not amount_text:
        msg = t["msg_missing_name_or_amount"]
    else:
        try:
            amount = int(amount_text)
            if amount <= 0:
                msg = t["msg_amount_positive"]
            else:
                found = False
                for row in shopping_list:
                    if row["item"] == name:
                        found = True
                        if amount >= row["amount"]:
                            shopping_list.remove(row)
                            msg = t["msg_purchase_full"]
                        else:
                            row["amount"] -= amount
                            msg = t["msg_purchase_partial"]
                        break
                if not found:
                    msg = t["msg_item_not_found"]

                save_data(data)
        except ValueError:
            msg = t["msg_amount_integer"]

    return redirect(url_for("home", msg=msg))


@app.route("/login", methods=["GET", "POST"])
def login():
    lang = get_lang()
    t = T[lang]
    current_lang = get_current_lang_meta(lang)

    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "").strip()

        user = data["users"].get(username)
        if not user or user.get("password") != password:
            error = t["login_error_invalid"]
            return render_template(
                "login.html",
                t=t,
                lang=lang,
                languages=LANG_META,
                current_lang=current_lang,
                error=error,
            )

        session["username"] = username
        return redirect(url_for("home"))

    return render_template(
        "login.html",
        t=t,
        lang=lang,
        languages=LANG_META,
        current_lang=current_lang,
        error=None,
    )


@app.route("/register", methods=["GET", "POST"])
def register():
    lang = get_lang()
    t = T[lang]
    current_lang = get_current_lang_meta(lang)

    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "").strip()
        confirm = request.form.get("confirm", "").strip()

        if not username or not password:
            error = t["register_error_missing"]
        elif password != confirm:
            error = t["register_error_mismatch"]
        elif username in data["users"]:
            error = t["register_error_exists"]
        else:
            data["users"][username] = {
                "password": password,
                "shopping_list": []
            }
            save_data(data)
            session["username"] = username
            return redirect(url_for("home"))

        return render_template(
            "register.html",
            t=t,
            lang=lang,
            languages=LANG_META,
            current_lang=current_lang,
            error=error,
        )

    return render_template(
        "register.html",
        t=t,
        lang=lang,
        languages=LANG_META,
        current_lang=current_lang,
        error=None,
    )


@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("login"))


@app.route("/contact")
def contact():
    lang = get_lang()
    t = T[lang]
    current_lang = get_current_lang_meta(lang)
    username = session.get("username", "")

    email_address = "mojtabakhansabbagh2@gmail.com"

    return render_template(
        "contact.html",
        t=t,
        lang=lang,
        languages=LANG_META,
        current_lang=current_lang,
        username=username,
        email_address=email_address,
    )


@app.route("/account")
def account():
    if "username" not in session:
        return redirect(url_for("login"))

    lang = get_lang()
    t = T[lang]
    current_lang = get_current_lang_meta(lang)
    username = session["username"]

    return render_template(
        "account.html",
        t=t,
        lang=lang,
        languages=LANG_META,
        current_lang=current_lang,
        username=username,
    )


@app.route("/tickets", methods=["GET", "POST"])
def tickets():
    if "username" not in session:
        return redirect(url_for("login"))

    lang = get_lang()
    t = T[lang]
    current_lang = get_current_lang_meta(lang)
    username = session["username"]

    if request.method == "POST":
        subject = request.form.get("subject", "").strip()
        body = request.form.get("body", "").strip()

        if subject and body:
            tickets_list = data.setdefault("tickets", [])
            next_id = max([ticket["id"] for ticket in tickets_list], default=0) + 1
            tickets_list.append(
                {
                    "id": next_id,
                    "user": username,
                    "subject": subject,
                    "body": body,
                    "reply": "",
                    "created_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                }
            )
            save_data(data)

    sort_order = request.args.get("sort", "newest")
    search_query = request.args.get("q", "").strip().lower()

    all_tickets = data.setdefault("tickets", [])
    user_tickets = [tkt for tkt in all_tickets if tkt["user"] == username]

    if search_query:
        user_tickets = [
            tkt for tkt in user_tickets
            if search_query in tkt["subject"].lower()
            or search_query in tkt["body"].lower()
        ]

    def ticket_key(tkt):
        return tkt.get("created_at", "")

    reverse = True if sort_order == "newest" else False
    user_tickets.sort(key=ticket_key, reverse=reverse)

    return render_template(
        "tickets.html",
        t=t,
        lang=lang,
        languages=LANG_META,
        current_lang=current_lang,
        username=username,
        tickets=user_tickets,
        current_sort=sort_order,
        search_query=search_query,
    )


@app.route("/admin/tickets", methods=["GET", "POST"])
def admin_tickets():
    if "username" not in session:
        return redirect(url_for("login"))

    username = session["username"]
    lang = get_lang()
    t = T[lang]
    current_lang = get_current_lang_meta(lang)

    if username != "matkaster":
        return render_template(
            "admin_tickets.html",
            t=t,
            lang=lang,
            languages=LANG_META,
            current_lang=current_lang,
            username=username,
            tickets=[],
            no_permission=True,
            current_sort="newest",
            search_query="",
        )

    if request.method == "POST":
        ticket_id_text = request.form.get("ticket_id", "").strip()
        reply_text = request.form.get("reply", "").strip()
        try:
            ticket_id = int(ticket_id_text)
        except ValueError:
            ticket_id = None

        if ticket_id is not None and reply_text:
            for ticket in data.setdefault("tickets", []):
                if ticket["id"] == ticket_id:
                    ticket["reply"] = reply_text
                    break
            save_data(data)

    sort_order = request.args.get("sort", "newest")
    search_query = request.args.get("q", "").strip().lower()

    all_tickets = data.setdefault("tickets", [])

    filtered = all_tickets
    if search_query:
        filtered = [
            tkt for tkt in all_tickets
            if search_query in tkt["subject"].lower()
            or search_query in tkt["body"].lower()
            or search_query in tkt["user"].lower()
        ]

    def ticket_key(tkt):
        return tkt.get("created_at", "")

    reverse = True if sort_order == "newest" else False
    filtered.sort(key=ticket_key, reverse=reverse)

    return render_template(
        "admin_tickets.html",
        t=t,
        lang=lang,
        languages=LANG_META,
        current_lang=current_lang,
        username=username,
        tickets=filtered,
        no_permission=False,
        current_sort=sort_order,
        search_query=search_query,
    )


if __name__ == "__main__":
    app.run(debug=True)
