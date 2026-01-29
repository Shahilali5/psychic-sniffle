import os
import json
import asyncio
import base64
import random
import re
import ssl
import sqlite3
import threading
import time
import uuid
import requests
from datetime import datetime, timedelta
from threading import Lock, Thread

import aiohttp
import pytz
import telebot
from telebot import types
from Crypto.Cipher import AES
from Crypto.Util.Padding import pad
from flask import Flask

import MajorLoginReq_pb2
import MajorLoginRes_pb2
import GetLoginDataRes_pb2
import DecodeWhisperMsg_pb2
import GenWhisperMsg_pb2
import recieved_chat_pb2
import Team_msg_pb2
import spam_join_pb2
import bot_mode_pb2
import bot_invite_pb2
import random_pb2
import Clan_Startup_pb2
import clan_msg_pb2
import Team_Chat_Startup_pb2
import spam_pb2
import Title_pb2
import Emote_pb2
from protobuf_decoder.protobuf_decoder import Parser

# ===================== CONFIGURATION =====================
CHANNEL_VERIFIED_FILE = 'channel_verified.json'
VPLINK_VERIFIED_FILE = "vplink_verified.json"
GROUP_VERIFICATION_SETTINGS = "group_verification.json"

# Bot Token
BOT_TOKEN = "8259319826:AAGj6O0vEhdC9fnJ3T-peTlhKS31HyLYlEs"

# Required Channels
CHANNELS = {
    "SatyaFreeApi": "SatyaFreeApi",
    "SatyaLikesGroup": "https://t.me/SatyaLikesGroup",
}

CHANNEL_URLS = {
    "SatyaFreeApi": "https://t.me/SatyaFreeApi",
    "SatyaLikesGroup": "https://t.me/SatyaLikesGroup",
}

# VPLink Verification
VPLINK_API_KEY = "f36ba15ab50a03944a52b5f898d25b458b10d9b2"
BASE_VERIFICATION_URL = "https://t.me/SatyaTcpBot?start=verified"
VERIFICATION_EXPIRY_HOURS = 24

# VIP/Owner IDs
OWNER_ID = "7092034567"
ADMIN_IDS = ["7734089245", "7734089245"]

# Multi-Region Support
REGION_PREFIXES = {
    "ind": "IND",
    "sg": "SGP",
    "br": "BRA",
    "ru": "RUS",
    "id": "IDN",
    "tw": "TWN",
    "us": "USA",
    "vn": "VNM",
    "th": "THA",
    "me": "MNE",
    "pk": "PAK",
    "cis": "CIS",
    "bd": "BGD",
    "na": "NAM"
}

# Global Storage
ACCOUNTS = []
REGION_WRITERS = {}
BOT_BUSY = False
CURRENT_OPERATION = None
EVENT_LOOP = None
# =========================================================

# Initialize
bot = telebot.TeleBot(BOT_TOKEN)
app = Flask(__name__)

# AES Default Keys
DEFAULT_KEY = b'Yg&tc%DEuh6%Zc^8'
DEFAULT_IV = b'6oyZDr22E3ychjM%'
TOKEN_EXPIRY = 7 * 60 * 60

# ===================== HELPER FUNCTIONS =====================
def get_random_color():
    colors = [
        "[FF0000]", "[00FF00]", "[0000FF]", "[FFFF00]", "[FF00FF]", "[00FFFF]",
        "[FFFFFF]", "[FFA500]", "[A52A2A]", "[800080]", "[000000]", "[808080]",
        "[C0C0C0]", "[FFC0CB]", "[FFD700]", "[ADD8E6]", "[90EE90]", "[D2691E]",
        "[DC143C]", "[00CED1]", "[9400D3]", "[F08080]", "[20B2AA]", "[FF1493]",
        "[7CFC00]", "[B22222]", "[FF4500]", "[DAA520]", "[00BFFF]", "[00FF7F]",
        "[4682B4]", "[6495ED]", "[5F9EA0]", "[DDA0DD]", "[E6E6FA]", "[B0C4DE]",
        "[556B2F]", "[8FBC8F]", "[2E8B57]", "[3CB371]", "[6B8E23]", "[808000]",
        "[B8860B]", "[CD5C5C]", "[8B0000]", "[FF6347]", "[FF8C00]", "[BDB76B]",
        "[9932CC]", "[8A2BE2]", "[4B0082]", "[6A5ACD]", "[7B68EE]", "[4169E1]",
        "[1E90FF]", "[191970]", "[00008B]", "[000080]", "[008080]", "[008B8B]",
        "[B0E0E6]", "[AFEEEE]", "[E0FFFF]", "[F5F5DC]", "[FAEBD7]", "[FFE4C4]",
        "[FFE4E1]", "[F0FFF0]", "[F5FFFA]", "[F0FFFF]", "[FFF0F5]", "[FFFACD]",
        "[FDF5E6]", "[FFEFD5]", "[FFEBCD]", "[FFEFD5]", "[FFE4B5]", "[FFDAB9]",
        "[EEE8AA]", "[F0E68C]", "[B0C4DE]", "[ADD8E6]", "[87CEEB]", "[87CEFA]",
        "[4682B4]", "[5F9EA0]", "[6495ED]", "[00CED1]", "[48D1CC]", "[20B2AA]",
        "[40E0D0]", "[7FFFD4]", "[66CDAA]", "[008B8B]", "[008080]", "[2F4F4F]",
        "[556B2F]", "[6B8E23]", "[9ACD32]", "[32CD32]", "[00FF00]", "[7CFC00]",
        "[7FFF00]", "[ADFF2F]", "[006400]", "[228B22]", "[008000]", "[00FF7F]",
        "[3CB371]", "[2E8B57]", "[66CDAA]", "[8FBC8F]", "[20B2AA]"
    ]
    return random.choice(colors)

def get_random_title():
    titles = list(set([
        904090026, 904090027, 904290048, 904590058, 904590059, 904790062,
        904890068, 904990069, 904990070, 904990071, 904990072, 904090023,
        905090075
    ]))
    return random.choice(titles)

def get_random_emotes():
    emotes = [
        909051003, 909000063, 909000068, 909000075, 909000081, 909000085, 
        909000090, 909051003, 909035012, 909039011, 909042007,
    ]
    return random.choice(emotes)

def get_random_avatar():
    avatars = [
        902050001, 902000060, 902000061, 902000065, 902000073, 902000074,
        902000075, 902000076, 902000082, 902000083, 902000084, 902000087,
        902000090, 902000091, 902000112, 902000104, 902000190, 902000191,
        902000207, 902048021, 902047018, 902042011
    ]
    return random.choice(avatars)
# =========================================================

# ===================== ACCOUNT MANAGEMENT =====================
def load_all_accounts():
    """Load accounts from accounts.txt with region support"""
    accounts = []
    try:
        with open('accounts.txt', 'r') as f:
            for line_num, line in enumerate(f, 1):
                line = line.strip()
                if line and not line.startswith('#'):
                    parts = line.split()
                    if len(parts) >= 3:
                        uid, password, region = parts[0], parts[1], parts[2]
                        if region in REGION_PREFIXES:
                            accounts.append({
                                'uid': uid,
                                'password': password,
                                'region': region,
                                'region_prefix': REGION_PREFIXES[region],
                                'status': 'offline'
                            })
                            print(f"✅ Loaded account: {uid} | Region: {region}")
                        else:
                            print(f"❌ Invalid region '{region}' on line {line_num}")
                    else:
                        print(f"❌ Invalid format on line {line_num}")
    except FileNotFoundError:
        print("❌ accounts.txt not found!")
        # Create sample file
        with open('accounts.txt', 'w') as f:
            f.write("# Format: UID PASSWORD REGION\n")
            f.write("# Example: 4266289998 SATYAxTHUNDER_5CCBFGGJU ind\n")
    return accounts

def get_writers_for_region(region):
    """Get writers for specific region"""
    if region in REGION_WRITERS:
        data = REGION_WRITERS[region]
        return data.get('online_writer'), data.get('whisper_writer'), data.get('key'), data.get('iv')
    return None, None, None, None

def update_writers_for_region(region, online_writer=None, whisper_writer=None, key=None, iv=None):
    """Update writer storage for region"""
    if region not in REGION_WRITERS:
        REGION_WRITERS[region] = {
            'online_writer': None,
            'whisper_writer': None,
            'key': None,
            'iv': None,
            'last_update': datetime.now()
        }
    
    if online_writer is not None:
        REGION_WRITERS[region]['online_writer'] = online_writer
    if whisper_writer is not None:
        REGION_WRITERS[region]['whisper_writer'] = whisper_writer
    if key is not None:
        REGION_WRITERS[region]['key'] = key
    if iv is not None:
        REGION_WRITERS[region]['iv'] = iv
    
    REGION_WRITERS[region]['last_update'] = datetime.now()

def is_region_connected(region):
    """Check if region has active connections"""
    if region in REGION_WRITERS:
        data = REGION_WRITERS[region]
        return data.get('online_writer') is not None and data.get('whisper_writer') is not None
    return False

def get_connected_stats():
    """Get connection statistics"""
    stats = {}
    for region in REGION_PREFIXES.keys():
        accounts_in_region = len([acc for acc in ACCOUNTS if acc['region'] == region])
        connected = is_region_connected(region)
        stats[region] = {
            'connected': connected,
            'accounts': accounts_in_region,
            'online_since': REGION_WRITERS[region]['last_update'] if region in REGION_WRITERS else None
        }
    return stats
# =========================================================

# ===================== CHANNEL VERIFICATION =====================
def load_channel_verified():
    if not os.path.exists(CHANNEL_VERIFIED_FILE):
        return {}
    try:
        with open(CHANNEL_VERIFIED_FILE, 'r') as f:
            return json.load(f)
    except:
        return {}

def save_channel_verified(user_id):
    users = load_channel_verified()
    users[str(user_id)] = True
    with open(CHANNEL_VERIFIED_FILE, 'w') as f:
        json.dump(users, f, indent=4)

def is_channel_verified(user_id):
    users = load_channel_verified()
    return users.get(str(user_id), False)

def check_user_in_channel(user_id, channel_username):
    try:
        member = bot.get_chat_member(f"@{channel_username}", user_id)
        return member.status in ['member', 'administrator', 'creator']
    except:
        return False

def check_all_channel_memberships(user_id):
    results = {}
    for name, username in CHANNELS.items():
        results[name] = check_user_in_channel(user_id, username)
    return results

def create_channel_verification_keyboard(missing_channels):
    markup = types.InlineKeyboardMarkup(row_width=1)
    for name in missing_channels:
        url = CHANNEL_URLS.get(name, f"https://t.me/{CHANNELS[name]}")
        button = types.InlineKeyboardButton(text=f"📢 Join {name}", url=url)
        markup.add(button)
    
    verify_button = types.InlineKeyboardButton(
        text="✅ I've Joined All Channels",
        callback_data="verify_channels"
    )
    markup.add(verify_button)
    return markup

@bot.callback_query_handler(func=lambda call: call.data == "verify_channels")
def handle_channel_verification_callback(call):
    user_id = call.from_user.id
    username = call.from_user.username or call.from_user.first_name
    
    membership_status = check_all_channel_memberships(user_id)
    all_joined = all(membership_status.values())
    
    if all_joined:
        save_channel_verified(user_id)
        bot.edit_message_text(
            chat_id=call.message.chat.id,
            message_id=call.message.message_id,
            text="<b>✅ CHANNEL VERIFICATION COMPLETE!</b>\n\n"
                 "<b>YOU CAN NOW USE ALL BOT COMMANDS</b>\n\n"
                 "<b>USE /start TO SEE AVAILABLE COMMANDS</b>",
            parse_mode="HTML"
        )
        print(f"✅ User {username} ({user_id}) verified")
    else:
        missing = [name for name, joined in membership_status.items() if not joined]
        missing_text = "\n".join([f"❌ {name}" for name in missing])
        markup = create_channel_verification_keyboard(missing)
        
        bot.edit_message_text(
            chat_id=call.message.chat.id,
            message_id=call.message.message_id,
            text=f"<b>⚠️ YOU HAVEN'T JOINED ALL CHANNELS</b>\n\n"
                 f"<b>MISSING CHANNELS:</b>\n{missing_text}\n\n"
                 f"<b>PLEASE JOIN ALL CHANNELS FIRST</b>",
            parse_mode="HTML",
            reply_markup=markup
        )

def verify_user_channels(message):
    user_id = message.from_user.id
    username = message.from_user.username or message.from_user.first_name
    
    if is_channel_verified(user_id):
        return True
    
    membership_status = check_all_channel_memberships(user_id)
    all_joined = all(membership_status.values())
    
    if all_joined:
        save_channel_verified(user_id)
        bot.reply_to(
            message,
            "<b>✅ CHANNEL VERIFICATION COMPLETE!</b>\n\n"
            "<b>YOU CAN NOW USE ALL BOT COMMANDS</b>",
            parse_mode="HTML"
        )
        return True
    
    missing = [name for name, joined in membership_status.items() if not joined]
    missing_text = "\n".join([f"❌ {name}" for name in missing])
    markup = create_channel_verification_keyboard(missing)
    
    bot.reply_to(
        message,
        f"<b>🔒 CHANNEL VERIFICATION REQUIRED</b>\n\n"
        f"<b>TO USE THIS BOT, YOU MUST JOIN ALL CHANNELS:</b>\n\n"
        f"{missing_text}\n\n"
        f"<b>AFTER JOINING, CLICK THE BUTTON BELOW:</b>",
        parse_mode="HTML",
        reply_markup=markup
    )
    return False
# =========================================================

# ===================== VPLINK VERIFICATION =====================
def load_vplink_verified():
    if os.path.exists(VPLINK_VERIFIED_FILE):
        try:
            with open(VPLINK_VERIFIED_FILE, 'r') as f:
                return json.load(f)
        except:
            return {}
    return {}

def save_vplink_verified(user_id):
    users = load_vplink_verified()
    users[str(user_id)] = {
        'timestamp': datetime.utcnow().isoformat(),
        'verified': True
    }
    with open(VPLINK_VERIFIED_FILE, 'w') as f:
        json.dump(users, f, indent=4)
    print(f"✅ VPLink verification saved for user: {user_id}")

def is_vplink_verified(user_id):
    users = load_vplink_verified()
    user_id_str = str(user_id)
    
    if user_id_str not in users:
        return False
    
    try:
        user_data = users[user_id_str]
        if not user_data.get('verified', False):
            return False
        
        verified_time = datetime.fromisoformat(user_data['timestamp'])
        time_diff = datetime.utcnow() - verified_time
        
        if time_diff < timedelta(hours=VERIFICATION_EXPIRY_HOURS):
            return True
        else:
            del users[user_id_str]
            with open(VPLINK_VERIFIED_FILE, 'w') as f:
                json.dump(users, f, indent=4)
            return False
    except:
        return False

def generate_vplink(url, alias=None):
    try:
        api_url = f"https://vplink.in/api?api={VPLINK_API_KEY}&url={url}"
        if alias:
            api_url += f"&alias={alias}"
        
        response = requests.get(api_url, timeout=10)
        data = response.json()
        
        if data.get("status") == "success":
            return data["shortenedUrl"]
        else:
            raise Exception(data.get("message", "VPLink API error"))
    except Exception as e:
        raise Exception(f"VPLink generation failed: {str(e)}")

def generate_verification_link(user_id, command_type, command_data):
    timestamp = int(datetime.utcnow().timestamp())
    random_str = uuid.uuid4().hex[:8]
    
    data_str = "-".join([str(x) for x in command_data]) if isinstance(command_data, list) else str(command_data)
    
    return f"{BASE_VERIFICATION_URL}-{user_id}-{command_type}-{data_str}-{timestamp}-{random_str}"

def load_group_verification_settings():
    if os.path.exists(GROUP_VERIFICATION_SETTINGS):
        try:
            with open(GROUP_VERIFICATION_SETTINGS, 'r') as f:
                return json.load(f)
        except:
            return {}
    return {}

def save_group_verification_setting(group_id, enabled):
    settings = load_group_verification_settings()
    settings[str(group_id)] = enabled
    with open(GROUP_VERIFICATION_SETTINGS, 'w') as f:
        json.dump(settings, f, indent=4)

def is_verification_enabled_for_group(group_id):
    settings = load_group_verification_settings()
    return settings.get(str(group_id), True)

def check_if_vip_or_owner(user_id):
    if str(user_id) == OWNER_ID:
        return True
    if str(user_id) in ADMIN_IDS:
        return True
    return False
# =========================================================

# ===================== COMMAND PARSING =====================
def parse_region_command(message_text):
    """Parse command with region parameter"""
    parts = message_text.split()
    if len(parts) < 2:
        return None, None
    
    # Check if first parameter is a region code
    region = parts[1].lower()
    if region in REGION_PREFIXES:
        command = parts[0]
        params = parts[2:] if len(parts) > 2 else []
        return region, {"command": command, "params": params}
    else:
        # No region specified, use default "ind"
        return "ind", {"command": parts[0], "params": parts[1:] if len(parts) > 1 else []}

def check_verification_requirements(message, region):
    """Check if user needs verification for command"""
    user_id = message.from_user.id
    username = message.from_user.username or message.from_user.first_name
    chat = message.chat
    
    # Skip verification for VIP/Owner/Admin or if in private chat
    is_vip_or_admin = check_if_vip_or_owner(user_id)
    is_private_chat = chat.type == "private"
    verification_enabled = is_verification_enabled_for_group(chat.id)
    
    # Check if VPLink verification is required
    if not is_private_chat and verification_enabled and not is_vip_or_admin:
        if not is_vplink_verified(user_id):
            parts = message.text.split()
            if len(parts) >= 3:
                uid = parts[2] if len(parts) > 2 else "N/A"
                command_type = parts[0][1:]  # Remove /
                
                destination_url = generate_verification_link(
                    user_id, 
                    f"command_{command_type}", 
                    [uid, region]
                )
                
                try:
                    short_link = generate_vplink(destination_url)
                    
                    markup = types.InlineKeyboardMarkup()
                    verify_btn = types.InlineKeyboardButton(
                        text="✅ Verify to Continue",
                        url=short_link
                    )
                    vip_btn = types.InlineKeyboardButton(
                        text="💎 Get VIP (Skip Verification)",
                        url="https://t.me/NoobVellen"
                    )
                    markup.add(verify_btn)
                    markup.add(vip_btn)
                    
                    bot.reply_to(
                        message,
                        f"<b>🔒 VERIFICATION REQUIRED</b>\n\n"
                        f"<b>👤 USER: {username}</b>\n"
                        f"<b>🎯 COMMAND: {command_type.upper()}</b>\n"
                        f"<b>🌍 REGION: {region.upper()}</b>\n"
                        f"<b>🆔 TARGET UID: {uid}</b>\n\n"
                        f"<b>⚠️ YOU MUST VERIFY BEFORE USING THIS COMMAND</b>\n"
                        f"<b>✅ VERIFICATION VALID FOR {VERIFICATION_EXPIRY_HOURS} HOURS</b>\n\n"
                        f"<b>AFTER VERIFICATION, USE THE COMMAND AGAIN</b>",
                        parse_mode="HTML",
                        reply_markup=markup
                    )
                    print(f"🔒 VPLink verification required for {username} ({user_id})")
                    return False
                except Exception as e:
                    bot.reply_to(
                        message,
                        f"<b>⚠️ VERIFICATION LINK ERROR</b>\n\n"
                        f"<b>ERROR: {str(e)}</b>\n\n"
                        f"<b>PLEASE TRY AGAIN LATER</b>",
                        parse_mode="HTML"
                    )
                    return False
    return True
# =========================================================

# ===================== CORE GAME FUNCTIONS =====================
async def encrypted_proto(encoded_hex, key=None, iv=None):
    if key is None:
        key = DEFAULT_KEY
    if iv is None:
        iv = DEFAULT_IV
    cipher = AES.new(key, AES.MODE_CBC, iv)
    padded_message = pad(encoded_hex, AES.block_size)
    encrypted_payload = cipher.encrypt(padded_message)
    return encrypted_payload

async def get_random_user_agent():
    versions = [
        '4.0.18P6', '4.0.19P7', '4.0.20P1', '4.1.0P3', '4.1.5P2', '4.2.1P8',
        '4.2.3P1', '5.0.1B2', '5.0.2P4', '5.1.0P1', '5.2.0B1', '5.2.5P3',
        '5.3.0B1', '5.3.2P2', '5.4.0P1', '5.4.3B2', '5.5.0P1', '5.5.2P3'
    ]
    models = [
        'SM-A125F',
        'SM-A225F',
        'SM-A325M',
        'SM-A515F',
        'SM-A725F',
        'SM-M215F',
        'SM-M325FV',
        'Redmi 9A',
        'Redmi 9C',
        'POCO M3',
        'POCO M4 Pro',
        'RMX2185',
        'RMX3085',
        'moto g(9) play',
        'CPH2239',
        'V2027',
        'OnePlus Nord',
        'ASUS_Z01QD',
    ]
    android_versions = ['9', '10', '11', '12', '13', '14']
    languages = ['en-US', 'es-MX', 'pt-BR', 'id-ID', 'ru-RU', 'hi-IN']
    countries = ['USA', 'MEX', 'BRA', 'IDN', 'RUS', 'IND']
    version = random.choice(versions)
    model = random.choice(models)
    android = random.choice(android_versions)
    lang = random.choice(languages)
    country = random.choice(countries)
    return f"GarenaMSDK/{version}({model};Android {android};{lang};{country};)"

async def get_access_token(uid, password, region="ind"):
    url = "https://100067.connect.garena.com/oauth/guest/token/grant"
    headers = {
        "Host": "100067.connect.garena.com",
        "User-Agent": (await get_random_user_agent()),
        "Content-Type": "application/x-www-form-urlencoded",
        "Accept-Encoding": "gzip, deflate, br",
        "Connection": "close"
    }
    data = {
        "uid": uid,
        "password": password,
        "response_type": "token",
        "client_type": "2",
        "client_secret": "2ee44819e9b4598845141067b281621874d0d5d7af9d8f7e00c1e54715b7d1e3",
        "client_id": "100067"
    }
    async with aiohttp.ClientSession() as session:
        async with session.post(url, headers=headers, data=data) as response:
            if response.status != 200:
                return None, None
            data = await response.json()
            open_id = data.get("open_id")
            access_token = data.get("access_token")
            return open_id, access_token

async def MajorLoginProto_Encode(open_id, access_token, region="ind"):
    major_login = MajorLoginReq_pb2.MajorLogin()
    major_login.event_time = "2025-06-04 19:48:07"
    major_login.game_name = "free fire"
    major_login.platform_id = 1
    major_login.client_version = "1.118.1"
    major_login.system_software = "Android OS 9 / API-28 (PQ3B.190801.10101846/G9650ZHU2ARC6)"
    major_login.system_hardware = "Handheld"
    major_login.telecom_operator = "Verizon"
    major_login.network_type = "WIFI"
    major_login.screen_width = 1920
    major_login.screen_height = 1080
    major_login.screen_dpi = "280"
    major_login.processor_details = "ARM64 FP ASIMD AES VMH | 2865 | 4"
    major_login.memory = 3003
    major_login.gpu_renderer = "Adreno (TM) 640"
    major_login.gpu_version = "OpenGL ES 3.1 v1.46"
    major_login.unique_device_id = "Google|34a7dcdf-a7d5-4cb6-8d7e-3b0e448a0c57"
    major_login.client_ip = "223.191.51.89"
    major_login.language = "en"
    major_login.open_id = open_id
    major_login.open_id_type = "4"
    major_login.device_type = "Handheld"
    memory_available = major_login.memory_available
    memory_available.version = 55
    memory_available.hidden_value = 81
    major_login.access_token = access_token
    major_login.platform_sdk_id = 1
    major_login.network_operator_a = "Verizon"
    major_login.network_type_a = "WIFI"
    major_login.client_using_version = "7428b253defc164018c604a1ebbfebdf"
    major_login.external_storage_total = 36235
    major_login.external_storage_available = 31335
    major_login.internal_storage_total = 2519
    major_login.internal_storage_available = 703
    major_login.game_disk_storage_available = 25010
    major_login.game_disk_storage_total = 26628
    major_login.external_sdcard_avail_storage = 32992
    major_login.external_sdcard_total_storage = 36235
    major_login.login_by = 3
    major_login.library_path = "/data/app/com.dts.freefireth-YPKM8jHEwAJlhpmhDhv5MQ==/lib/arm64"
    major_login.reg_avatar = 1
    major_login.library_token = "5b892aaabd688e571f688053118a162b|/data/app/com.dts.freefireth-YPKM8jHEwAJlhpmhDhv5MQ==/base.apk"
    major_login.channel_type = 3
    major_login.cpu_type = 2
    major_login.cpu_architecture = "64"
    major_login.client_version_code = "2019117863"
    major_login.graphics_api = "OpenGLES2"
    major_login.supported_astc_bitset = 16383
    major_login.login_open_id_type = 4
    major_login.analytics_detail = b"FwQVTgUPX1UaUllDDwcWCRBpWAUOUgsvA1snWlBaO1kFYg=="
    major_login.loading_time = 13564
    major_login.release_channel = "android"
    major_login.extra_info = "KqsHTymw5/5GB23YGniUYN2/q47GATrq7eFeRatf0NkwLKEMQ0PK5BKEk72dPflAxUlEBir6Vtey83XqF593qsl8hwY="
    major_login.android_engine_init_flag = 110009
    major_login.if_push = 1
    major_login.is_vpn = 1
    major_login.origin_platform_type = "4"
    major_login.primary_platform_type = "4"
    
    # Region-specific adjustments
    if region in ["sg", "tw", "id", "th", "vn"]:
        major_login.language = "en"
    elif region == "ru":
        major_login.language = "ru"
    elif region == "br":
        major_login.language = "pt"
    elif region == "us":
        major_login.language = "en"
    
    string = major_login.SerializeToString()
    return await encrypted_proto(string)

async def MajorLogin(payload):
    url = "https://loginbp.common.ggbluefox.com/MajorLogin"
    ssl_context = ssl.create_default_context()
    ssl_context.check_hostname = False
    ssl_context.verify_mode = ssl.CERT_NONE
    async with aiohttp.ClientSession() as session:
        async with session.post(url,
                                data=payload,
                                headers=headers,
                                ssl=ssl_context) as response:
            if response.status == 200:
                return await response.read()
            return None

async def MajorLogin_Decode(MajorLoginResponse):
    proto = MajorLoginRes_pb2.MajorLoginRes()
    proto.ParseFromString(MajorLoginResponse)
    return proto

async def GetLoginData(base_url, payload, token):
    url = f"{base_url}/GetLoginData"
    ssl_context = ssl.create_default_context()
    ssl_context.check_hostname = False
    ssl_context.verify_mode = ssl.CERT_NONE
    headers = {
        'User-Agent': "Dalvik/2.1.0 (Linux; U; Android 11; ASUS_Z01QD Build/PI)",
        'Connection': "Keep-Alive",
        'Accept-Encoding': "gzip",
        'Content-Type': "application/x-www-form-urlencoded",
        'Expect': "100-continue",
        'X-Unity-Version': "2018.4.11f1",
        'X-GA': "v1 1",
        'ReleaseVersion': "OB51"
    }
    headers['Authorization'] = f"Bearer {token}"
    async with aiohttp.ClientSession() as session:
        async with session.post(url,
                                data=payload,
                                headers=headers,
                                ssl=ssl_context) as response:
            if response.status == 200:
                return await response.read()
            return None

async def GetLoginData_Decode(GetLoginDataResponse):
    proto = GetLoginDataRes_pb2.GetLoginData()
    proto.ParseFromString(GetLoginDataResponse)
    return proto

async def base_to_hex(timestamp):
    timestamp_result = hex(timestamp)
    result = str(timestamp_result)[2:]
    if len(result) == 1:
        result = "0" + result
    return result

async def encrypt_packet(packet, key, iv):
    bytes_packet = bytes.fromhex(packet)
    cipher = AES.new(key, AES.MODE_CBC, iv)
    cipher_text = cipher.encrypt(pad(bytes_packet, AES.block_size))
    return cipher_text.hex()
# =========================================================

# ===================== PACKET CREATION FUNCTIONS =====================
async def get_encrypted_startup(AccountUID, token, timestamp, key, iv):
    uid_hex = hex(AccountUID)[2:]
    uid_length = len(uid_hex)
    encrypted_timestamp = await base_to_hex(timestamp)
    encrypted_account_token = token.encode().hex()
    encrypted_packet = await encrypt_packet(encrypted_account_token, key, iv)
    encrypted_packet_length = hex(len(encrypted_packet) // 2)[2:]

    if uid_length == 7:
        headers = '000000000'
    elif uid_length == 8:
        headers = '00000000'
    elif uid_length == 9:
        headers = '0000000'
    elif uid_length == 10:
        headers = '000000'
    elif uid_length == 11:
        headers = '00000'
    else:
        headers = '0000000'

    packet = f"0115{headers}{uid_hex}{encrypted_timestamp}00000{encrypted_packet_length}{encrypted_packet}"
    return packet

async def create_group(key, iv, online_writer):
    packet = "080112bc04120101180120032a02656e420d0a044944433110661a03494e444801520601090a121920580168017288040a403038303230303032433733464233454430323031303030303030303030303030303030303030303030303030303030303137424236333544303930303030303010151a8f0375505d5413070448565556000b5009070405500303560a08030354550007550f02570d03550906521702064e76544145491e0418021e11020b4d1a42667e58544776725757486575441f5a584a065b46426a5a65650e14034f7e5254047e005a7b7c555c0d5562637975670a7f765b0102537906091702044e72747947457d0d6267456859587b596073435b7205046048447d080b170c4f584a6b007e4709740661625c545b0e7458405f5e4e427f486652420c13070c484b597a717a5a5065785d4343535d7c7a6450675a787e05736418010c12034a475b71717a566360437170675a6b1c740748796065425e017e4f5d0e1a034d09660358571843475c774b5f524d47670459005a4870780e795e7a0a110a457e5e5a00776157597069094266014f716d7246754a60506b747404091005024f7e765774035967464d687c724703075d4e76616f7a184a7f057a6f0917064b5f797d05434250031b0555717b0d00611f59027e60077b4a0a5c7c0d1500480143420b5a65746803636e41556a511269087e4f5f7f675c0440600c22047c5c5754300b3a1a16024a424202050607021316677178637469785d51745a565a5a4208312e3130392e3136480650029801c902aa01024f52"
    encrypted_packet = await encrypt_packet(packet, key, iv)
    packet_length = len(encrypted_packet) // 2
    packet_length_hex = await base_to_hex(packet_length)
    
    if len(packet_length_hex) == 2:
        final_packet = "0514000000" + packet_length_hex + encrypted_packet
    elif len(packet_length_hex) == 3:
        final_packet = "051400000" + packet_length_hex + encrypted_packet
    elif len(packet_length_hex) == 4:
        final_packet = "05140000" + packet_length_hex + encrypted_packet
    elif len(packet_length_hex) == 5:
        final_packet = "05140000" + packet_length_hex + encrypted_packet
    else:
        print("❌ Packet length error in create_group")
        return
    
    if online_writer:
        online_writer.write(bytes.fromhex(final_packet))
        await online_writer.drain()

async def modify_team_player(team, key, iv, online_writer):
    bot_mode = bot_mode_pb2.BotMode()
    bot_mode.key1 = 17
    bot_mode.key2.uid = 7669969208
    bot_mode.key2.key2 = 1
    bot_mode.key2.key3 = int(team)
    bot_mode.key2.key4 = 62
    bot_mode.key2.byte = base64.b64decode("Gg==")
    bot_mode.key2.key8 = 5
    bot_mode.key2.key13 = 227
    packet = bot_mode.SerializeToString().hex()
    encrypted_packet = await encrypt_packet(packet, key, iv)
    packet_length = len(encrypted_packet) // 2
    packet_length_hex = await base_to_hex(packet_length)
    
    if len(packet_length_hex) == 2:
        final_packet = "0514000000" + packet_length_hex + encrypted_packet
    elif len(packet_length_hex) == 3:
        final_packet = "051400000" + packet_length_hex + encrypted_packet
    elif len(packet_length_hex) == 4:
        final_packet = "05140000" + packet_length_hex + encrypted_packet
    elif len(packet_length_hex) == 5:
        final_packet = "05140000" + packet_length_hex + encrypted_packet
    else:
        print("❌ Packet length error in modify_team_player")
        return
    
    if online_writer:
        online_writer.write(bytes.fromhex(final_packet))
        await online_writer.drain()

async def invite_target(uid, key, iv, online_writer):
    invite = bot_invite_pb2.invite_uid()
    invite.num = 2
    invite.Func.uid = int(uid)
    invite.Func.region = "IND"
    invite.Func.number = 1
    packet = invite.SerializeToString().hex()
    encrypted_packet = await encrypt_packet(packet, key, iv)
    packet_length = len(encrypted_packet) // 2
    packet_length_hex = await base_to_hex(packet_length)
    
    if len(packet_length_hex) == 2:
        final_packet = "0514000000" + packet_length_hex + encrypted_packet
    elif len(packet_length_hex) == 3:
        final_packet = "051400000" + packet_length_hex + encrypted_packet
    elif len(packet_length_hex) == 4:
        final_packet = "05140000" + packet_length_hex + encrypted_packet
    elif len(packet_length_hex) == 5:
        final_packet = "05140000" + packet_length_hex + encrypted_packet
    else:
        print("❌ Packet length error in invite_target")
        return
    
    if online_writer:
        online_writer.write(bytes.fromhex(final_packet))
        await online_writer.drain()

async def left_group(key, iv, online_writer):
    packet = "0807120608da89d98d27"
    encrypted_packet = await encrypt_packet(packet, key, iv)
    packet_length = len(encrypted_packet) // 2
    packet_length_hex = await base_to_hex(packet_length)
    
    if len(packet_length_hex) == 2:
        final_packet = "0514000000" + packet_length_hex + encrypted_packet
    elif len(packet_length_hex) == 3:
        final_packet = "051400000" + packet_length_hex + encrypted_packet
    elif len(packet_length_hex) == 4:
        final_packet = "05140000" + packet_length_hex + encrypted_packet
    elif len(packet_length_hex) == 5:
        final_packet = "05140000" + packet_length_hex + encrypted_packet
    else:
        print("❌ Packet length error in left_group")
        return
    
    if online_writer:
        online_writer.write(bytes.fromhex(final_packet))
        await online_writer.drain()

async def emote_send(target_uid, emote_id, key, iv, online_writer):
    try:
        msg = Emote_pb2.DanseMessage()
        msg.field1 = 21
        inner = msg.field2

        inner.field1 = 13062514183
        inner.field2 = 909000001
        dance = inner.field5

        dance.client_id = int(target_uid)
        dance.dance_id = int(emote_id)

        packet = msg.SerializeToString().hex()
        encrypted_packet = await encrypt_packet(packet, key, iv)
        packet_length = len(encrypted_packet) // 2
        packet_length_hex = await base_to_hex(packet_length)

        if len(packet_length_hex) == 2:
            final_packet = "0515000000" + packet_length_hex + encrypted_packet
        elif len(packet_length_hex) == 3:
            final_packet = "051500000" + packet_length_hex + encrypted_packet
        elif len(packet_length_hex) == 4:
            final_packet = "05150000" + packet_length_hex + encrypted_packet
        elif len(packet_length_hex) == 5:
            final_packet = "05150000" + packet_length_hex + encrypted_packet
        else:
            print("❌ Packet length error in emote_send")
            return

        if online_writer:
            online_writer.write(bytes.fromhex(final_packet))
            await online_writer.drain()

    except Exception as e:
        print(f"❌ Error while sending emote packet: {e}")

async def join_teamcode(team_code, key, iv, online_writer):
    team_code_hex = ''.join(format(ord(c), 'x') for c in team_code)
    packet = f"080412b305220601090a1219202a07{team_code_hex}300640014ae8040a80013038304639324231383633453135424630323031303130303030303030303034303031363030303130303131303030323944373931333236303930303030353934313732323931343030303030303030303030303030303030303030303030303030303030303030303030303030666630303030303030306639396130326538108f011abf0377505d571709004d0b060b070b5706045c53050f065004010902060c09065a530506010851070a081209064e075c5005020808530d0604090b05050d0901535d030204005407000c5653590511000b4d5e570e02627b6771616a5560614f5e437f7e5b7f580966575b04010514034d7d5e5b465078697446027a7707506c6a5852526771057f5260504f0d1209044e695f0161074e46565a5a6144530174067a43694b76077f4a5f1d6d05130944664456564351667454766b464b7074065a764065475f04664652010f1709084d0a4046477d4806661749485406430612795b724e7a567450565b010c1107445e5e72780708765b460c5e52024c5f7e5349497c056e5d6972457f0c1a034e60757840695275435f651d615e081e090e75457e7464027f5656750a1152565f545d5f1f435d44515e57575d444c595e56565e505b555340594c5708740b57705c5b5853670957656a03007c04754c627359407c5e04120b4861037b004f6b744001487d506949796e61406a7c44067d415b0f5c0f120c4d54024c6a6971445f767d4873076e5f48716f537f695a7365755d520514064d515403717b72034a027d736b6053607e7553687a61647d7a686c610d22047c5b5655300b3a0816647b776b721c144208312e3130382e3134480350025a0c0a044944433110731a0242445a0c0a044944433210661a0242445a0c0a044944433310241a0242446a02656e8201024f52"
    
    encrypted_packet = await encrypt_packet(packet, key, iv)
    packet_length = len(encrypted_packet) // 2
    packet_length_hex = await base_to_hex(packet_length)

    if len(packet_length_hex) == 2:
        final_packet = "0519000000" + packet_length_hex + encrypted_packet
    elif len(packet_length_hex) == 3:
        final_packet = "051900000" + packet_length_hex + encrypted_packet
    elif len(packet_length_hex) == 4:
        final_packet = "05190000" + packet_length_hex + encrypted_packet
    elif len(packet_length_hex) == 5:
        final_packet = "05190000" + packet_length_hex + encrypted_packet
    else:
        print("❌ Packet length error in join_teamcode")
        return
    
    if online_writer:
        online_writer.write(bytes.fromhex(final_packet))
        await online_writer.drain()
# =========================================================

# ===================== TCP CONNECTION HANDLERS =====================
async def handle_tcp_online_connection(ip, port, key, iv, encrypted_startup, region):
    """Handle online TCP connection for specific region"""
    while True:
        try:
            reader, writer = await asyncio.open_connection(ip, int(port))
            print(f"✅ {region.upper()}: Online connection established")
            
            # Store writer
            update_writers_for_region(region, online_writer=writer, key=key, iv=iv)
            
            # Send startup
            bytes_payload = bytes.fromhex(encrypted_startup)
            writer.write(bytes_payload)
            await writer.drain()
            
            # Listen for data
            while True:
                data = await reader.read(9999)
                if not data:
                    break
                    
                # Process incoming data if needed
                # ...
                
        except Exception as e:
            print(f"❌ {region.upper()}: Online connection error - {e}")
            update_writers_for_region(region, online_writer=None)
        
        await asyncio.sleep(5)  # Reconnect delay

async def handle_tcp_connection(ip, port, encrypted_startup, key, iv, 
                               Decode_GetLoginData, ready_event, region):
    """Handle whisper TCP connection for specific region"""
    while True:
        try:
            reader, writer = await asyncio.open_connection(ip, int(port))
            print(f"✅ {region.upper()}: Whisper connection established")
            
            # Store writer
            update_writers_for_region(region, whisper_writer=writer, key=key, iv=iv)
            
            # Send startup
            bytes_payload = bytes.fromhex(encrypted_startup)
            writer.write(bytes_payload)
            await writer.drain()
            ready_event.set()
            
            # Listen for data and process commands
            while True:
                data = await reader.read(9999)
                if not data:
                    break
                    
                # Process incoming messages
                # This is where chat commands are processed
                # ...
                
        except Exception as e:
            print(f"❌ {region.upper()}: Whisper connection error - {e}")
            update_writers_for_region(region, whisper_writer=None)
        
        await asyncio.sleep(5)  # Reconnect delay

async def main(uid, password, region="ind"):
    """Main login and connection function for each account"""
    print(f"🔄 Starting account: {uid} | Region: {region}")
    
    open_id, access_token = await get_access_token(uid, password, region)
    if not open_id or not access_token:
        print(f"❌ Invalid Account for {uid}")
        return None
    
    payload = await MajorLoginProto_Encode(open_id, access_token, region)
    MajorLoginResponse = await MajorLogin(payload)
    if not MajorLoginResponse:
        print(f"❌ Account banned or not registered: {uid}")
        return None
    
    Decode_MajorLogin = await MajorLogin_Decode(MajorLoginResponse)
    base_url = Decode_MajorLogin.url
    token = Decode_MajorLogin.token
    AccountUID = Decode_MajorLogin.account_uid
    print(f"✅ Account online: {AccountUID} | Region: {region}")
    
    key = Decode_MajorLogin.key
    iv = Decode_MajorLogin.iv
    timestamp = Decode_MajorLogin.timestamp
    
    GetLoginDataResponse = await GetLoginData(base_url, payload, token)
    if not GetLoginDataResponse:
        print(f"❌ GetLoginData failed for {uid}")
        return None
    
    Decode_GetLoginData = await GetLoginData_Decode(GetLoginDataResponse)
    Online_IP_Port = Decode_GetLoginData.Online_IP_Port
    AccountIP_Port = Decode_GetLoginData.AccountIP_Port
    online_ip, online_port = Online_IP_Port.split(":")
    account_ip, account_port = AccountIP_Port.split(":")
    
    encrypted_startup = await get_encrypted_startup(int(AccountUID), token, int(timestamp), key, iv)

    ready_event = asyncio.Event()
    
    # Start both connections
    task1 = asyncio.create_task(
        handle_tcp_connection(account_ip, account_port, encrypted_startup, key,
                              iv, Decode_GetLoginData, ready_event, region))
    
    await ready_event.wait()
    await asyncio.sleep(2)
    
    task2 = asyncio.create_task(
        handle_tcp_online_connection(online_ip, online_port, key, iv,
                                     encrypted_startup, region))
    
    return await asyncio.gather(task1, task2)

async def run_account(account):
    """Run a single account continuously"""
    uid = account['uid']
    password = account['password']
    region = account['region']
    
    while True:
        try:
            await main(uid, password, region)
        except Exception as e:
            print(f"❌ Error with {uid} ({region}): {e}")
            await asyncio.sleep(30)  # Wait before retry

async def run_all_accounts():
    """Run all accounts concurrently"""
    tasks = []
    for account in ACCOUNTS:
        task = asyncio.create_task(run_account(account))
        tasks.append(task)
        await asyncio.sleep(5)  # Stagger account startups
    
    await asyncio.gather(*tasks)
# =========================================================

# ===================== TELEGRAM BOT COMMANDS =====================
@bot.message_handler(commands=["start"])
def handle_start_command(message):
    """Start command with multi-region info"""
    user_id = message.from_user.id
    username = message.from_user.username or message.from_user.first_name
    chat = message.chat
    
    # Check channel verification
    if not verify_user_channels(message):
        return
    
    # Get connection stats
    stats = get_connected_stats()
    connected_regions = [region for region, data in stats.items() if data['connected']]
    
    help_text = f"""
<b>🔥 FREE FIRE BOT COMMANDS (MULTI-REGION)</b>

<b>🌍 AVAILABLE REGIONS:</b>
"""
    
    # Show region status
    for region, data in stats.items():
        status_emoji = "🟢" if data['connected'] else "🔴"
        accounts = data['accounts']
        help_text += f"{status_emoji} <b>{region.upper()}</b> - Accounts: {accounts}\n"
    
    help_text += f"""
<b>✅ CONNECTED: {len(connected_regions)} regions</b>

<b>📌 BASIC TEAM COMMANDS</b>
<b>/2 [REGION] [UID]</b> - CREATE 2-PLAYER TEAM
<b>/3 [REGION] [UID]</b> - CREATE 3-PLAYER TEAM 
<b>/4 [REGION] [UID]</b> - CREATE 4-PLAYER TEAM
<b>/5 [REGION] [UID]</b> - CREATE 5-PLAYER TEAM
<b>/6 [REGION] [UID]</b> - CREATE 6-PLAYER TEAM
<b>/join_tc [REGION] [CODE]</b> - JOIN SPECIFIC TEAM

<b>💣 SPAM FUNCTIONS</b>  
<b>/spam_inv [REGION] [UID]</b> - SEND MULTIPLE GROUP INVITES
<b>/spam_req [REGION] [UID]</b> - SEND MULTIPLE JOIN REQUESTS 
<b>/team [REGION] [UID]</b> - RAPID TEAM SWITCHING
<b>/lag [REGION] [CODE]</b> - TEAM CODE SPAM

<b>💃 DANCE COMMANDS</b>
<b>/dance [REGION] [TEAMCODE] [UID1] [UID2] ... [EMOTEID]</b> - SEND CUSTOM DANCE
<b>/evo_dance [REGION] [TEAMCODE] [UID1] [UID2] ... [REPEAT]</b> - SEND RANDOM EVOLUTION DANCE

<b>📊 STATUS</b>
<b>/status</b> - CHECK CONNECTED ACCOUNTS

<b>📝 IMPORTANT NOTES:</b>
<b>• REGION MUST BE SPECIFIED FOR ALL COMMANDS</b>
<b>• EXAMPLE: /evo_dance ind 1234567 7669969208 5</b>
<b>• DEFAULT REGION: ind (IF NOT SPECIFIED)</b>
    """
    
    bot.reply_to(message, help_text, parse_mode="HTML")

@bot.message_handler(commands=["status"])
def handle_status_command(message):
    """Show detailed connection status"""
    stats = get_connected_stats()
    total_connected = sum(1 for data in stats.values() if data['connected'])
    total_accounts = sum(data['accounts'] for data in stats.values())
    
    status_text = f"""
<b>📊 BOT STATUS REPORT</b>

<b>🌍 OVERALL CONNECTIONS:</b>
• Total Accounts: {total_accounts}
• Connected Now: {total_connected}
• Connection Rate: {round((total_connected/max(total_accounts,1))*100, 1)}%

<b>📡 REGION-WISE STATUS:</b>
"""
    
    for region, data in stats.items():
        status_emoji = "🟢" if data['connected'] else "🔴"
        region_name = region.upper().ljust(5)
        accounts_count = data['accounts']
        connected_status = "CONNECTED" if data['connected'] else "OFFLINE"
        
        if data['online_since']:
            online_time = (datetime.now() - data['online_since']).seconds
            online_str = f"{online_time//3600}h {(online_time%3600)//60}m"
        else:
            online_str = "N/A"
        
        status_text += f"{status_emoji} <b>{region_name}</b> | Accounts: {accounts_count} | Status: {connected_status} | Uptime: {online_str}\n"
    
    # Connected regions list
    connected_list = [r.upper() for r, d in stats.items() if d['connected']]
    disconnected_list = [r.upper() for r, d in stats.items() if not d['connected']]
    
    status_text += f"""
    
<b>✅ CONNECTED ({len(connected_list)}):</b> {', '.join(connected_list) if connected_list else 'None'}
<b>❌ OFFLINE ({len(disconnected_list)}):</b> {', '.join(disconnected_list) if disconnected_list else 'None'}

<b>🔄 LAST UPDATED:</b> {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}

<b>ℹ️ COMMAND FORMAT:</b>
<code>/command [region] [parameters]</code>
<b>EXAMPLE:</b> <code>/evo_dance ind 1234567 7669969208 5</code>
"""
    
    bot.reply_to(message, status_text, parse_mode="HTML")

@bot.message_handler(commands=["2", "3", "4", "5", "6"])
def handle_team_command(message):
    """Team creation commands with region support"""
    global BOT_BUSY, CURRENT_OPERATION
    
    # Check channel verification
    if not verify_user_channels(message):
        return
    
    # Parse region and parameters
    region, parsed = parse_region_command(message.text)
    if not region or not parsed:
        bot.reply_to(message, 
            "<b>⚠️ INVALID FORMAT</b>\n"
            "<b>USAGE: /2 [REGION] [UID]</b>\n"
            "<b>EXAMPLE: /2 ind 7669969208</b>\n"
            "<b>AVAILABLE REGIONS: " + ", ".join(REGION_PREFIXES.keys()) + "</b>",
            parse_mode="HTML")
        return
    
    command = parsed["command"]
    params = parsed["params"]
    
    if len(params) < 1:
        bot.reply_to(message,
            f"<b>⚠️ MISSING UID</b>\n"
            f"<b>USAGE: {command} [REGION] [UID]</b>\n"
            f"<b>EXAMPLE: {command} ind 7669969208</b>",
            parse_mode="HTML")
        return
    
    # Check verification requirements
    if not check_verification_requirements(message, region):
        return
    
    uid = params[0]
    
    # Validate UID
    if not uid.isdigit() or len(uid) < 8 or len(uid) > 11:
        bot.reply_to(message,
            "<b>❌ INVALID UID</b>\n"
            "<b>• MUST BE 8-11 DIGITS</b>\n"
            "<b>• EXAMPLE: 7669969208</b>",
            parse_mode="HTML")
        return
    
    # Check if region is connected
    if not is_region_connected(region):
        bot.reply_to(message,
            f"<b>❌ REGION OFFLINE</b>\n"
            f"<b>Region: {region.upper()}</b>\n"
            f"<b>Status: Not connected</b>\n"
            f"<b>Use /status to check connections</b>",
            parse_mode="HTML")
        return
    
    # Check if bot is busy
    if BOT_BUSY:
        bot.reply_to(message,
            f"<b>⏳ BOT IS BUSY</b>\n"
            f"<b>CURRENTLY RUNNING: {CURRENT_OPERATION}</b>\n"
            f"<b>PLEASE WAIT FOR COMPLETION</b>",
            parse_mode="HTML")
        return
    
    # Get writers for this region
    online_writer, whisper_writer, key, iv = get_writers_for_region(region)
    
    if not all([whisper_writer, online_writer, key, iv]):
        bot.reply_to(message,
            f"<b>⚠️ CONNECTION ERROR</b>\n"
            f"<b>Region: {region.upper()}</b>\n"
            f"<b>BOT NOT CONNECTED TO FREE FIRE</b>",
            parse_mode="HTML")
        return
    
    team_size = int(command[1:]) - 1
    masked_uid = f"{uid[:5]}...{uid[-3:]}" if len(uid) > 8 else uid
    
    BOT_BUSY = True
    CURRENT_OPERATION = f"{team_size+1}-PLAYER TEAM ({region.upper()})"
    
    processing_msg = bot.reply_to(
        message, 
        f"<b>🔄 CREATING {team_size+1}-PLAYER TEAM</b>\n"
        f"<b>• Region: {region.upper()}</b>\n"
        f"<b>• For UID: {masked_uid}</b>\n"
        f"<b>• Please wait...</b>",
        parse_mode="HTML")
    
    # Run async function
    asyncio.run_coroutine_threadsafe(
        handle_group_invite_region(int(uid), team_size, message.chat.id,
                                  processing_msg.message_id, online_writer,
                                  whisper_writer, key, iv, region),
        EVENT_LOOP)

async def handle_group_invite_region(target_uid, team_size, chat_id, msg_id, 
                                    online_writer, whisper_writer, key, iv, region):
    """Handle group invite with region-specific writers"""
    global BOT_BUSY, CURRENT_OPERATION
    
    try:
        uid_str = str(target_uid)
        masked_uid = f"{uid_str[:5]}...{uid_str[-3:]}" if len(uid_str) > 8 else uid_str
        team_count = team_size + 1
        
        # Update message
        bot.edit_message_text(
            chat_id=chat_id,
            message_id=msg_id,
            text=f"<b>🔄 STARTING {team_count}-PLAYER TEAM</b>\n"
                 f"<b>• Region: {region.upper()}</b>\n"
                 f"<b>• For: {masked_uid}</b>\n"
                 f"<b>• Status: Creating group...</b>",
            parse_mode="HTML")
        
        await create_group(key, iv, online_writer)
        await asyncio.sleep(0.5)
        
        bot.edit_message_text(
            chat_id=chat_id,
            message_id=msg_id,
            text=f"<b>🔄 CONFIGURING TEAM</b>\n"
                 f"<b>• Region: {region.upper()}</b>\n"
                 f"<b>• For: {masked_uid}</b>\n"
                 f"<b>• Status: Setting {team_count}-player mode...</b>",
            parse_mode="HTML")
        
        await modify_team_player(str(team_size), key, iv, online_writer)
        await asyncio.sleep(0.3)
        
        bot.edit_message_text(
            chat_id=chat_id,
            message_id=msg_id,
            text=f"<b>📩 INVITATION SENT!</b>\n"
                 f"<b>• Region: {region.upper()}</b>\n"
                 f"<b>• To: {masked_uid}</b>\n"
                 f"<b>• Team Size: {team_count}</b>\n"
                 f"<b>• Expires in: 8 seconds</b>",
            parse_mode="HTML")
        
        await invite_target(target_uid, key, iv, online_writer)
        
        # Countdown
        for remaining in [7, 6, 5, 4, 3, 2, 1]:
            await asyncio.sleep(1)
            bot.edit_message_text(
                chat_id=chat_id,
                message_id=msg_id,
                text=f"<b>⏳ INVITATION ACTIVE</b>\n"
                     f"<b>• Region: {region.upper()}</b>\n"
                     f"<b>• To: {masked_uid}</b>\n"
                     f"<b>• Expires in: {remaining} seconds</b>\n"
                     f"<b>• Accept quickly!</b>",
                parse_mode="HTML")
        
        await left_group(key, iv, online_writer)
        await asyncio.sleep(1)
        
        bot.edit_message_text(
            chat_id=chat_id,
            message_id=msg_id,
            text=f"<b>⌛ INVITATION EXPIRED</b>\n"
                 f"<b>• Region: {region.upper()}</b>\n"
                 f"<b>• To: {masked_uid}</b>\n"
                 f"<b>• Team Size: {team_count}</b>\n"
                 f"<b>• Duration: 8 seconds</b>\n"
                 f"<b>• Send new invite if needed</b>",
            parse_mode="HTML")
        
    except Exception as e:
        try:
            await left_group(key, iv, online_writer)
        except:
            pass
        
        bot.edit_message_text(
            chat_id=chat_id,
            message_id=msg_id,
            text=f"<b>❌ FAILED</b>\n"
                 f"<b>• Region: {region.upper()}</b>\n"
                 f"<b>• For: {masked_uid}</b>\n"
                 f"<b>• Error: {str(e)[:50]}</b>\n"
                 f"<b>• Try again or check UID</b>",
            parse_mode="HTML")
    finally:
        BOT_BUSY = False
        CURRENT_OPERATION = None
# =========================================================

# ===================== DANCE AND SPAM COMMANDS =====================
@bot.message_handler(commands=["evo_dance"])
def handle_evo_dance_command(message):
    """Evolution dance command with region support"""
    global BOT_BUSY, CURRENT_OPERATION
    
    # Check channel verification
    if not verify_user_channels(message):
        return
    
    # Parse region and parameters
    region, parsed = parse_region_command(message.text)
    if not region or not parsed:
        bot.reply_to(message,
            "<b>⚠️ INVALID FORMAT</b>\n"
            "<b>USAGE: /evo_dance [REGION] [TEAMCODE] [UID1] [UID2] ... [REPEAT]</b>\n"
            "<b>EXAMPLE: /evo_dance ind 1234567 7669969208 5</b>\n"
            "<b>AVAILABLE REGIONS: " + ", ".join(REGION_PREFIXES.keys()) + "</b>",
            parse_mode="HTML")
        return
    
    params = parsed["params"]
    
    if len(params) < 2:
        bot.reply_to(message,
            "<b>⚠️ INSUFFICIENT PARAMETERS</b>\n"
            "<b>Minimum: /evo_dance [REGION] [TEAMCODE] [UID1]</b>",
            parse_mode="HTML")
        return
    
    # Check verification requirements
    if not check_verification_requirements(message, region):
        return
    
    # Check if region is connected
    if not is_region_connected(region):
        bot.reply_to(message,
            f"<b>❌ REGION OFFLINE</b>\n"
            f"<b>Region: {region.upper()}</b>\n"
            f"<b>Status: Not connected</b>\n"
            f"<b>Use /status to check connections</b>",
            parse_mode="HTML")
        return
    
    # Check if bot is busy
    if BOT_BUSY:
        bot.reply_to(message,
            f"<b>⏳ BOT IS BUSY</b>\n"
            f"<b>CURRENTLY RUNNING: {CURRENT_OPERATION}</b>\n"
            f"<b>PLEASE WAIT FOR COMPLETION</b>",
            parse_mode="HTML")
        return
    
    # Parse parameters
    team_code = params[0]
    
    # Check for repeat count
    repeat_count = 1
    if len(params) > 1 and params[-1].isdigit() and 1 <= int(params[-1]) <= 10:
        repeat_count = int(params[-1])
        uids = params[1:-1]
    else:
        uids = params[1:]
    
    if len(uids) < 1:
        bot.reply_to(message,
            "<b>❌ NEED AT LEAST 1 UID</b>\n"
            "<b>EXAMPLE: /evo_dance ind 1234567 7669969208</b>",
            parse_mode="HTML")
        return
    
    # Validate team code
    if not team_code.isdigit() or len(team_code) != 7:
        bot.reply_to(message,
            f"<b>❌ INVALID TEAM CODE</b>\n"
            f"<b>Code: {team_code}</b>\n"
            "<b>• MUST BE 7 DIGITS</b>\n"
            "<b>• EXAMPLE: 1234567</b>",
            parse_mode="HTML")
        return
    
    # Validate UIDs
    for uid in uids:
        if not uid.isdigit() or len(uid) < 8 or len(uid) > 11:
            bot.reply_to(message,
                f"<b>❌ INVALID UID</b>\n"
                f"<b>UID: {uid}</b>\n"
                "<b>• MUST BE 8-11 DIGITS</b>",
                parse_mode="HTML")
            return
    
    # Get writers for this region
    online_writer, whisper_writer, key, iv = get_writers_for_region(region)
    
    if not all([online_writer, key, iv]):
        bot.reply_to(message,
            f"<b>⚠️ CONNECTION ERROR</b>\n"
            f"<b>Region: {region.upper()}</b>\n"
            f"<b>BOT NOT CONNECTED TO FREE FIRE</b>",
            parse_mode="HTML")
        return
    
    BOT_BUSY = True
    CURRENT_OPERATION = f"EVOLUTION DANCE ({region.upper()})"
    
    # Create UIDs display
    uids_display = ", ".join([f"{uid[:4]}...{uid[-3:]}" for uid in uids])
    
    status_msg = bot.reply_to(message,
        f"<b>🎭 STARTING EVOLUTION DANCE</b>\n"
        f"<b>• Region: {region.upper()}</b>\n"
        f"<b>• Team Code: {team_code}</b>\n"
        f"<b>• Targets: {len(uids)} players</b>\n"
        f"<b>• Repeats: {repeat_count}</b>\n"
        f"<b>• Status: Joining team...</b>",
        parse_mode="HTML")
    
    # Run async function
    asyncio.run_coroutine_threadsafe(
        perform_evo_dance_region(team_code, uids, repeat_count, chat_id,
                               status_msg.message_id, online_writer,
                               key, iv, region),
        EVENT_LOOP)

async def perform_evo_dance_region(team_code, uids, repeat_count, chat_id, msg_id,
                                 online_writer, key, iv, region):
    """Perform evolution dance with region support"""
    global BOT_BUSY, CURRENT_OPERATION
    
    try:
        # Step 1: Join team
        bot.edit_message_text(
            chat_id=chat_id,
            message_id=msg_id,
            text=f"<b>🔄 JOINING TEAM...</b>\n"
                 f"<b>• Region: {region.upper()}</b>\n"
                 f"<b>• Code: {team_code}</b>",
            parse_mode="HTML"
        )
        
        await join_teamcode(team_code, key, iv, online_writer)
        await asyncio.sleep(1)
        
        # Step 2: Send evolution dances
        total_sent = 0
        emotes_sent = []
        
        for repeat in range(repeat_count):
            # Get random evolution emote
            random_emote = get_random_emotes()
            emotes_sent.append(random_emote)
            
            # Update status with current repeat
            bot.edit_message_text(
                chat_id=chat_id,
                message_id=msg_id,
                text=f"<b>🎭 SENDING EVOLUTION DANCE</b>\n"
                     f"<b>• Region: {region.upper()}</b>\n"
                     f"<b>• Progress: {repeat + 1}/{repeat_count}</b>\n"
                     f"<b>• Targets: {len(uids)} players</b>\n"
                     f"<b>• Current Emote: {random_emote}</b>",
                parse_mode="HTML"
            )
            
            # Send to all UIDs simultaneously
            tasks = []
            for uid in uids:
                tasks.append(emote_send(int(uid), random_emote, key, iv, online_writer))
                total_sent += 1
            
            await asyncio.gather(*tasks)
            
            # 7.5 second delay between repeats (evolution dance duration)
            if repeat < repeat_count - 1:
                await asyncio.sleep(7.5)
        
        await asyncio.sleep(0.5)
        
        # Step 3: Leave group
        bot.edit_message_text(
            chat_id=chat_id,
            message_id=msg_id,
            text=f"<b>🚪 LEAVING GROUP...</b>\n"
                 f"<b>• Region: {region.upper()}</b>",
            parse_mode="HTML"
        )
        
        await left_group(key, iv, online_writer)
        await asyncio.sleep(0.5)
        
        # Success message
        emotes_display = ", ".join([str(e) for e in emotes_sent[:3]])
        if len(emotes_sent) > 3:
            emotes_display += f" ... (+{len(emotes_sent)-3} more)"
        
        if repeat_count > 1:
            result_text = (
                f"<b>✅ EVOLUTION DANCE COMPLETE!</b>\n"
                f"<b>• Region: {region.upper()}</b>\n"
                f"<b>• Team Code: {team_code}</b>\n"
                f"<b>• Targets: {len(uids)} players</b>\n"
                f"<b>• Repeats: {repeat_count}</b>\n"
                f"<b>• Total Emotes: {total_sent}</b>\n"
                f"<b>• Emotes Used: {emotes_display}</b>\n"
                f"<b>• Status: Joined → Danced → Left</b>"
            )
        else:
            result_text = (
                f"<b>✅ EVOLUTION DANCE COMPLETE!</b>\n"
                f"<b>• Region: {region.upper()}</b>\n"
                f"<b>• Team Code: {team_code}</b>\n"
                f"<b>• Targets: {len(uids)} players</b>\n"
                f"<b>• Emote ID: {emotes_sent[0]}</b>\n"
                f"<b>• Status: Joined → Danced → Left</b>"
            )
        
        bot.edit_message_text(
            chat_id=chat_id,
            message_id=msg_id,
            text=result_text,
            parse_mode="HTML"
        )
        
    except Exception as e:
        # Try to leave group even if error occurs
        try:
            await left_group(key, iv, online_writer)
        except:
            pass
        
        bot.edit_message_text(
            chat_id=chat_id,
            message_id=msg_id,
            text=f"<b>❌ EVOLUTION DANCE FAILED</b>\n"
                 f"<b>• Region: {region.upper()}</b>\n"
                 f"<b>• Error: {str(e)[:80]}</b>",
            parse_mode="HTML"
        )
    finally:
        BOT_BUSY = False
        CURRENT_OPERATION = None

@bot.message_handler(commands=["dance"])
def handle_dance_command(message):
    """Custom dance command with region support"""
    global BOT_BUSY, CURRENT_OPERATION
    
    # Check channel verification
    if not verify_user_channels(message):
        return
    
    # Parse region and parameters
    region, parsed = parse_region_command(message.text)
    if not region or not parsed:
        bot.reply_to(message,
            "<b>⚠️ INVALID FORMAT</b>\n"
            "<b>USAGE: /dance [REGION] [TEAMCODE] [UID1] [UID2] ... [EMOTEID]</b>\n"
            "<b>EXAMPLE: /dance ind 1234567 7669969208 909000063</b>",
            parse_mode="HTML")
        return
    
    params = parsed["params"]
    
    if len(params) < 3:
        bot.reply_to(message,
            "<b>⚠️ INSUFFICIENT PARAMETERS</b>\n"
            "<b>Minimum: /dance [REGION] [TEAMCODE] [UID1] [EMOTEID]</b>",
            parse_mode="HTML")
        return
    
    # Check verification requirements
    if not check_verification_requirements(message, region):
        return
    
    # Check if region is connected
    if not is_region_connected(region):
        bot.reply_to(message,
            f"<b>❌ REGION OFFLINE</b>\n"
            f"<b>Region: {region.upper()}</b>\n"
            f"<b>Status: Not connected</b>\n"
            f"<b>Use /status to check connections</b>",
            parse_mode="HTML")
        return
    
    # Check if bot is busy
    if BOT_BUSY:
        bot.reply_to(message,
            f"<b>⏳ BOT IS BUSY</b>\n"
            f"<b>CURRENTLY RUNNING: {CURRENT_OPERATION}</b>\n"
            f"<b>PLEASE WAIT FOR COMPLETION</b>",
            parse_mode="HTML")
        return
    
    # Parse parameters
    team_code = params[0]
    emote_id = params[-1]
    
    # Get UIDs (everything between teamcode and emoteid)
    uids = params[1:-1]
    
    if len(uids) < 1:
        bot.reply_to(message,
            "<b>❌ NEED AT LEAST 1 UID</b>\n"
            "<b>EXAMPLE: /dance ind 1234567 7669969208 909000063</b>",
            parse_mode="HTML")
        return
    
    # Validate parameters
    if not team_code.isdigit() or len(team_code) != 7:
        bot.reply_to(message,
            f"<b>❌ INVALID TEAM CODE</b>\n"
            f"<b>Code: {team_code}</b>\n"
            "<b>• MUST BE 7 DIGITS</b>\n"
            "<b>• EXAMPLE: 1234567</b>",
            parse_mode="HTML")
        return
    
    if not emote_id.isdigit() or len(emote_id) != 9:
        bot.reply_to(message,
            f"<b>❌ INVALID EMOTE ID</b>\n"
            f"<b>Emote: {emote_id}</b>\n"
            "<b>• MUST BE 9 DIGITS</b>\n"
            "<b>• EXAMPLE: 909000063</b>",
            parse_mode="HTML")
        return
    
    for uid in uids:
        if not uid.isdigit() or len(uid) < 8 or len(uid) > 11:
            bot.reply_to(message,
                f"<b>❌ INVALID UID</b>\n"
                f"<b>UID: {uid}</b>\n"
                "<b>• MUST BE 8-11 DIGITS</b>",
                parse_mode="HTML")
            return
    
    # Get writers for this region
    online_writer, whisper_writer, key, iv = get_writers_for_region(region)
    
    if not all([online_writer, key, iv]):
        bot.reply_to(message,
            f"<b>⚠️ CONNECTION ERROR</b>\n"
            f"<b>Region: {region.upper()}</b>\n"
            f"<b>BOT NOT CONNECTED TO FREE FIRE</b>",
            parse_mode="HTML")
        return
    
    BOT_BUSY = True
    CURRENT_OPERATION = f"DANCE EMOTE ({region.upper()})"
    
    # Create UIDs display
    uids_display = ", ".join([f"{uid[:4]}...{uid[-3:]}" for uid in uids])
    
    status_msg = bot.reply_to(message,
        f"<b>💃 STARTING DANCE EMOTE</b>\n"
        f"<b>• Region: {region.upper()}</b>\n"
        f"<b>• Team Code: {team_code}</b>\n"
        f"<b>• Targets: {len(uids)} players</b>\n"
        f"<b>• Emote ID: {emote_id}</b>\n"
        f"<b>• Status: Joining team...</b>",
        parse_mode="HTML")
    
    # Run async function (similar to evo_dance but with specific emote)
    asyncio.run_coroutine_threadsafe(
        perform_dance_region(team_code, uids, int(emote_id), chat_id,
                           status_msg.message_id, online_writer,
                           key, iv, region),
        EVENT_LOOP)

async def perform_dance_region(team_code, uids, emote_id, chat_id, msg_id,
                             online_writer, key, iv, region):
    """Perform custom dance with region support"""
    global BOT_BUSY, CURRENT_OPERATION
    
    try:
        # Similar to evo_dance but with specific emote
        # Join team
        await join_teamcode(team_code, key, iv, online_writer)
        await asyncio.sleep(1)
        
        # Send emote to all UIDs
        tasks = []
        for uid in uids:
            tasks.append(emote_send(int(uid), emote_id, key, iv, online_writer))
        
        await asyncio.gather(*tasks)
        await asyncio.sleep(0.5)
        
        # Leave group
        await left_group(key, iv, online_writer)
        
        # Success message
        bot.edit_message_text(
            chat_id=chat_id,
            message_id=msg_id,
            text=f"<b>✅ DANCE EMOTE COMPLETE!</b>\n"
                 f"<b>• Region: {region.upper()}</b>\n"
                 f"<b>• Team Code: {team_code}</b>\n"
                 f"<b>• Targets: {len(uids)} players</b>\n"
                 f"<b>• Emote ID: {emote_id}</b>\n"
                 f"<b>• Status: Success</b>",
            parse_mode="HTML"
        )
        
    except Exception as e:
        try:
            await left_group(key, iv, online_writer)
        except:
            pass
        
        bot.edit_message_text(
            chat_id=chat_id,
            message_id=msg_id,
            text=f"<b>❌ DANCE FAILED</b>\n"
                 f"<b>• Region: {region.upper()}</b>\n"
                 f"<b>• Error: {str(e)[:80]}</b>",
            parse_mode="HTML"
        )
    finally:
        BOT_BUSY = False
        CURRENT_OPERATION = None
# =========================================================

# ===================== OTHER COMMANDS =====================
@bot.message_handler(commands=["join_tc"])
def handle_join_tc_command(message):
    """Join team code command with region support"""
    global BOT_BUSY, CURRENT_OPERATION
    
    if BOT_BUSY:
        bot.reply_to(message,
            f"<b>⏳ BOT IS BUSY</b>\n"
            f"<b>CURRENTLY RUNNING: {CURRENT_OPERATION}</b>\n"
            f"<b>PLEASE WAIT FOR COMPLETION</b>",
            parse_mode="HTML")
        return
    
    # Check channel verification
    if not verify_user_channels(message):
        return
    
    # Parse region and parameters
    region, parsed = parse_region_command(message.text)
    if not region or not parsed:
        bot.reply_to(message,
            "<b>⚠️ INVALID FORMAT</b>\n"
            "<b>USAGE: /join_tc [REGION] [TEAMCODE]</b>\n"
            "<b>EXAMPLE: /join_tc ind 1234567</b>",
            parse_mode="HTML")
        return
    
    params = parsed["params"]
    
    if len(params) < 1:
        bot.reply_to(message,
            "<b>⚠️ MISSING TEAM CODE</b>\n"
            "<b>USAGE: /join_tc [REGION] [TEAMCODE]</b>\n"
            "<b>EXAMPLE: /join_tc ind 1234567</b>",
            parse_mode="HTML")
        return
    
    # Check verification requirements
    if not check_verification_requirements(message, region):
        return
    
    team_code = params[0]
    
    # Validate team code
    if not team_code.isdigit() or len(team_code) != 7:
        bot.reply_to(message,
            "<b>❌ INVALID TEAM CODE</b>\n"
            "<b>• MUST BE 7 DIGITS</b>\n"
            "<b>• EXAMPLE: 1234567</b>",
            parse_mode="HTML")
        return
    
    # Check if region is connected
    if not is_region_connected(region):
        bot.reply_to(message,
            f"<b>❌ REGION OFFLINE</b>\n"
            f"<b>Region: {region.upper()}</b>\n"
            f"<b>Status: Not connected</b>\n"
            f"<b>Use /status to check connections</b>",
            parse_mode="HTML")
        return
    
    # Get writers for this region
    online_writer, whisper_writer, key, iv = get_writers_for_region(region)
    
    if not all([online_writer, key, iv]):
        bot.reply_to(message,
            f"<b>⚠️ CONNECTION ERROR</b>\n"
            f"<b>Region: {region.upper()}</b>\n"
            f"<b>BOT NOT CONNECTED TO FREE FIRE</b>",
            parse_mode="HTML")
        return
    
    BOT_BUSY = True
    CURRENT_OPERATION = f"JOIN TEAM ({region.upper()})"
    
    status_msg = bot.reply_to(message,
        f"<b>🔍 ATTEMPTING TO JOIN TEAM</b>\n"
        f"<b>• Region: {region.upper()}</b>\n"
        f"<b>• Code: {team_code}</b>\n"
        f"<b>• Status: Joining...</b>",
        parse_mode="HTML")
    
    async def join_and_notify():
        global BOT_BUSY, CURRENT_OPERATION
        try:
            await join_teamcode(team_code, key, iv, online_writer)
            bot.edit_message_text(
                chat_id=message.chat.id,
                message_id=status_msg.message_id,
                text=f"<b>✅ JOINED TEAM SUCCESSFULLY</b>\n"
                     f"<b>• Region: {region.upper()}</b>\n"
                     f"<b>• Code: {team_code}</b>",
                parse_mode="HTML")
        except Exception as e:
            bot.edit_message_text(
                chat_id=message.chat.id,
                message_id=status_msg.message_id,
                text=f"<b>❌ FAILED TO JOIN TEAM</b>\n"
                     f"<b>• Region: {region.upper()}</b>\n"
                     f"<b>• Code: {team_code}</b>\n"
                     f"<b>• Error: {str(e)[:50]}</b>",
                parse_mode="HTML")
        finally:
            BOT_BUSY = False
            CURRENT_OPERATION = None
    
    asyncio.run_coroutine_threadsafe(join_and_notify(), EVENT_LOOP)

# Add similar handlers for other commands:
# - /spam_inv
# - /spam_req
# - /lag
# - /team
# - /check
# - /info
# - etc.

@bot.message_handler(commands=["check"])
def handle_check_channels(message):
    """Manual channel verification check"""
    user_id = message.from_user.id
    username = message.from_user.username or message.from_user.first_name
    
    membership_status = check_all_channel_memberships(user_id)
    all_joined = all(membership_status.values())
    
    if all_joined:
        save_channel_verified(user_id)
        bot.reply_to(
            message,
            "<b>✅ VERIFICATION SUCCESSFUL!</b>\n\n"
            "<b>ALL CHANNELS JOINED</b>\n"
            "<b>YOU CAN USE ALL COMMANDS NOW</b>",
            parse_mode="HTML"
        )
    else:
        missing = [name for name, joined in membership_status.items() if not joined]
        missing_text = "\n".join([f"❌ {name}" for name in missing])
        
        markup = create_channel_verification_keyboard(missing)
        
        bot.reply_to(
            message,
            f"<b>⚠️ VERIFICATION INCOMPLETE</b>\n\n"
            f"<b>MISSING CHANNELS:</b>\n{missing_text}\n\n"
            f"<b>JOIN ALL CHANNELS AND TRY AGAIN</b>",
            parse_mode="HTML",
            reply_markup=markup
        )

@bot.message_handler(commands=["verifyboton"])
def handle_verifyon_command(message):
    """Enable VPLink verification for a group"""
    user_id = message.from_user.id
    
    if str(user_id) != OWNER_ID:
        bot.reply_to(message, "<b>🚫 ONLY OWNER CAN USE THIS COMMAND</b>", parse_mode="HTML")
        return
    
    parts = message.text.split()
    if len(parts) < 2:
        bot.reply_to(
            message,
            "<b>⚠️ USAGE: /verifyboton [GROUP_ID]</b>\n\n"
            "<b>FORWARD A MESSAGE FROM GROUP TO @userinfobot TO GET GROUP ID</b>",
            parse_mode="HTML"
        )
        return
    
    try:
        group_id = int(parts[1])
        save_group_verification_setting(group_id, True)
        
        bot.reply_to(
            message,
            f"<b>✅ VERIFICATION ENABLED</b>\n\n"
            f"<b>GROUP ID: {group_id}</b>\n"
            f"<b>STATUS: VPLink Verification Required</b>",
            parse_mode="HTML"
        )
        
    except ValueError:
        bot.reply_to(message, "<b>❌ INVALID GROUP ID</b>", parse_mode="HTML")

@bot.message_handler(commands=["verifybotoff"])
def handle_verifyoff_command(message):
    """Disable VPLink verification for a group"""
    user_id = message.from_user.id
    
    if str(user_id) != OWNER_ID:
        bot.reply_to(message, "<b>🚫 ONLY OWNER CAN USE THIS COMMAND</b>", parse_mode="HTML")
        return
    
    parts = message.text.split()
    if len(parts) < 2:
        bot.reply_to(
            message,
            "<b>⚠️ USAGE: /verifybotoff [GROUP_ID]</b>\n\n"
            "<b>FORWARD A MESSAGE FROM GROUP TO @userinfobot TO GET GROUP ID</b>",
            parse_mode="HTML"
        )
        return
    
    try:
        group_id = int(parts[1])
        save_group_verification_setting(group_id, False)
        
        bot.reply_to(
            message,
            f"<b>✅ VERIFICATION DISABLED</b>\n\n"
            f"<b>GROUP ID: {group_id}</b>\n"
            f"<b>STATUS: No Verification Required</b>",
            parse_mode="HTML"
        )
        
    except ValueError:
        bot.reply_to(message, "<b>❌ INVALID GROUP ID</b>", parse_mode="HTML")

# ===================== MAIN EXECUTION =====================
@app.route('/')
def index():
    return 'Bot is running!'

def run_async_loop(loop):
    asyncio.set_event_loop(loop)
    loop.run_forever()

if __name__ == '__main__':
    # Load accounts
    ACCOUNTS = load_all_accounts()
    
    if not ACCOUNTS:
        print("❌ No accounts loaded. Please check accounts.txt")
        exit(1)
    
    print(f"✅ Loaded {len(ACCOUNTS)} accounts")
    
    # Create event loop
    EVENT_LOOP = asyncio.new_event_loop()
    
    # Start async loop in separate thread
    async_thread = Thread(target=run_async_loop, args=(EVENT_LOOP,), daemon=True)
    async_thread.start()
    
    # Start all accounts in background
    def start_accounts():
        asyncio.run_coroutine_threadsafe(run_all_accounts(), EVENT_LOOP)
    
    accounts_thread = Thread(target=start_accounts, daemon=True)
    accounts_thread.start()
    
    print("🚀 Starting Telegram bot...")
    
    # Start Flask app in separate thread
    flask_thread = Thread(target=lambda: app.run(
        host='0.0.0.0', 
        port=8080, 
        debug=False, 
        use_reloader=False
    ), daemon=True)
    flask_thread.start()
    
    # Start bot polling
    print("🤖 Bot is now running!")
    bot.infinity_polling()