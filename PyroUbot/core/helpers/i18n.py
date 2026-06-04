import json
from pathlib import Path
import re

DEFAULT_LANGUAGE = "id"
LANGUAGE_DIR = Path(__file__).resolve().parents[3] / "bahasa"

LANGUAGE_FILES = {
    "id": "indonesia.yml",
    "en": "english.yml",
    "ja": "jepang.yml",
    "ko": "korea.yml",
    "es": "spanyol.yml",
    "ar": "arab.yml",
}

COMMON_TRANSLATIONS = {
    "id": {
        "help_menu_information": "informasi menu bantuan",
        "help_menu_title": "ᴍᴇɴᴜ ʙᴀɴᴛᴜᴀɴ",
        "plugins": "Plugin",
        "prefix": "Prefix",
        "owner": "Owner",
        "powered_by": "Didukung oleh",
        "no_module_found": "Module tidak ditemukan",
        "back": "ᴋᴇᴍʙᴀʟɪ",
        "close": "ᴛᴜᴛᴜᴘ",
        "help": "ʜᴇʟᴘ",
        "wait": "silahkan tunggu",
        "usage_reply_text": "[balas/teks]",
        "bot_lang_help": "Gunakan <code>{prefix}lang</code> untuk memilih bahasa tampilan. Bahasa hanya berubah untuk akun yang memilihnya.",
        "choose_language": "Silakan pilih bahasa tampilan",
        "change_language": "🌐 Ubah Bahasa",
        "language_menu_title": "Pilih Bahasa",
        "language_changed": "Bahasa berhasil diubah ke {language}.",
        "language_not_supported": "Bahasa tidak didukung. Pilih salah satu bahasa yang tersedia di menu.",
        "language_not_yours": "Menu bahasa ini bukan untuk akun Anda.",
        "start_title": "👋🏻 Halo {mention}!",
        "start_intro": "@{bot_username} adalah bot untuk membuat dan mengelola userbot secara mudah.",
        "start_benefits_title": "✨ Keuntungan pakai userbot:",
        "start_benefit_1": "Otomasi tugas rutin (admin, respon, GC, dll)",
        "start_benefit_2": "Perintah lebih cepat dan efisien",
        "start_benefit_3": "Banyak tools dalam satu akun",
        "start_features_title": "🧩 Fitur singkat:",
        "start_feature_1": "Buat/restart userbot otomatis",
        "start_feature_2": "Manajemen prefix, help, dan status",
        "start_feature_3": "Tools content, info, AI, dan group",
        "start_packages_title": "💠 Perbedaan paket:",
        "start_premium": "Premium: akses fitur utama userbot",
        "start_ultra": "Ultra Premium: semua fitur Premium + ultra tools",
        "start_developer": "Bot ini dikembangkan oleh Novus. Jika ada kendala silakan DM owner: {owner_link}",
        "start_total_userbot": "Total pengguna ubot: {total}",
        "start_owner": "Owner ubot: {owner_link}",
        "start_instruction": "Klik tombol di bawah untuk membuat userbot",
        "buy_userbot": "⦪ ʙᴇʟɪ ᴜꜱᴇʀʙᴏᴛ ⦫",
        "create_userbot": "⦪ ʙᴜᴀᴛ ᴜsᴇʀʙᴏᴛ ⳼",
        "trial_free": "⦪ ᴛʀɪᴀʟ ꜰʀᴇᴇ ⦫",
        "public_group": "⦪ ɢʀᴏᴜᴘ ᴘᴜʙʟɪᴄ ⳼",
        "help_menu_button": "⦪ ʜᴇʟᴘ ᴍᴇɴᴜ ⦫",
        "support": "⦪ sᴜᴘᴘᴏʀᴛ ⦫",
        "gitpull": "⦪ ɢɪᴛᴘᴜʟʟ ⦫",
        "restart": "⦪ ʀᴇsᴛᴀʀᴛ ⦫",
        "list_userbot": "⦪ ʟɪsᴛ ᴜsᴇʀʙᴏᴛ ⦫",
        "alive_status": "status",
        "alive_expired_on": "expired_on",
        "alive_dc_id": "dc_id",
        "alive_ping_dc": "ping_dc",
        "alive_peer_users": "peer_users",
        "alive_peer_group": "peer_group",
        "alive_start_uptime": "start_uptime",
        "translate_help": """
<blockquote>Bantuan Untuk Translate

perintah : <code>{0}tr</code>
    menerjemahkan pesan/text

perintah : <code>{0}tts</code>
    merubah text menjadi pesan suara sesuai bahasa translate

perintah : <code>{0}setlang</code>
    merubah bahasa translate

perintah : <code>{0}lang</code>
    merubah bahasa tampilan bot</blockquote>
""",
    },
    "en": {
        "help_menu_information": "help menu information",
        "help_menu_title": "ʜᴇʟᴘ ᴍᴇɴᴜ",
        "plugins": "Plugins",
        "prefix": "Prefix",
        "owner": "Owner",
        "powered_by": "Powered by",
        "no_module_found": "No module found",
        "back": "ʙᴀᴄᴋ",
        "close": "ᴄʟᴏsᴇ",
        "help": "ʜᴇʟᴘ",
        "wait": "please wait",
        "usage_reply_text": "[reply/text]",
        "bot_lang_help": "Use <code>{prefix}lang</code> to choose the display language. The language only changes for the account that selected it.",
        "choose_language": "Please choose the display language",
        "change_language": "🌐 Change Language",
        "language_menu_title": "Choose Language",
        "language_changed": "Language successfully changed to {language}.",
        "language_not_supported": "Language is not supported. Choose one of the available languages in the menu.",
        "language_not_yours": "This language menu is not for your account.",
        "start_title": "👋🏻 Hello {mention}!",
        "start_intro": "@{bot_username} is a bot for creating and managing userbots easily.",
        "start_benefits_title": "✨ Benefits of using a userbot:",
        "start_benefit_1": "Automate routine tasks (admin, replies, groups, etc.)",
        "start_benefit_2": "Run commands faster and more efficiently",
        "start_benefit_3": "Many tools in one account",
        "start_features_title": "🧩 Quick features:",
        "start_feature_1": "Create/restart userbots automatically",
        "start_feature_2": "Manage prefixes, help, and status",
        "start_feature_3": "Content, info, AI, and group tools",
        "start_packages_title": "💠 Package differences:",
        "start_premium": "Premium: access the main userbot features",
        "start_ultra": "Ultra Premium: all Premium features + ultra tools",
        "start_developer": "This bot is developed by Novus. If you need help, DM the owner: {owner_link}",
        "start_total_userbot": "Total ubot users: {total}",
        "start_owner": "Ubot owner: {owner_link}",
        "start_instruction": "Click the button below to create a userbot",
        "buy_userbot": "⦪ Buy Userbot ⦫",
        "create_userbot": "⦪ Create Userbot ⳼",
        "trial_free": "⦪ Free Trial ⦫",
        "public_group": "⦪ Public Group ⳼",
        "help_menu_button": "⦪ Help Menu ⦫",
        "support": "⦪ Support ⦫",
        "gitpull": "⦪ Git Pull ⦫",
        "restart": "⦪ Restart ⦫",
        "list_userbot": "⦪ Userbot List ⦫",
        "alive_status": "status",
        "alive_expired_on": "expires on",
        "alive_dc_id": "dc id",
        "alive_ping_dc": "dc ping",
        "alive_peer_users": "peer users",
        "alive_peer_group": "peer groups",
        "alive_start_uptime": "uptime",
        "translate_help": """
<blockquote>Translate Help

command : <code>{0}tr</code>
    translate a message/text

command : <code>{0}tts</code>
    convert text to voice using the selected translate language

command : <code>{0}setlang</code>
    change translate language

command : <code>{0}lang</code>
    change bot display language</blockquote>
""",
    },
}


COMMON_TRANSLATIONS["es"] = {
    **COMMON_TRANSLATIONS["en"],
    "help_menu_information": "información del menú de ayuda",
    "help_menu_title": "ᴍᴇɴÚ ᴅᴇ ᴀʏᴜᴅᴀ",
    "plugins": "Plugins",
    "prefix": "Prefijo",
    "owner": "Propietario",
    "powered_by": "Desarrollado por",
    "no_module_found": "Módulo no encontrado",
    "back": "ᴠᴏʟᴠᴇʀ",
    "close": "ᴄᴇʀʀᴀʀ",
    "help": "ᴀʏᴜᴅᴀ",
    "wait": "por favor espera",
    "usage_reply_text": "[respuesta/texto]",
    "bot_lang_help": "Usa <code>{prefix}lang</code> para elegir el idioma de visualización. El idioma solo cambia para la cuenta que lo eligió.",
    "choose_language": "Elige el idioma de visualización",
    "change_language": "🌐 Cambiar idioma",
    "language_menu_title": "Elegir idioma",
    "language_changed": "El idioma se cambió correctamente a {language}.",
    "language_not_supported": "Idioma no compatible. Elige uno de los idiomas disponibles en el menú.",
    "language_not_yours": "Este menú de idioma no es para tu cuenta.",
    "start_title": "👋🏻 Hola {mention}!",
    "start_intro": "@{bot_username} es un bot para crear y administrar userbots fácilmente.",
    "start_benefits_title": "✨ Beneficios de usar un userbot:",
    "start_benefit_1": "Automatiza tareas rutinarias (admin, respuestas, grupos, etc.)",
    "start_benefit_2": "Ejecuta comandos más rápido y con eficiencia",
    "start_benefit_3": "Muchas herramientas en una sola cuenta",
    "start_features_title": "🧩 Funciones rápidas:",
    "start_feature_1": "Crear/reiniciar userbots automáticamente",
    "start_feature_2": "Gestionar prefijos, ayuda y estado",
    "start_feature_3": "Herramientas de contenido, información, IA y grupos",
    "start_packages_title": "💠 Diferencias de paquetes:",
    "start_premium": "Premium: acceso a las funciones principales del userbot",
    "start_ultra": "Ultra Premium: todas las funciones Premium + herramientas ultra",
    "start_developer": "Este bot es desarrollado por Novus. Si necesitas ayuda, escribe al owner: {owner_link}",
    "start_total_userbot": "Total de usuarios ubot: {total}",
    "start_owner": "Owner de ubot: {owner_link}",
    "start_instruction": "Haz clic en el botón de abajo para crear un userbot",
    "buy_userbot": "⦪ Comprar Userbot ⦫",
    "create_userbot": "⦪ Crear Userbot ⳼",
    "trial_free": "⦪ Prueba Gratis ⦫",
    "public_group": "⦪ Grupo Público ⳼",
    "help_menu_button": "⦪ Menú de Ayuda ⦫",
    "support": "⦪ Soporte ⦫",
    "gitpull": "⦪ Git Pull ⦫",
    "restart": "⦪ Reiniciar ⦫",
    "list_userbot": "⦪ Lista de Userbots ⦫",
    "alive_expired_on": "expira el",
    "alive_ping_dc": "ping dc",
    "alive_peer_users": "usuarios peer",
    "alive_peer_group": "grupos peer",
    "alive_start_uptime": "tiempo activo",
}

COMMON_TRANSLATIONS["ja"] = {
    **COMMON_TRANSLATIONS["en"],
    "help_menu_information": "ヘルプメニュー情報",
    "help_menu_title": "ヘルプメニュー",
    "plugins": "プラグイン",
    "prefix": "プレフィックス",
    "owner": "オーナー",
    "powered_by": "提供",
    "no_module_found": "モジュールが見つかりません",
    "back": "戻る",
    "close": "閉じる",
    "help": "ヘルプ",
    "wait": "お待ちください",
    "usage_reply_text": "[返信/テキスト]",
    "bot_lang_help": "<code>{prefix}lang</code> で表示言語を選択します。言語は選択したアカウントだけに適用されます。",
    "choose_language": "表示言語を選択してください",
    "change_language": "🌐 言語を変更",
    "language_menu_title": "言語を選択",
    "language_changed": "言語を {language} に変更しました。",
    "language_not_supported": "対応していない言語です。メニューから利用可能な言語を選択してください。",
    "language_not_yours": "この言語メニューはあなたのアカウント用ではありません。",
    "start_title": "👋🏻 こんにちは {mention}!",
    "start_intro": "@{bot_username} は userbot を簡単に作成・管理するためのボットです。",
    "start_benefits_title": "✨ userbot を使うメリット:",
    "start_benefit_1": "日常タスクを自動化（管理、返信、グループなど）",
    "start_benefit_2": "コマンドをより速く効率的に実行",
    "start_benefit_3": "1つのアカウントに多くのツール",
    "start_features_title": "🧩 主な機能:",
    "start_feature_1": "userbot の自動作成/再起動",
    "start_feature_2": "プレフィックス、ヘルプ、ステータス管理",
    "start_feature_3": "コンテンツ、情報、AI、グループ用ツール",
    "start_packages_title": "💠 パッケージの違い:",
    "start_premium": "Premium: userbot の主要機能にアクセス",
    "start_ultra": "Ultra Premium: Premium 全機能 + ultra tools",
    "start_developer": "このボットは Novus によって開発されています。困った時は owner へDM: {owner_link}",
    "start_total_userbot": "ubot ユーザー合計: {total}",
    "start_owner": "ubot オーナー: {owner_link}",
    "start_instruction": "下のボタンをクリックして userbot を作成してください",
    "buy_userbot": "⦪ Userbotを購入 ⦫",
    "create_userbot": "⦪ Userbotを作成 ⳼",
    "trial_free": "⦪ 無料トライアル ⦫",
    "public_group": "⦪ 公開グループ ⳼",
    "help_menu_button": "⦪ ヘルプメニュー ⦫",
    "support": "⦪ サポート ⦫",
    "restart": "⦪ 再起動 ⦫",
    "list_userbot": "⦪ Userbot一覧 ⦫",
    "alive_status": "状態",
    "alive_expired_on": "期限",
    "alive_ping_dc": "DC Ping",
    "alive_peer_users": "ユーザー数",
    "alive_peer_group": "グループ数",
    "alive_start_uptime": "稼働時間",
}

COMMON_TRANSLATIONS["ko"] = {
    **COMMON_TRANSLATIONS["en"],
    "help_menu_information": "도움말 메뉴 정보",
    "help_menu_title": "도움말 메뉴",
    "plugins": "플러그인",
    "prefix": "접두사",
    "owner": "소유자",
    "powered_by": "제공",
    "no_module_found": "모듈을 찾을 수 없습니다",
    "back": "뒤로",
    "close": "닫기",
    "help": "도움말",
    "wait": "잠시만 기다려 주세요",
    "usage_reply_text": "[답장/텍스트]",
    "bot_lang_help": "<code>{prefix}lang</code> 명령으로 표시 언어를 선택하세요. 언어는 선택한 계정에만 적용됩니다.",
    "choose_language": "표시 언어를 선택하세요",
    "change_language": "🌐 언어 변경",
    "language_menu_title": "언어 선택",
    "language_changed": "언어가 {language}(으)로 변경되었습니다.",
    "language_not_supported": "지원하지 않는 언어입니다. 메뉴에서 사용 가능한 언어를 선택하세요.",
    "language_not_yours": "이 언어 메뉴는 당신의 계정용이 아닙니다.",
    "start_title": "👋🏻 안녕하세요 {mention}!",
    "start_intro": "@{bot_username} 는 userbot을 쉽게 만들고 관리하는 봇입니다.",
    "start_benefits_title": "✨ userbot 사용 장점:",
    "start_benefit_1": "반복 작업 자동화(관리, 답장, 그룹 등)",
    "start_benefit_2": "명령을 더 빠르고 효율적으로 실행",
    "start_benefit_3": "하나의 계정에 다양한 도구 제공",
    "start_features_title": "🧩 주요 기능:",
    "start_feature_1": "userbot 자동 생성/재시작",
    "start_feature_2": "접두사, 도움말, 상태 관리",
    "start_feature_3": "콘텐츠, 정보, AI, 그룹 도구",
    "start_packages_title": "💠 패키지 차이:",
    "start_premium": "Premium: userbot 주요 기능 이용",
    "start_ultra": "Ultra Premium: 모든 Premium 기능 + ultra tools",
    "start_developer": "이 봇은 Novus가 개발했습니다. 도움이 필요하면 owner에게 DM: {owner_link}",
    "start_total_userbot": "전체 ubot 사용자: {total}",
    "start_owner": "ubot 소유자: {owner_link}",
    "start_instruction": "아래 버튼을 눌러 userbot을 만드세요",
    "buy_userbot": "⦪ Userbot 구매 ⦫",
    "create_userbot": "⦪ Userbot 생성 ⳼",
    "trial_free": "⦪ 무료 체험 ⦫",
    "public_group": "⦪ 공개 그룹 ⳼",
    "help_menu_button": "⦪ 도움말 메뉴 ⦫",
    "support": "⦪ 지원 ⦫",
    "restart": "⦪ 재시작 ⦫",
    "list_userbot": "⦪ Userbot 목록 ⦫",
    "alive_status": "상태",
    "alive_expired_on": "만료일",
    "alive_ping_dc": "DC ping",
    "alive_peer_users": "peer 사용자",
    "alive_peer_group": "peer 그룹",
    "alive_start_uptime": "가동 시간",
}

COMMON_TRANSLATIONS["ar"] = {
    **COMMON_TRANSLATIONS["en"],
    "help_menu_information": "معلومات قائمة المساعدة",
    "help_menu_title": "قائمة المساعدة",
    "plugins": "الإضافات",
    "prefix": "البادئة",
    "owner": "المالك",
    "powered_by": "مدعوم بواسطة",
    "no_module_found": "لم يتم العثور على الوحدة",
    "back": "رجوع",
    "close": "إغلاق",
    "help": "مساعدة",
    "wait": "يرجى الانتظار",
    "usage_reply_text": "[رد/نص]",
    "bot_lang_help": "استخدم <code>{prefix}lang</code> لاختيار لغة العرض. تتغير اللغة للحساب الذي اختارها فقط.",
    "choose_language": "يرجى اختيار لغة العرض",
    "change_language": "🌐 تغيير اللغة",
    "language_menu_title": "اختر اللغة",
    "language_changed": "تم تغيير اللغة بنجاح إلى {language}.",
    "language_not_supported": "اللغة غير مدعومة. اختر إحدى اللغات المتاحة من القائمة.",
    "language_not_yours": "قائمة اللغة هذه ليست لحسابك.",
    "start_title": "👋🏻 مرحباً {mention}!",
    "start_intro": "@{bot_username} هو بوت لإنشاء وإدارة userbot بسهولة.",
    "start_benefits_title": "✨ فوائد استخدام userbot:",
    "start_benefit_1": "أتمتة المهام المتكررة (الإدارة، الردود، المجموعات، إلخ)",
    "start_benefit_2": "تشغيل الأوامر بسرعة وكفاءة أكبر",
    "start_benefit_3": "العديد من الأدوات في حساب واحد",
    "start_features_title": "🧩 ميزات سريعة:",
    "start_feature_1": "إنشاء/إعادة تشغيل userbot تلقائياً",
    "start_feature_2": "إدارة البادئة والمساعدة والحالة",
    "start_feature_3": "أدوات محتوى ومعلومات وذكاء اصطناعي ومجموعات",
    "start_packages_title": "💠 اختلافات الباقات:",
    "start_premium": "Premium: الوصول إلى ميزات userbot الرئيسية",
    "start_ultra": "Ultra Premium: كل ميزات Premium + ultra tools",
    "start_developer": "تم تطوير هذا البوت بواسطة Novus. إذا احتجت مساعدة، راسل المالك: {owner_link}",
    "start_total_userbot": "إجمالي مستخدمي ubot: {total}",
    "start_owner": "مالك ubot: {owner_link}",
    "start_instruction": "اضغط الزر أدناه لإنشاء userbot",
    "buy_userbot": "⦪ شراء Userbot ⦫",
    "create_userbot": "⦪ إنشاء Userbot ⳼",
    "trial_free": "⦪ تجربة مجانية ⦫",
    "public_group": "⦪ المجموعة العامة ⳼",
    "help_menu_button": "⦪ قائمة المساعدة ⦫",
    "support": "⦪ الدعم ⦫",
    "restart": "⦪ إعادة تشغيل ⦫",
    "list_userbot": "⦪ قائمة Userbot ⦫",
    "alive_status": "الحالة",
    "alive_expired_on": "ينتهي في",
    "alive_ping_dc": "ping DC",
    "alive_peer_users": "مستخدمو peer",
    "alive_peer_group": "مجموعات peer",
    "alive_start_uptime": "وقت التشغيل",
}


LANGUAGE_META = {
    "id": {"name": "Bahasa Indonesia", "native": "Bahasa Indonesia", "flag": "🇮🇩", "aliases": ["indonesia", "indonesian", "bahasa", "idonesia"]},
    "en": {"name": "English", "native": "English", "flag": "🇬🇧", "aliases": ["english", "inggris"]},
    "ja": {"name": "Japanese", "native": "日本語", "flag": "🇯🇵", "aliases": ["jepang", "japanese"]},
    "ko": {"name": "Korean", "native": "한국어", "flag": "🇰🇷", "aliases": ["korea", "korean"]},
    "es": {"name": "Spanish", "native": "Español", "flag": "🇪🇸", "aliases": ["spanish", "spanyol", "espanol", "español"]},
    "ar": {"name": "Arabic", "native": "العربية", "flag": "🇸🇦", "aliases": ["arabic", "arab"]},
}

FALLBACK_LANGUAGE_DATA = {}
for _code, _meta in LANGUAGE_META.items():
    translations = dict(COMMON_TRANSLATIONS.get("en", {}))
    if _code == "id":
        translations = dict(COMMON_TRANSLATIONS["id"])
    elif _code in COMMON_TRANSLATIONS:
        translations.update(COMMON_TRANSLATIONS[_code])
    FALLBACK_LANGUAGE_DATA[_code] = {**_meta, "translations": translations}


def _strip_quotes(value):
    value = value.strip()
    if len(value) >= 2 and value[0] == value[-1] and value[0] in {'"', "'"}:
        try:
            return json.loads(value)
        except json.JSONDecodeError:
            return value[1:-1]
    return value


def _parse_list(value):
    value = value.strip()
    if not (value.startswith("[") and value.endswith("]")):
        return []
    items = value[1:-1].split(",")
    return [_strip_quotes(item.strip()) for item in items if item.strip()]


def _load_language_file(code, file_name):
    path = LANGUAGE_DIR / file_name
    fallback = FALLBACK_LANGUAGE_DATA.get(code, {})
    language = {
        "name": fallback.get("name", code),
        "native": fallback.get("native", code),
        "flag": fallback.get("flag", "🌐"),
        "aliases": list(fallback.get("aliases", [])),
        "translations": dict(fallback.get("translations", {})),
    }

    if not path.exists():
        return language

    section = None
    for raw_line in path.read_text(encoding="utf-8").splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#"):
            continue
        if line == "translations:":
            section = "translations"
            continue
        if ":" not in line:
            continue
        key, value = line.split(":", 1)
        key = key.strip()
        value = value.strip()
        if section == "translations":
            language["translations"][key] = _strip_quotes(value)
        elif key == "aliases":
            language["aliases"] = _parse_list(value)
        elif key in {"code", "name", "native", "flag"}:
            language[key] = _strip_quotes(value)

    return language


def _load_languages():
    return {code: _load_language_file(code, file_name) for code, file_name in LANGUAGE_FILES.items()}


_LANGUAGE_DATA = _load_languages()

SUPPORTED_LANGUAGES = {
    code: {"name": data["name"], "native": data["native"], "flag": data["flag"]}
    for code, data in _LANGUAGE_DATA.items()
}

TRANSLATIONS = {}
for code, data in _LANGUAGE_DATA.items():
    for key, text in data.get("translations", {}).items():
        TRANSLATIONS.setdefault(key, {})[code] = text

_LANGUAGE_ALIASES = {}
for code, data in _LANGUAGE_DATA.items():
    _LANGUAGE_ALIASES[code] = code
    for alias in data.get("aliases", []):
        _LANGUAGE_ALIASES[alias.lower()] = code


def normalize_language(language):
    if not language:
        return DEFAULT_LANGUAGE
    language = str(language).lower()
    return _LANGUAGE_ALIASES.get(language, language)


def language_label(locale):
    locale = normalize_language(locale)
    info = SUPPORTED_LANGUAGES.get(locale, SUPPORTED_LANGUAGES[DEFAULT_LANGUAGE])
    return f"{info['flag']} {info['native']}"


def translate_text(locale, key, **kwargs):
    locale = normalize_language(locale)
    text = TRANSLATIONS.get(key, {}).get(locale)
    if text is None:
        text = TRANSLATIONS.get(key, {}).get(DEFAULT_LANGUAGE, key)
    return text.format(**kwargs) if kwargs else text


async def tr(client, key, user_id=None, scope=None, **kwargs):
    from PyroUbot import ubot

    locale = DEFAULT_LANGUAGE
    if user_id is None:
        user_id = getattr(getattr(client, "me", None), "id", None)
    if scope is None:
        scope = "user" if getattr(getattr(client, "me", None), "is_bot", False) else "ubot"
    if user_id:
        locale = await ubot.get_language(user_id, scope=scope)
    return translate_text(locale, key, **kwargs)


def normalize_module_key(module_name):
    return re.sub(r"[^a-z0-9_]+", "_", str(module_name).lower()).strip("_")


async def translate_help_text(locale, module_name, help_text):
    """Return help text from the manual language files only.

    Every module help translation is expected to live in ``bahasa/*.yml``
    using keys such as ``help_admin`` or ``admin_help``. If a translation is
    missing, the bot falls back to the module's bundled help text; it never
    calls an online translator at runtime.
    """
    locale = normalize_language(locale)
    if not help_text:
        return help_text

    module_key = normalize_module_key(module_name)
    local_keys = (f"help_{module_key}", f"{module_key}_help")
    for key in local_keys:
        translated = TRANSLATIONS.get(key, {}).get(locale)
        if translated:
            return translated

    return help_text
