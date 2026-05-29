import base64
import psutil
from dataclasses import dataclass
import json
import socket
import sys
import threading
import time
import random
import os
import ctypes
import re
import string
from colorama import Fore, init
from threading import Thread, Lock
import requests
import urllib3
import platform
from datetime import datetime
import logging

# ==================== CONSOLE TITLE (Termux uchun tuzatilgan) ====================
if platform.system() == "Windows":
    Title = ctypes.windll.kernel32.SetConsoleTitleW
else:
    def Title(text):
        pass  # Android/Termux/Linux da ishlamaydi, shuning uchun pass
# ========================================================

# ==================== DEBUG LOGGING ====================
logging.basicConfig(
    level=logging.DEBUG,
    format='%(asctime)s | %(levelname)s | %(message)s',
    handlers=[
        logging.FileHandler(f"debug_log_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt", encoding='utf-8'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)
# =======================================================

urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

def semi():
    letters = string.ascii_lowercase
    digits = string.digits
    part1 = ''.join(random.choices(letters, k=2))
    separator = random.choice(['.', '_'])
    last_char = random.choice(letters + digits)
    return f"{part1}{separator}{last_char}"

@dataclass
class UserAgentComponents:
    device: str
    os: str
    os_version: str
    webkit_version: str
    safari_version: str
    mobile_component: str = ""
    is_mobile: bool = True

@dataclass
class InstagramComponents:
    version: str
    device: str
    android_version: str
    dpi: str
    resolution: str
    device_id: str
    build_id: str
    session_id: str
    phone_id: str
    language: str
    locale: str

class UserAgentGenerator:
    def __init__(self):
        self.devices = {
            'apple_mobile': ['iPhone', 'iPhone SE', 'iPhone 8', 'iPhone 8 Plus', 'iPhone X', 'iPhone 11', 'iPhone 12', 'iPhone 13', 'iPhone 14', 'iPhone 15', 'iPod Touch'],
            'apple_tablet': ['iPad', 'iPad Air', 'iPad Pro', 'iPad Mini'],
            'apple_desktop': ['Macintosh'],
            'android_mobile': ['Samsung Galaxy S8', 'Samsung Galaxy S9', 'Samsung Galaxy S10', 'Samsung Galaxy S20', 'Samsung Galaxy S21', 'Samsung Galaxy S22', 'Samsung Galaxy S23', 'Google Pixel 3', 'Google Pixel 4', 'Google Pixel 5', 'Google Pixel 6', 'Google Pixel 7', 'OnePlus 8', 'OnePlus 9', 'OnePlus 10', 'OnePlus Nord', 'Xiaomi Mi 10', 'Xiaomi Mi 11', 'Xiaomi Redmi Note 10', 'Huawei P30', 'Huawei P40', 'Huawei Mate 40'],
            'android_tablet': ['Samsung Galaxy Tab S6', 'Samsung Galaxy Tab S7', 'Samsung Galaxy Tab S8', 'Amazon Kindle Fire', 'Amazon Fire HD 8', 'Amazon Fire HD 10'],
            'windows_desktop': ['Windows NT 10.0', 'Windows NT 6.3', 'Windows NT 6.2'],
            'linux_desktop': ['X11; Linux x86_64', 'X11; Ubuntu; Linux x86_64', 'X11; Fedora; Linux x86_64']
        }

        self.os_versions = {
            'ios': [(f"{major}_{minor}" if minor != 0 else f"{major}") for major in range(14, 18) for minor in range(0, 5)],
            'macos': ['10_15', '11_0', '12_0', '12_1', '12_2', '12_3', '12_4', '13_0', '13_1', '13_2', '13_3', '13_4', '14_0'],
            'android': [f"{major}.{minor}" for major in range(9, 14) for minor in range(0, 5)],
            'windows': ['10.0', '6.3', '6.2'],
            'linux': ['', 'Ubuntu', 'Fedora']
        }

        self.webkit_versions = {
            'apple': ['605.1.15', '606.1.36', '607.1.40', '608.1.38'],
            'android': ['537.36'],
            'desktop': ['537.36', '605.1.15']
        }

        self.safari_versions = {
            'mobile': ['16.0', '16.1', '16.2', '16.3', '16.4', '16.5', '16.6', '17.0', '17.1', '17.2', '17.3'],
            'desktop': ['15.6', '16.0', '16.1', '16.2', '16.3', '16.4', '16.5', '17.0', '17.1', '17.2']
        }

    def _select_platform(self):
        return random.choices(['mobile', 'tablet', 'desktop'], weights=[60, 20, 20], k=1)[0]

    def _generate_apple_components(self, device_type):
        if device_type == 'mobile':
            device = random.choice(self.devices['apple_mobile'])
            os = 'iPhone OS'
            os_version = random.choice(self.os_versions['ios'])
            mobile = f"Mobile/{random.choice(['15E148', '15E216', '15E302'])}"
        elif device_type == 'tablet':
            device = random.choice(self.devices['apple_tablet'])
            os = 'CPU OS'
            os_version = random.choice(self.os_versions['ios'])
            mobile = f"Mobile/{random.choice(['15E148', '15E216'])}"
        else:
            device = random.choice(self.devices['apple_desktop'])
            os = 'Macintosh'
            os_version = random.choice(self.os_versions['macos'])
            mobile = ""

        return UserAgentComponents(
            device=device,
            os=os,
            os_version=os_version,
            webkit_version=random.choice(self.webkit_versions['apple']),
            safari_version=random.choice(self.safari_versions['mobile' if device_type != 'desktop' else 'desktop']),
            mobile_component=mobile,
            is_mobile=(device_type != 'desktop')
        )

    def _generate_android_components(self, device_type):
        if device_type == 'mobile':
            device = random.choice(self.devices['android_mobile'])
            mobile = "Mobile"
        else:
            device = random.choice(self.devices['android_tablet'])
            mobile = ""

        return UserAgentComponents(
            device=device,
            os='Android',
            os_version=random.choice(self.os_versions['android']),
            webkit_version=random.choice(self.webkit_versions['android']),
            safari_version='',
            mobile_component=mobile,
            is_mobile=True
        )

    def _generate_desktop_components(self, os_type):
        if os_type == 'windows':
            device = random.choice(self.devices['windows_desktop'])
            os = 'Windows NT'
            os_version = random.choice(self.os_versions['windows'])
        else:
            device = random.choice(self.devices['linux_desktop'])
            os = 'X11'
            os_version = random.choice(self.os_versions['linux'])

        return UserAgentComponents(
            device=device,
            os=os,
            os_version=os_version,
            webkit_version=random.choice(self.webkit_versions['desktop']),
            safari_version=random.choice(self.safari_versions['desktop']),
            mobile_component="",
            is_mobile=False
        )

    def _generate_instagram_android_components(self):
        instagram_versions = ["357.1.0.52.100", "356.0.0.30.115", "355.0.0.22.110", "354.0.0.16.97", "353.0.0.12.98", "352.0.0.14.100", "351.0.0.22.108", "350.0.0.18.92", "349.0.0.20.104", "348.0.0.11.76", "347.0.0.21.120", "346.0.0.25.118", "345.0.0.19.113", "344.0.0.17.105", "343.0.0.15.99"]
        
        android_devices = ["Pixel 5", "Pixel 6", "Pixel 7", "Pixel 8", "Samsung Galaxy S21", "Samsung Galaxy S22", "Samsung Galaxy S23", "Samsung Galaxy S20", "Samsung Galaxy Note 20", "iPhone 12", "iPhone 13", "iPhone 14", "iPhone 15", "OnePlus 9", "OnePlus 10", "OnePlus 11", "Xiaomi Mi 11", "Xiaomi Mi 12", "Xiaomi 13", "Huawei P30", "Huawei P40", "Huawei P50", "Motorola Edge 30", "Motorola Edge 40", "Oppo Find X3", "Oppo Find X5", "Oppo Find X6", "Vivo X80", "Vivo X90", "Realme GT 2", "Realme GT 3"]
        
        android_versions = [("28", "9"), ("29", "10"), ("30", "11"), ("31", "12"), ("32", "12L"), ("33", "13"), ("34", "14")]
        
        dpis = ["320", "360", "420", "480", "560", "640"]
        resolutions = ["720x1280", "1080x1920", "1080x2160", "1440x2560", "1440x3120", "900x1600"]
        
        languages = ["en", "es", "fr", "de", "it", "pt", "ru", "ja", "zh"]
        locales = {"en": ["US", "GB", "AU", "CA", "IN"], "es": ["ES", "MX", "AR"], "fr": ["FR", "CA"], "de": ["DE", "AT"], "pt": ["PT", "BR"]}
        
        version = random.choice(instagram_versions)
        device = random.choice(android_devices)
        android_ver, sdk_ver = random.choice(android_versions)
        dpi = random.choice(dpis)
        resolution = random.choice(resolutions)
        
        language = random.choice(languages)
        locale_options = locales.get(language, ["US"])
        locale = random.choice(locale_options)
        
        def generate_id(length=16):
            return ''.join(random.choices(string.ascii_lowercase + string.digits, k=length))
        
        device_id = generate_id()
        build_id = generate_id()
        session_id = generate_id()
        phone_id = generate_id()
        
        return InstagramComponents(
            version=version,
            device=device,
            android_version=f"{android_ver}/{sdk_ver}",
            dpi=dpi,
            resolution=resolution,
            device_id=device_id,
            build_id=build_id,
            session_id=session_id,
            phone_id=phone_id,
            language=language,
            locale=locale
        )

    def generate_instagram_android(self):
        components = self._generate_instagram_android_components()
        return (f"Instagram {components.version} Android ({components.android_version}; {components.dpi}dpi; {components.resolution}; {components.device}/{components.device_id}/{components.build_id}; {components.session_id}; {components.phone_id}; {components.language}_{components.locale};)")

def headers():
    ua_generator = UserAgentGenerator()
    return {'X-IG-App-ID': '936619743392459', 'User-Agent': ua_generator.generate_instagram_android()}

class DiscordChecker:
    def __init__(self):
        os.system("cls" if os.name == 'nt' else "clear")
        self.P = []
        self.go = True
        self.filename = "session.txt"
        self.username = ""
        self.att, self.Rs, self.error, self.Rl = 0, 0, 0, 0
        self.good_usernames = []
        self.bad_usernames = []
        self.PRINT = Lock()
        self.min_delay = 2
        self.max_delay = 5
        self.last_request_time = 0
        self.rate_limit_until = 0
        self.current_proxy = None
        self.proxy_failures = 0
        self.max_proxy_failures = 5
        self.request_count = 0
        self.max_requests_per_proxy = 20
        self.usernames = []
        self.current_username_index = 0
        self.consecutive_errors = 0
        self.max_consecutive_errors = 10
        self.backoff_factor = 1
        
        self.loadsetting()
# ==================== PROXY SOZLAMASI (Local IP uchun) ====================
        # self.proxymod = input("Enter list Proxy mod (F/P): ").lower()   # Comment qilingan

        self.proxymod = "n"          # "n" = None → Local IP bilan ishlash
        logger.info("Proxy rejimi: Local IP (Proxy ishlatilmaydi)")
        # =====================================================================

        if self.proxymod == "p":
            self.proxz = input("Enter proxyfile name (without .txt): ")
            self.P = self.load_file_lines(f"{self.proxz}.txt")
            self.proxy_type = self.get_proxy_type()
            logger.info(f"Proxy yuklandi: {len(self.P)} ta")
            
        self.checker_mod = input("Enter checker mod [1/2/3] (1 for list / 2 for random / 3-Semi lite): ").lower()
        if self.checker_mod == "1":
            self.filename = input("Enter username list file name (without .txt): ")
            self.usernames = self.load_usernames_from_file()
        elif self.checker_mod == "2":
            self.length = int(input("Enter username length: "))
        elif self.checker_mod == "4":
            self.filename = input("Enter username list file name (without .txt): ")
            self.usernames = self.load_usernames_from_file()
        
        threading.Thread(target=self.printer, daemon=True).start()
        self.checkerIG()
        

        

    def discord(self):
        data = {
            "embeds": [
                {
                    "title": "Good News !",
                    "description": f"claimed username\n{self.username}",
                    "color": 5312640,
                    "author": {"name": "Shadow"},
                    "thumbnail": {
                        "url": "https://media.discordapp.net/attachments/1136250203679232041/1214858310646374481/IMG_5242.gif?ex=661f8df8&is=660d18f8&hm=8e9b696965d219d1c777642138b026ca813e8a22e5a5789a4be39036997c763c&="
                    },
                }
            ],
            "username": "Shadow",
            "avatar_url": f"https://media.discordapp.net/attachments/1136250203679232041/1214858310646374481/IMG_5242.gif?ex=661f8df8&is=660d18f8&hm=8e9b696965d219d1c777642138b026ca813e8a22e5a5789a4be39036997c763c&=",
            "content":""
        }
        requests.post(self.webhook, json=data)
    def check(self):
        try:
            response = requests.get(
                "https://i.instagram.com/api/v1/accounts/current_user/?edit=true",
                headers=self.get_headers(),
                cookies={"sessionid": self.mainsession}
            )
            response.raise_for_status()
            user_data = response.json()
            self.usernamef = user_data['user']['username']
            if self.usernamef != self.username:
                print(f'{Fore.RED}Failed to swap @{self.username}')
            elif self.usernamef == self.username:
                print(f'{Fore.GREEN}Success @{self.usernamef}')
                self.discord()
                return "good"
            
        except Exception as e:
            print(f"{Fore.RED}Error: {str(e)}")
            print(f"{Fore.RED}Bad Session")
            self.run = False
            exit()
    def get_headers(self):
        return {
            "Host": "i.instagram.com",
            "Accept": "*/*",
            "Accept-Encoding": "gzip, deflate",
            "Accept-Language": "en-US",
            "User-Agent": "Instagram 123.1.0.26.114 (iPhone 12 ProMax)",
            "X-IG-Capabilities": "3brTvw==",
            "X-IG-Connection-Type": "WIFI",
            "Content-Type": "application/x-www-form-urlencoded; charset=UTF-8",
            "Connection": "keep-alive"
        }
    def claim(self):
        with open(self.filename, "r") as f:
            self.sessions = [line.strip() for line in f if line.strip()]

        if not self.sessions:
            print("No sessions found in the file.")
            return None  

        self.mainsession = random.choice(self.sessions)
        head = {
            "Content-Type": "application/x-www-form-urlencoded; charset=UTF-8", 
            "X-Bloks-Version-Id": "a9f3a2e44e36b8ec4c852e8fcc580c4da91838901b581613b344185285c021cd", 
            "X-Ig-Nav-Chain": "SelfFragment:self_profile:5:main_profile:1755705348.308::,ProfileMediaTabFragment:self_profile:6:button:1755705348.516::,SettingsScreenFragment:main_settings_screen:25:button:1755706916.491::,com.bloks.www.caa.login.aymh_single_profile_screen_entry:com.bloks.www.caa.login.aymh_single_profile_screen_entry:26:button:1755706925.871::,IgCdsScreenNavigationLoggerModule:com.bloks.www.caa.login.aymh_password_entry:27:button:1755706933.848::,IgCdsScreenNavigationLoggerModule:com.bloks.www.caa.login.aymh_single_profile_screen_entry:28:button:1755706937.124::,IgCdsScreenNavigationLoggerModule:com.bloks.www.bloks.caa.reg.contactpoint_phone:29:button:1755706939.337::,IgCdsScreenNavigationLoggerModule:com.bloks.www.bloks.caa.reg.contactpoint_email:30:button:1755706942.800::", 
            "X-Ig-Timezone-Offset": "10800", 
            "X-Ig-Www-Claim": "0", 
            "X-Mid": "missing", 
            "Cookie": f"sessionid={self.mainsession}",
            "User-Agent": "Instagram 381.2.0.53.84 Android (28/9; 320dpi; 900x1600; OPPO; PJH110; marlin; qcom; en_US; 737027401)", }
        payload  = {"params": "{\"client_input_params\":{\"validation_text\":\""
                + self.username +
                "\",\"family_device_id\":\"97b3895a-649d-40f8-a516-e63aae231f80\",\"device_id\":\"android-d71ab773d39dfdbd\",\"lois_settings\":{\"lois_token\":\"\"},\"qe_device_id\":\"3b67cd48-7663-488d-8509-4caf099a935e\"},\"server_params\":{\"event_request_id\":\"88733f3c-754f-492a-9e50-f84ec57426a9\",\"is_from_logged_out\":0,\"text_input_id\":124411143600025,\"layered_homepage_experiment_group\":null,\"device_id\":\"android-d71ab773d39dfdbd\",\"reg_context\":\"AViBWASoKF707ayz5PFyhU35TqoXluBvIWKQKvd5SWRqbsqjedOsIVx1zxATf98p6R4_Plea3DZtP8nb0k-CEZKp9OXZVtmFOQHd7GfkcyEjY5m9cg0AVjWnprDYUPFuqTjyjjyed1n7glsvRmUUWf-RrjJFiEasQ9YGEyfITArsS__flY57kEzyZL8EPirhXk3DLTqn2KV4Le6YfIRYKMVTspbcJRCBDbMQPnORZKLbv0g7r7hp6ymqXWqXNmcMl8waRCdZSGO5rOd20FHpnX4GmAyxoNE6D8fiYRHA_IgBeQkSeF932h6-7O9F9jWIzrq40yJPjsdteK9-6qi-nXpFGMcMkGHrgkdkzYndu4Tav8wjxT3y3ZMuGKlvKsblB7gxA3X1RWxcmHrrULasy1E7Y4QPrByBHARy6VCxd3xgBa3vHTC2_ib8s58u4hC3p0yatwZ6Z7aPCiUV9Zjw7Y1WWUBVOHSJZDlhDB83IJgE9sUJO5XB-w8HQsBvfaqUMdB4GsrJuvliSOY6dg_bLo34xS8jxt0dxVSeFoIy8D_mjh41PPsD1GNOHkFFoDLB_J17CbbP1rmFlUaR0cCwtubQKEvxWElGjDHWZsNGIInyRguexq7iR5PcZF2tGIE3RnLru2kQCQjjeEZfRFlIQzl_0r72uOaSAH1i5uweQc1yEZhbsrIWCkvP8jVBCLXfuTj5y14Fq7eYczVUMzjCwGG5UvCxS5uyM9uJaSPPutiD6tiYGp-vCzTDQzD6bIA0CbGu6sU9AEjk80S7Cgq88IqmfycSRhV6Usr7sMAq-uqJzX3VM4K_42eurrxP2hKfe55JGO5EHsgKiO7g1roryeZ3GajpnQ53kVqnxwc_4X0YU19oScpd8y5-pLj_W5Decla7DjELUO92cuuxlzUdTmXfAH5fNvw7axJh0GrQLa-_bJgvP2VtsTDXkITt-Yt3VigHTJ_t51Texd35wKQLmoRy6pjxnZyuuTD0ScovYOGWLx_ZYIZjjPEn3SoY3CVuZHDSbl8skY1L6sACu1GZD-6Bks_I2NQfkGB8Iwls8GonZnT8wa_fv60QgR7v43w_0gLJ2_zUVZ3xosP0OaQOhWGjhIKjPklq5jsMDSh5789i3dcUlb6RyiUwbufLa7Kg87do-CxL9Ai4ryM1Cxd_JJH3MJg9_wOrqvavL7JE3U_yBNZy8OUxcgRHFXP0AU9J7Jx3YQ83KkXgbPPvHjezqVI8ewRhNE2PcBPSrYngo1oR6xiaUbviSLmmg8mPqSXFXCWeruaV7FEuE4mmYWCIQ635gIqABB9ONR1KKERBktqU_TQPWGzku-eRO-KAcRLqJx5O5mPciHOmwrw9mYuloLxqhifUpfKHSum4NaPNw8NoHEXUTrzoHH__uFxft3lEs-jQMQaphnrZKN5kWGRI-1nU0X5CJLwOi0yFBbLfxEa4jnleACUf-Hhj9EwpgsBbZEIhVgFu1VfhQ3tYxAJTPDDyMiBoCtJWRwLF72JCX6o0skdmBpiyrkwRyIA5SZJJ7n48Ujw5cjYbaWxd4uZucbfx1A0moW-Gz-gHkTpFedzgrN72LU2SbfqtU0cZBv8_528uiJADI-NlVw9vK-FiIwIl6ohNoBmRgfP-0UaWp2IJbk6QfJRe8_iXPaH2PGzsvD46k4GP53-IxvNSijr5U5Qr_5eyMwL_JagTjZdCwWNV37KEr1jZtfmDp8zOHzaDBIAWMvtWrHDHlcVIQkD1U3mPfGkzhWVkkt72xy_fkTY4UkOD91-5J_I30Pd-HksyABfotG9Wgn8AKjfpy88ONv42IG1eaZ0BOaEB4LQfRzUHgSNC8NUt6yCj2d7y8bCtepAVFVFuBji5NPQqURGiEd81B7x4RdmtVdQ8GcLVZxsqT1SR-OPiFV19J9F9Dzskn4ZmrpzrnK2S_FrtQbO6dGCUQVxMz-aYVIYOS5avG54Ivlp3DNCBzZ7wGZLTxoX_zxHnakR0hmPIivFkui0udihzfP9Hmj4vyuI_oy5OiBkhibrupj2Gtc9lkdw_n6SmoTtGAAsHibFW7ESAx0BtUYoySi5tcZ_ksEmlyUOk4S51ewyrVy-MGplo-r1_uhUTJfs880nf-9skfzy6VEthmHMz-r88UF1d_RB06uD7t3luEDJpYWQe2XkoE2ehEnY1S3jVBLy2Cs9pbf03XbSGAxoKvXDosrP7UZnUQyehxzrydWRaPmRHEdb0Y9550cpd-oPVTyI3QxlAxFmxCr_SK6pkONhidGdueQ98durnRIrrycu6qA-yYR1zDWOP-37yJapIhaodGHAx4_HXBYp1H8URzOuroIb_xiOZXRtgLcmV7j02SnejVHF5rEnMXkVcQqCWo45EAEAfBjHa9fQwMqGkVWabAYagtSRz79WsD6Pdd8hNs-8dMOiguGHkUP7xQJsoo8zagZ4e-T1-qALi5GUO7T_loWZrpeegnfSnwhSzn6HlRBsKnZCmmPDgorCCf-f78CxnMeIRp17_J4JyY061J_VdgCNO_CZvfRHgYYP7zKhx_Le6ZFtJry2OuIfPn6cz27g4dVHR1R_lGFMi237ChEdfN_o0FBiHlkIXNtd6Znf-mvBwFWtm2KAkxaymnbo0FrQj3Nu3NLDc-5KUTUGKFlKQiEvQl3Tv5YjncH_CqIyIpXr4cDz9mGRKbUk8YhXElPT-Qu-VFts9Mf0Is0B4teJMn0mWKITgQzcbPOjdIxIokRWAla_2A-nhq7lzjIfSse48V6vzufej5AX4k7JlfSb_XPVzq7jbBTmBg9bU83Ob6RBka9mZrDLAwqWGstKq8Tk0JMcJ0D-_Xveay7Sp0-6w3jjHoW_o7H5jgPxFq4Uyu7FIpXF7MUc5N8vWdAe3a5Kmt-Ab-mS8-_Kg4PhUFGEEJataOQ4BcoIY8G8BEXFr9s0iFgn8X05xBxCMIFqaDd2tFYT-GSlMgdEVByC7ynHd1tf-R29UyqRu_84UPXvJMJE-GlJUEPX0wsGXmztZ7Fa8ZOBMfS1xeCaEcGXbxVUBtTrIshouluHGALSqNqE5uEPlPkWnTPmzZ17CYXigU2fNIMOxqLNOlpQdHMxxRN8XXkQ_hXVh-DGV35epFgeH79g5EThmDOvrBVeRbxkypIGlOazAe_Fw9tZtiGNN2sCQ9-pV8CJllARNdFFTbnnapKRzNXk4ydztz49MbsjJJ7MFmPXTnaudIX_bUBtbq8pmKz0P8OCRsZ-QspYKWxM-yF8sI9oe7LFRRsX2FSLbnCyIK5x278Qx6KuMd5BoZQstkxCbW4GSGYc0lBKBk8Z5XvJB-ppq_nTZgmuEfcCz5HDgc_h5olzIHBaDJ2ucEOXg3RK-yh49olTC41eQoBnxhkmUoBNUlv48enPH8FkxfyJ5iGgo6KAL6vCkqLN6KAO_wgQeo5-w7f7aN1AgIcxeYa3EuU__AQariAF9A-WXKOxvcx3fm99s8Ozilf8rQni4-qhAy8pXSMdn93PmSZMtuTD9sr7xzkmVlvwz-i7h69iUXMhk_9UWKfb8I2h6RFz0LKBfqq6XKEIDuuFk1ALS0ViADe-7B3ycyRvQAgEDzp2amfxG7c3jhKzHxKAzi5JACEv_b8H_Q0HdheqbKZkRcDNDjk1TaDtRZnQsGwpOqVjH3a2WcpWZxKPUq-xYk24ud7K23CuGbILXEdJnX-C7ih5cQZlMYcCXlI1Lk3-KHk02OrIP9DFhodegJLA8kWieExstqRc2JpEQjZNNr6bpW0k5KHF_3vAOkzOkUdYqR2qmMAjsqYj5XWCshYJazAQ8BX9XLU2WX9NU9EIFu4ry0-TrfAlTcivhHxY60xxkKtsG4qBPL2Yp8EbbQbV0C5ssZLolgarOn_4JesLkxcjoKII5szYNgj-2rm2X-IbWcknbMH4PCEIoq21Xg-Gt6RnOdisCPai3Cxw799kIWhsXN5vR-Yxsri4lYuV61IkAL3s86nHDfAIW8Y-B4bMoaTtigh6uAJGggNnUyGjvAShW9Y7geuZ9DHh24AEk5FBGnG5MfvWe_4FZ5aAoCX9ke83pJ6exgMGZc5HSXzl7LifMZ2S6wX2ehR531yHlV5aR7XWgeJ_fwLqUmg8oB6tbebj0k_hODU-JkMPglDcaPbDt8jny9eLQxhZ1QbLCKDtcvGQeIDY7OFgCOisRTVHYFG9e1NT4k8cjObQ1PTyPrmrJg_k6-w8xdtoZEvxqeHux6XE3T035zWQZAzNbbBGvTs6AbJ15VeIyroVy7SF1AIZHsKAu-xeBNSHxU2ZvHa4jv_GWO4L5nX9g04bb_0bS_ziBXHcPX17tFtv1oJ7QFurIAvz6veT83-sznixwzk5s_tCX_14BuoUveXekCdmuBOUt7ZGwZbZgdmaJshvC2JG4Qf3xVfwEyGnwh1t7lpRZ9HCrrnEDrzwQ7pRBGgBao3hjHbgIlp6FuyYvYayCik55ZSg6lIymOAPEf0l1iLAQKF8ONgzxENoBUigoXf6kYR_nnzlX6Sn2bP_64XCO_6xi5VRcTcfXLrvzwxyYv8dqcVh0qROksOLRr9J0nQPwNkPkzcKL587CVXKOHtNtI821aOrMKuNRlN5LSZ5bfMICagPSn9pNaqlkRK8EzPmMsv_K1aVf2MAOQdZcs0OhCDVGLvOOUZA5mq9W_Q1h1g2Bk_wLCXeqFJi_DIGr-cqhvKH0cZM0tKiVMiewouRjTP7BWAg4Hvt3FLCnBbY5Fc3d0vThhk2XkEKHCV5A2lR1F_Q8gDZZpNz02mfDu6rO_5rh78824f2-qg6iiSCqp5_rvGJS9FrlQT9d28eMbulaM0JTySXrP6QgWqhjrl0nCA1saTnTdvJcSRd-yCBrw4z_VTX5J-szG00BaeaoK187cfS_nEWCWbMqZ8ryI2uka0lFdYnUnaSldjQ7T-cUMIyxfi1fuMC7UTp2oA2I3dXKsPrzOQjU6nLov_YaCiC955ZCKAMYDnNF2q9wyf5SGHr7FNFyvfnEv4PucBb5Xr8joSNJF4EzRKxeGCPgsTAUmLr-iNH_5Ve8ZzTvQcsUGRKOl3B7DAhWy_0S2XxhZ00f9-9oAvszNaEzz2rPCu0z9bqtaoDzUYSvcemuMiuBO9p7vJmOLWycuSvbTjDDpfwFo7hWr7j0vyXWHyD3xuGBcNkkfcS7sOJURhWlLyaBQbfrA_-Yd1aoVt9tDe0CUnabQ2PFLOtre53_uMGzhSbMcnX1tVuEWphcg0pP09s3sXAeCjkfkTcyzk7Z9Izy6_BX-syd08RM2gpXSUUJu7Bin0IMyoCUiFwgCt83gaUqDTnTFNbiFymOEyCBVTwbNEIG879OipegFOImg0x0-DRPo8oWuZ4U1aQ7fM1iw_9Q9KmLiHq1jNWKAwfTcC1EZ2iTRQ5vvwPwIKYywvCkKYzWIylneFyWV6uhGlNwBcZq01Lh2qvvmQUDf8Tn2jCxckjJVBz83pbvc5OqExGKDVFicpSAOgduvgI1LpkVVUlA6nX-XVhAzgQwZm_x6bvpzLo_kvxajUlYhTh9UbML9IATA6pcmcT7_bsmUQG8VQiPmcU5WemBJNh3MXNQB0GxODEdrrMH1aeswZBocSoB0v9FzzzPmupq1o88onKq7p_kVNzyI455700BjHjCdUqLEUKac1y3dsAkUEzAVOGRNLwWIZC6t1SyvRaXeLZzt8yf-dWsX37a7b-tXnrBPcZqy6LJEF2AAV9iM-4SikmMr49hnkG02cWQ7GcQDtmOQQR6IR1FXHxap2HeJ-SqIXHKC0K71f9k4MoqcTg2YMvphi08IiLi06Z4k5e9wEFJOGsfjiJGGB-E2KytWNIcgpwJsmj8YT0nOa8meWSh7JdzdzhxORET8VBpT6196TmW1cTrMeSHCkFgJFG4ova5A5ViQDqe7oSukYDOLKkU_jF0JceH9yWFJRDWu_9TLJpff9n7sOhF56-FbL-vr5YA90BMUqOA1G-jnqGi8mlDjaQoUpYJmoO9uqX9GPkWTBPSKqPuitmQp9Zttez9x9o-U8ya_fHF4_AHd4qNfAep5Ljr6AgJW349nasPabMmzN5eIyOy8j4GfCuUPjVuZC809boUga1pnPKLtGBGWL0oIpfZ2VxkBHI-u99CuSo0e3O9pRSV5g35yF-tIpQckySZeUh4tehk_Azui2TQeYOXXbrjRhNTv1k3PuPkGx52-wa4zirA5Y9GBoeuOVbaWV02JRsVyryrlVPTmE88rmwJzYpTtjqen4KlZ7CUbte-lhc5bJrLZc_ZW1LUclx7R_72Ny_h5YIZB2P6BfNZQdfMV3cCzi1fsk19ubbOMgJzpJatLpmXz2WStQWspGWYd61breDocFmQ05T5BAjrNYBpJ1_QVcCN4T81lUkzI5XuTSTbbs0NSNb2B-M8qWKaUKwi3Vf46sJ8UofJJ90cqOJnW5aFL6msO9oLgMTIN1VmHszJ0Qm9yihci8Bo-a3XUnbbSi7FcZii4NEHjz0ZetRXBs72wEqI8EdNr7oAv9OFwqXRS_Loj3lmwAT6Ocweaa59nbbdpwsWxYG1fKzjwuh5LYelqhBgBGZciRErHY1B_3v8CY58UeJtHocEOlFu1z1ymaYIlLvSL20hAdDhwt50X6R0v4goxzxXSX8eyRkjn4J78ba_HtotISQwYdu29bH-rrqIO07xPPj7GUGEwurbiYjLmT2O-vk001N29Lrh7zECep3wD3w42ccc1TPr_4DBsFHG-_0nZNLnbSE55kSk_21YRG9bxDK_RaNnv3FmizgsERGRJug6jFl9HVC_2KciHWsAohuk-au92Z7FxKg0gYM_Rp2YPREAQTMTY66VZu8I0JfodDGR76IY9Wc8oZ5CTgNjes2PQbodAmlMPe7cHUFhD8Kwe6dpqZ4pcqKFWdFZyI2cdfRuPig9EiOhLtprra9f8awRIaDgbF6lNXeUcnIpZ1DtdwShedK7eYXJfj3sAYudICLCIKaITNclYDoxNOhdLI_4JjihlQtP1i6skIYoYckt2pi9GnB24E3d7QuIZQiUnkMURIPHRU4t4A90IWcnCNQItK2ksRsue8GqOkDyv5w1zRWqOknMmC9z4E9zWgykRZto0nTnj-MtW9z-aLZNn88SBoLknRJRTQOrDJe_VWA5Nyovwb8D4nESia6r1NfCn74e0DwtlWKxUYsA-Xn39_xV2M5I49HFwk2ztTMK15n9RnGT_5oyJXit7POOWd2O6eiiMQca8QTJyji7qkQ-BD_6IQ6eRSC3yeOwZSdQVr9EGX9XeBNneUYqv5094ESTEz1191cKKDDoXv2Lj2kg12Ry1g_kTkY9mBnb2Nwy0Rq6GobA_D6fuYgA9Nk7q9kinLH2DQKDQ_fGs8wA5Ipc08zXRsCeHZ4g1S0tLmK1IVxqTKOiTbOlzzn3ynjaIRFfSvc4Z7_vDJEFnH8_ldDHoZh8bm8s81RupuqargSch5S51yh9ivbjkvPthwR6Dd-KTWT7AlH3QijVGRMWO_5zUP_Y0AhjGp9BJyXYohVXarMbTUTuJ8B2b1OC5_ZiAWLj3nhJWvq5one-TTEhTZ4bQJ7R69V3v4PodD2eravr47yhfSsbOUON_my_H29BzQmlkE2O36Nzv6VYVnclFQiyqXMtUqUdxXz16CI1BDG613uE-zwDOFwhdN9T1J4FIveY1_6DAIQEJPaQQLVoiNYkirODp0HO1-pjmMpyjnug9G64UxIs7OZ9PhcbXb6iYdySWWBLqwjo4jORjlcPL5VTqI_PN0N-05nPo-FsOa8XaCzwF_mMlHa327NcRDWxq6RuTN1AH8axynDWh466vIm1rOkFcLH21ixjqWpAePwxHS8cIBFRE97T7BJzmkhYcc18hFhL9Xjyq3U5hgXJVP_KrVMNiotzxewhMH8NuMGkn5a_Aw45L_Lf1VvYf3xbFh2-AZ3bPc_I-MD_rSn03Df8voLU4C3Gj0flCjQbD1W9hl13pzfchGoppcMdKXQoLHEi3P1RjDmvsUcIBOXLQE9U2SZqgHvK03jN5I0bbCAQe2AGY2-ruTbvGbopW-dQUVD5tZQWYxEAeE0ZQSz8eLOIBlr9AXUQSYllinzoabtWGjR97iWm8iZAgH_sv48GS9ONhwnEM9SpcXdCjQo0HVd43Zooaz9czdZtlULk80BCSxIj6XquxdqvBZqYsDTG0paqb-uxG2YPbwfhamRH4-w-n3vZyTO-Cm7LAqAchL3V26eqcYiK_ZaO1EvOLgj4w2eof19njzhXcYU2Z1Nlb59BBCYGpympps15y9O_YZfwzYw2SH5BesbpMO61cHJAuGrKiQWIMxbhmwfS1FBiukduitZBrgPPcqJEbryUYCaP9cNbtBt1gm7yXHpzTWSNbP3Ssik-NXXhPCaQQEwrDyCepGhXSKCY0nbAR_jSjw5IoGbtIxbMknJcTFVYnPnW_TqIPYNXpGkTo1_jdSK4Bqlnu4Y-btlZ2B2eoiokkwRcEpk69lUCABLZ3liFRRkv-q-59ziNxu06kl82ATg4OETUY-m5tyTaMvPD3hsA-Njt6CZ-ftgyzfKiEV87g2yCwesOec5wrwVlTZa_yPKNwfvTC2T04b9Sv1CdeNhtFJVLOluRhBav8hLrfAhnWpoAtdXBGUMtQFTLqaAd3UVeXCH2q80ay04hQulMBkF254BEgvcebaAalvx8wLsWkHcQ-0lUyE-SsvusSfMLrAC_NlUnT2_ANWZEb1zTHayw-kXHeqCsw8ZZx27_PEGkEki_tRcBpNd7SOVWhVxmXE6qxXX3lYtatEcxTpSvXrpOIxVG79ANcAbl8lveiY1YoD3E-Dbndv6Dznw3rtikRtUlGMlJYdSJlFZxgUkmYbn59aatte4r|regm\",\"waterfall_id\":\"7e11810e-9900-47f3-894d-86f61d266178\",\"INTERNAL__latency_qpl_instance_id\":1.24411143600028E14,\"flow_info\":\"{\\\"flow_name\\\":\\\"new_to_family_ig_default\\\",\\\"flow_type\\\":\\\"ntf\\\"}\",\"is_platform_login\":0,\"INTERNAL__latency_qpl_marker_id\":36707139,\"reg_info\":\"{\\\"first_name\\\":null,\\\"last_name\\\":null,\\\"full_name\\\":\\\"7272472827411125\\\",\\\"contactpoint\\\":\\\"hamidbouglam\\\\u0040gmail.com\\\",\\\"ar_contactpoint\\\":null,\\\"contactpoint_type\\\":\\\"email\\\",\\\"is_using_unified_cp\\\":false,\\\"unified_cp_screen_variant\\\":null,\\\"is_cp_auto_confirmed\\\":false,\\\"is_cp_auto_confirmable\\\":false,\\\"confirmation_code\\\":\\\"aDZeuiWb\\\",\\\"birthday\\\":\\\"18-08-1989\\\",\\\"birthday_derived_from_age\\\":null,\\\"did_use_age\\\":false,\\\"gender\\\":null,\\\"use_custom_gender\\\":false,\\\"custom_gender\\\":null,\\\"encrypted_password\\\":\\\"#PWD_INSTAGRAM:1:1755548894:ASmremsHy8IkDBkLx3wAASl0F7xFEbpfM6bcpEcr5p6h7O4poYCjwfuGfvPVGprn0kEvLVPTy6EGIN8rB6PLG1ECufOXGLh3RYu7NGa2aNApsJSh aiLkEelEcIwkw65eN\\\\/r\\\\/ uRf\\\\/zbw28zwqHNAWyNV7H7Qpx\\\\/yEuW2jCyWoTS8cofoom334R6xrYLTmcyI5\\\\/p\\\\/U57jBQ3UHxJ4tRWRnECT2DmN8QfTsG7yYhVOVKfYGx JnzE8 7Ow6TJfAFY3b3xjVvBaX6rHNTdlGTf31cO5wA\\\\/rZX4JBhFFVpmWVSo2mCTPmDtdQ8VgVwtUHhvmOmrg9PD2glKGsU5uJi\\\\/PnlS2NO8gnlHT8gI9ZttMBTB1IjS20oKfLrGxvPHrkEN2xZneHajGHOzkmkPbjZvPLrCQG4=\\\",\\\"username\\\":null,\\\"username_prefill\\\":\\\"hamidbouglam2025\\\",\\\"fb_conf_source\\\":null,\\\"device_id\\\":\\\"android-d71ab773d39dfdbd\\\",\\\"ig4a_qe_device_id\\\":\\\"3b67cd48-7663-488d-8509-4caf099a935e\\\",\\\"family_device_id\\\":\\\"97b3895a-649d-40f8-a516-e63aae231f80\\\",\\\"user_id\\\":null,\\\"safetynet_token\\\":\\\"aGFtaWRib3VnbGFtQGdtYWlsLmNvbXwxNzU1NTQ4ODkwfLmarVbknqPh1WcftkJWRQwSBbQC8umcWQ==\\\",\\\"safetynet_response\\\":\\\"API_ERROR: class X.8nu:7: \\\",\\\"machine_id\\\":\\\"mIyjaLR5tcWMMzqG7keZ4O1C\\\",\\\"profile_photo\\\":null,\\\"profile_photo_id\\\":null,\\\"profile_photo_upload_id\\\":null,\\\"avatar\\\":null,\\\"email_oauth_token_no_contact_perm\\\":null,\\\"email_oauth_token\\\":null,\\\"email_oauth_tokens\\\":[],\\\"should_skip_two_step_conf\\\":null,\\\"openid_tokens_for_testing\\\":null,\\\"encrypted_msisdn\\\":null,\\\"encrypted_msisdn_for_safetynet\\\":null,\\\"cached_headers_safetynet_info\\\":null,\\\"should_skip_headers_safetynet\\\":null,\\\"headers_last_infra_flow_id\\\":null,\\\"headers_last_infra_flow_id_safetynet\\\":null,\\\"headers_flow_id\\\":null,\\\"was_headers_prefill_available\\\":null,\\\"sso_enabled\\\":null,\\\"existing_accounts\\\":null,\\\"used_ig_birthday\\\":null,\\\"sync_info\\\":null,\\\"create_new_to_app_account\\\":null,\\\"skip_session_info\\\":null,\\\"ck_error\\\":null,\\\"ck_id\\\":null,\\\"ck_nonce\\\":null,\\\"should_save_password\\\":false,\\\"horizon_synced_username\\\":null,\\\"fb_access_token\\\":null,\\\"horizon_synced_profile_pic\\\":null,\\\"is_identity_synced\\\":false,\\\"is_msplit_reg\\\":null,\\\"is_spectra_reg\\\":null,\\\"spectra_reg_token\\\":null,\\\"spectra_reg_guardian_id\\\":null,\\\"user_id_of_msplit_creator\\\":null,\\\"msplit_creator_nonce\\\":null,\\\"dma_data_combination_consent_given\\\":null,\\\"xapp_accounts\\\":null,\\\"fb_device_id\\\":null,\\\"fb_machine_id\\\":null,\\\"ig_device_id\\\":null,\\\"ig_machine_id\\\":null,\\\"should_skip_nta_upsell\\\":null,\\\"big_blue_token\\\":null,\\\"skip_sync_step_nta\\\":null,\\\"caa_reg_flow_source\\\":\\\"login_home_native_integration_point\\\",\\\"ig_authorization_token\\\":null,\\\"full_sheet_flow\\\":false,\\\"crypted_user_id\\\":null,\\\"is_caa_perf_enabled\\\":true,\\\"is_preform\\\":false,\\\"ignore_suma_check\\\":false,\\\"dismissed_login_upsell_with_cna\\\":true,\\\"ignore_existing_login\\\":false,\\\"ignore_existing_login_from_suma\\\":false,\\\"ignore_existing_login_after_errors\\\":false,\\\"suggested_first_name\\\":null,\\\"suggested_last_name\\\":null,\\\"suggested_full_name\\\":null,\\\"frl_authorization_token\\\":null,\\\"post_form_errors\\\":null,\\\"skip_step_without_errors\\\":false,\\\"existing_account_exact_match_checked\\\":false,\\\"existing_account_fuzzy_match_checked\\\":false,\\\"email_oauth_exists\\\":false,\\\"confirmation_code_send_error\\\":null,\\\"is_too_young\\\":false,\\\"source_account_type\\\":null,\\\"whatsapp_installed_on_client\\\":true,\\\"confirmation_medium\\\":null,\\\"source_credentials_type\\\":null,\\\"source_cuid\\\":null,\\\"source_account_reg_info\\\":null,\\\"soap_creation_source\\\":null,\\\"source_account_type_to_reg_info\\\":null,\\\"registration_flow_id\\\":\\\"20c7fb09-4008-47f7-bd09-f24c0e5dde93\\\",\\\"should_skip_youth_tos\\\":false,\\\"is_youth_regulation_flow_complete\\\":false,\\\"is_on_cold_start\\\":false,\\\"email_prefilled\\\":false,\\\"cp_confirmed_by_auto_conf\\\":false,\\\"auto_conf_info\\\":null,\\\"in_sowa_experiment\\\":false,\\\"youth_regulation_config\\\":null,\\\"conf_allow_back_nav_after_change_cp\\\":null,\\\"conf_bouncing_cliff_screen_type\\\":null,\\\"conf_show_bouncing_cliff\\\":null,\\\"eligible_to_flash_call_in_ig4a\\\":false,\\\"flash_call_permissions_status\\\":null,\\\"attestation_result\\\":null,\\\"request_data_and_challenge_nonce_string\\\":null,\\\"confirmed_cp_and_code\\\":[],\\\"notification_callback_id\\\":null,\\\"reg_suma_state\\\":0,\\\"is_msplit_neutral_choice\\\":false,\\\"msg_previous_cp\\\":null,\\\"ntp_import_source_info\\\":null,\\\"youth_consent_decision_time\\\":null,\\\"should_show_spi_before_conf\\\":true,\\\"google_oauth_account\\\":null,\\\"is_reg_request_from_ig_suma\\\":false,\\\"device_emails\\\":[],\\\"is_toa_reg\\\":false,\\\"is_threads_public\\\":false,\\\"spc_import_flow\\\":false,\\\"caa_play_integrity_attestation_result\\\":null,\\\"client_known_key_hash\\\":null,\\\"flash_call_provider\\\":null,\\\"spc_birthday_input\\\":false,\\\"failed_birthday_year_count\\\":null,\\\"user_presented_medium_source\\\":null,\\\"user_opted_out_of_ntp\\\":null,\\\"is_from_registration_reminder\\\":false,\\\"show_youth_reg_in_ig_spc\\\":false,\\\"fb_suma_combined_landing_candidate_variant\\\":\\\"control\\\",\\\"fb_suma_is_high_confidence\\\":null,\\\"screen_visited\\\":[\\\"CAA_REG_CONTACT_POINT_PHONE\\\",\\\"CAA_REG_CONTACT_POINT_EMAIL\\\",\\\"CAA_REG_CONFIRMATION_SCREEN\\\",\\\"CAA_REG_PASSWORD\\\",\\\"CAA_REG_SAVE_PASSWORD_CREDENTIALS\\\",\\\"bloks.caa.reg.birthday\\\",\\\"CAA_REG_IG_NAME_SCREEN\\\",\\\"CAA_REG_IG_USERNAME\\\"],\\\"fb_email_login_upsell_skip_suma_post_tos\\\":false,\\\"fb_suma_is_from_email_login_upsell\\\":false,\\\"fb_suma_is_from_phone_login_upsell\\\":false,\\\"fb_suma_login_upsell_skipped_warmup\\\":false,\\\"fb_suma_login_upsell_show_list_cell_link\\\":false,\\\"should_prefill_cp_in_ar\\\":null,\\\"ig_partially_created_account_user_id\\\":0,\\\"ig_partially_created_account_nonce\\\":null,\\\"ig_partially_created_account_nonce_expiry\\\":0,\\\"force_sessionless_nux_experience\\\":false,\\\"has_seen_suma_landing_page_pre_conf\\\":false,\\\"has_seen_suma_candidate_page_pre_conf\\\":false,\\\"suma_on_conf_threshold\\\":-1,\\\"is_keyboard_autofocus\\\":null,\\\"pp_to_nux_eligible\\\":false,\\\"should_show_error_msg\\\":true,\\\"welcome_ar_entrypoint\\\":\\\"control\\\",\\\"th_profile_photo_token\\\":null,\\\"attempted_silent_auth_in_fb\\\":false,\\\"cp_suma_results_map\\\":null,\\\"source_username\\\":null}\",\"family_device_id\":\"97b3895a-649d-40f8-a516-e63aae231f80\",\"offline_experiment_group\":\"caa_launch_ig4a_combined_60_percent\",\"suggestions_container_id\":124411143600024,\"action\":1,\"screen_id\":124411143600002,\"access_flow_version\":\"pre_mt_behavior\",\"post_tos\":1,\"input_id\":124411143600026,\"is_from_logged_in_switcher\":0,\"current_step\":13,\"qe_device_id\":\"3b67cd48-7663-488d-8509-4caf099a935e\"}}", "_uuid": "3b67cd48-7663-488d-8509-4caf099a935e", "bk_client_context": "{\"bloks_version\":\"8ca96ca267e30c02cf90888d91eeff09627f0e3fd2bd9df472278c9a6c022cbb\",\"styles_id\":\"instagram\"}", "bloks_versioning_id": "8ca96ca267e30c02cf90888d91eeff09627f0e3fd2bd9df472278c9a6c022cbb"}

        response = requests.post(
                    "https://i.instagram.com:443/api/v1/bloks/apps/com.bloks.www.bloks.caa.reg.username.async/",
                    data=payload,
                    headers=head
                    )
        res =self.check()
        if "good" in res:
            self.sessions.remove(self.mainsession)
            with open(self.filename, "w") as f:
                f.write("\n".join(self.sessions) + ("\n" if self.sessions else ""))
            return self.sessions
    def printer(self):
        while self.go:
            Title(f'Attempts: {self.att} | Errors: {self.error} | user:{self.username}')
            time.sleep(1)
        
    def load_file_lines(self, filename):
        try:
            with open(filename, 'r') as f:
                return [line.strip() for line in f if line.strip()]
        except FileNotFoundError:
            print(f"File {filename} not found")
            return []
        
    def load_usernames_from_file(self):
        try:
            with open(f"{self.filename}.txt", 'r') as f:
                return [line.strip() for line in f if line.strip()]
        except FileNotFoundError:
            print(f"Username file not found")
            return []
        
# ===== GET USERNAME =====
    def get_username(self):
        if self.checker_mod in ["1", "4"]:
            if not self.usernames: 
                return None
            if self.current_username_index >= len(self.usernames):
                self.current_username_index = 0
            username = self.usernames[self.current_username_index]
            self.current_username_index += 1
            return username
        elif self.checker_mod == "2":
            return target(self.length)
        elif self.checker_mod == "3":
            return semi()
        return None
    # ========================
        
# ========= PROXY NEW ======
    def proxynew(self):
        """Proxy tanlash - 7 tur qo'llab-quvvatlanadi"""
        if self.proxymod == "p" and self.P:
            try:
                self.proxy = random.choice(self.P)
                print(f"[+] Proxy ishlatilmoqda → {self.proxy}")

                if self.proxy_type == '1':        # HTTP / HTTPS
                    return {'http': f'http://{self.proxy}', 'https': f'http://{self.proxy}'}
                
                elif self.proxy_type == '2':      # SOCKS4
                    return {'http': f'socks4://{self.proxy}', 'https': f'socks4://{self.proxy}'}
                
                elif self.proxy_type == '3':      # SOCKS5
                    return {'http': f'socks5://{self.proxy}', 'https': f'socks5://{self.proxy}'}
                
                elif self.proxy_type == '4':      # user:pass@host:port
                    return {'http': f'http://{self.proxy}', 'https': f'http://{self.proxy}'}
                
                elif self.proxy_type == '5':      # host:port:user:pass
                    return {'http': f'http://{self.proxy}', 'https': f'http://{self.proxy}'}
                
                elif self.proxy_type == '6':      # ip:port:user:pass
                    return {'http': f'http://{self.proxy}', 'https': f'http://{self.proxy}'}
                
                elif self.proxy_type == '7':      # user:pass:host:port
                    return {'http': f'http://{self.proxy}', 'https': f'http://{self.proxy}'}
                
                else:
                    print(f"[!] Noma'lum proxy turi ({self.proxy_type}), HTTP sifatida ishlatilmoqda")
                    return {'http': f'http://{self.proxy}', 'https': f'http://{self.proxy}'}
            
            except Exception as e:
                print(f"[-] Proxy tanlashda xatolik: {e}")
                return None
        
        else:
            # Local IP (Proxysiz) rejimi
            print(f"[+] Local IP bilan ishlamoqda (Proxysiz)")
            return None
    # ===================================

# ===== CHECKER IG (Direct Claim bilan) =====
    def checkerIG(self):
        logger.info(f"=== Checker Mode: {self.checker_mod} Ishga Tushdi ===")

        try:
            while self.go:
                current_time = time.time()

                if current_time < self.rate_limit_until:
                    wait_time = self.rate_limit_until - current_time
                    print(f"{Fore.RED}[!] Rate Limited! {wait_time:.1f} soniya kutilyapti...{Fore.RESET}")
                    time.sleep(wait_time)
                    continue

                if self.last_request_time > 0:
                    elapsed = current_time - self.last_request_time
                    if elapsed < self.min_delay:
                        time.sleep(self.min_delay - elapsed)

                self.username = self.get_username()
                if not self.username:
                    time.sleep(5)
                    continue

                print(f"[>] Username yuklandi → @{self.username}")

                # ==================== DIRECT CLAIM (MODE 4) ====================
                if self.checker_mod == "4":
                    print(f"{Fore.CYAN}[DIRECT CLAIM] To'g'ridan-to'g'ri Claim qilinmoqda → @{self.username}{Fore.RESET}")
                    self.claim()                    # Tekshiruvsiz claim
                    self.last_request_time = time.time()
                    time.sleep(random.uniform(7, 14))   # Claimdan keyin uzunroq kutish
                    continue
                # =============================================================

                # Oddiy rejim (avval tekshirish)
                proxy = self.proxynew()

                try:
                    req = requests.get(
                        f'https://www.instagram.com/api/v1/users/web_profile_info/?username={self.username}',
                        headers=self.get_headers(),
                        proxies=proxy,
                        timeout=12
                    )

                    if req.status_code == 404:
                        print(f"{Fore.GREEN}[+] BO'SH TOPILDI → @{self.username}{Fore.RESET}")
                        with self.PRINT:
                            self.good_usernames.append(self.username)
                        self.claim()

                    elif req.status_code == 200:
                        self.att += 1
                        print(f"[-] Band → @{self.username}")

                    elif req.status_code == 429:
                        self.Rl += 1
                        retry_after = int(req.headers.get('Retry-After', 60))
                        self.rate_limit_until = time.time() + retry_after + 10
                        print(f"{Fore.RED}[!] Rate Limit! {retry_after} soniya blok{Fore.RESET}")
                        time.sleep(retry_after + 10)

                    else:
                        self.error += 1
                        print(f"[?] Status {req.status_code} → @{self.username}")

                    self.last_request_time = time.time()
                    time.sleep(random.uniform(self.min_delay, self.max_delay))

                except Exception as e:
                    self.error += 1
                    print(f"[X] Xatolik @{self.username}: {e}")
                    time.sleep(8)

        except Exception as e:
            logger.critical(f"CheckerIG da katta xatolik: {e}")
    # ===========================================

    def send_to_discord(self, username):
        data = {
            "embeds": [
                {
                    "title": "Atomic",
                    "description": f"new user : {username} ~ https://instagram.com/{username}",
                    "color": 5312640,
                    "author": {"name": "Atomic Core v3"},
                    "thumbnail": {"url": "https://cdn.discordapp.com/attachments/1012009554940264498/1060877131455938621/IMG_2820.gif"}
                }
            ],
            "username": "Atomic Core v3"
        }
        try:
            requests.post(self.webhook, json=data)
            requests.get(f"https://api.telegram.org/bot{self.token}/sendMessage?chat_id={self.ID}&text=Atomic discord v3\n new user : {username} ~ https://instagram.com/{username}")
        except:
            pass



    def loadsetting(self):
        try:
            with open('IGsettings.txt') as f:
                Settings = f.read()
                self.token = Settings.split('token:[')[1].split(']')[0]
                self.ID = Settings.split('ID:[')[1].split(']')[0]
                self.webhook = Settings.split('Webhook:[')[1].split(']')[0]
        except FileNotFoundError:
            self.webhook = input("Please enter your discord webhook: ")
            self.token = input("Please enter your token: ")
            self.ID = input("Please enter your ID: ")
            with open('IGsettings.txt', 'w') as file:
                file.write(f"token:[{self.token}]\nID:[{self.ID}]\nWebhook:[{self.webhook}]")

    def get_proxy_type(self):
        return input("Enter Type Proxy -1) HTTP/S  , -2) SOCKS4 , -3) SOCKS5 , -4)user:pass@host:port , -5)host:port:user:pass , -6)ip:port:user:pass , -7)user:pass:host:port: ")

def target(length):
    return ''.join(random.choice("qwertyuiopasdfghjklzxcvbnm._1234567890") for _ in range(length))

if __name__ == "__main__":
    init(autoreset=True)
    DiscordChecker()
