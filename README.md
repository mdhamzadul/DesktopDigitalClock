# 🕒 Desktop Digital Clock

<p align="center">
  <img src="clock.ico" width="80" height="80" alt="Desktop Digital Clock Logo" />
  <br>
  <strong>A modern, frameless, lightweight floating digital clock widget for Windows desktop.</strong>
  <br>
  <em>Developed & Signed by <strong>Hamza</strong></em>
  <br>
  <a href="https://www.linkedin.com/in/md-hamzadul-islam-29b1691b5/"><img src="https://img.shields.io/badge/LinkedIn-0A66C2?style=for-the-badge&logo=linkedin&logoColor=white" alt="LinkedIn"></a>
  <a href="https://github.com/mdhamzadul/DesktopDigitalClock"><img src="https://img.shields.io/badge/GitHub-181717?style=for-the-badge&logo=github&logoColor=white" alt="GitHub"></a>
</p>

<p align="center">
  <a href="#-downloads"><img src="https://img.shields.io/badge/Release-v1.5.0-brightgreen?style=for-the-badge" alt="Release Version"></a>
  <img src="https://img.shields.io/badge/Platform-Windows%2010%20%7C%2011-blue?style=for-the-badge&logo=windows" alt="Platform">
  <img src="https://img.shields.io/badge/Python-3.12-yellow?style=for-the-badge&logo=python" alt="Python">
  <a href="LICENSE"><img src="https://img.shields.io/badge/License-MIT-lightgrey?style=for-the-badge" alt="License"></a>
</p>

---

## 🌟 Overview (সংক্ষিপ্ত পরিচিতি)

**Desktop Digital Clock** হলো উইন্ডোজ ডেস্কটপের জন্য তৈরি একটি আকর্ষণীয়, লাইটওয়েট এবং আধুনিক ডিজিটাল ঘড়ি উইজেট। এটি কোনো সাধারণ উইন্ডো বর্ডার ছাড়াই ডেস্কটপ স্ক্রিনের ওপর ভেসে থাকে। আপনার স্ক্রিনের সুবিধামতো যেকোনো সাইজে রিসাইজ করা যায় এবং যেকোনো স্থানে টেনে ড্র্যাগ করে রাখা যায়।

---

## ✨ Features (মূল ফিচারসমূহ)

- 🪟 **Frameless & Transparent**: কোনো উইন্ডো বর্ডার বা বার ছাড়া সম্পূর্ণ স্বচ্ছ ব্যাকগ্রাউন্ডে ভেসে থাকে।
- ⚡ **Auto-Detect Background (স্বয়ংক্রিয় ব্যাকগ্রাউন্ড ডিটেকশন)**:
  - ঘড়িটি যে স্থানে রাখা হয়েছে সেখানকার ওয়ালপেপার বা স্ক্রিনের উজ্জ্বলতা (Luminance) স্বয়ংক্রিয়ভাবে পরিমাপ করে।
  - সাদা বা হালকা ব্যাকগ্রাউন্ড পেলে সাথে সাথে লাইট মোডে এবং ডার্ক স্ক্রিন পেলে ডার্ক মোডে অ্যাডাপ্ট করে।
- 🛡️ **System Tray & Zero Taskbar Pollution**:
  - সাধারণ টাস্কবারে কোনো বিরক্তি সৃষ্টি না করে ঘড়িটি সরাসরি উইন্ডোজ সিস্টেম ট্রের (System Tray) ভেতর অবস্থান করে।
  - সিস্টেম ট্রে আইকনে রাইট-ক্লিক করে এক ক্লিকেই ঘড়ি হাইড/শো, কালার পরিবর্তন বা বন্ধ করা যায়।
- 🔒 **Lock Position (পজিশন লক)**: ঘড়িকে নির্দিষ্ট স্থানে স্থির রাখতে ও অনিচ্ছাকৃত ড্র্যাগ বন্ধ করতে রাইট-ক্লিক মেনু বা ট্রে থেকে এক ক্লিকেই লক/আনলক করা যায়।
- ⏱️ **Show / Hide Seconds**: সেকেন্ডের ডিসপ্লে চালু বা বন্ধ রাখার সম্পূর্ণ নিয়ন্ত্রণ।
- ✍️ **Multiple Typography / Fonts**: Segoe UI, Consolas (Digital Monospace), Bahnschrift এবং Arial ফন্ট স্টাইল পছন্দের সুবিধা।
- 🚀 **Start with Windows Toggle**: সিস্টেম বুটে অটো-স্টার্ট সক্রিয় বা নিষ্ক্রিয় করার ইন-অ্যাপ কন্ট্রোল।
- ⏰ **Double-Click Shortcut**: ঘড়ির ওপর ডাবল-ক্লিক করলেই সরাসরি উইন্ডোজ ক্লক ও অ্যালার্ম অ্যাপ ওপেন হয়ে যায়।
- 🔄 **Smart Hover-to-Resize (স্মার্ট রিসাইজ হ্যান্ডেল)**:
  - মাউস কার্সর ঘড়ির ওপরে নিলেই নিচে ডান কোণায় হালকাভাবে রিসাইজ হ্যান্ডেল (`⤡`) ফুটে ওঠে।
  - মাউস চেপে ধরে ড্র্যাগ করে ইচ্ছামতো বড় বা ছোট করা যায়। মাউস সরিয়ে নিলে হ্যান্ডেলটি স্বয়ংক্রিয়ভাবে অদৃশ্য হয়ে যায় যাতে কোনো লেখা না ঢাকে।
- 📅 **Compact Date Format (ক্লিন তারিখ)**:
  - সবসময় ক্লিন `Thu, 19 Nov 2026` শর্ট ফরম্যাট বজায় রাখে, যা ঘড়িকে যত ছোটই করা হোক না কেন কখনো কেটে যায় না।
- 🎨 **Multiple Background Styles (ম্যানুয়াল ব্যাকগ্রাউন্ড অপশন)**:
  - **⚡ Auto Detect**: ওয়ালপেপারের সাথে স্বয়ংক্রিয় অ্যাডাপ্টেশন (ডিফল্ট ও রেকমেন্ডেড)।
  - **Pure Transparent (Dark Screen)**: কালো বা ডার্ক স্ক্রিনের জন্য খাঁটি স্বচ্ছ লুক।
  - **Pure Transparent (Light / White Screen)**: সাদা স্ক্রিন বা ব্রাউজারের ওপর রাখার জন্য সাদা ব্যাকগ্রাউন্ড ব্লেন্ডিং।
  - **Sleek Widget Card**: একটি আধুনিক ডার্ক গ্লাস কার্ড ব্যাকগ্রাউন্ড, যা যেকোনো ব্যাকগ্রাউন্ডে ১০০% শার্প টেক্সট দেখায়।
- 💾 **Auto-Save Settings**: ঘড়ির সাইজ, ডিসপ্লে পজিশন, রঙ, ব্যাকগ্রাউন্ড মোড এবং ১২/২৪ ঘণ্টার ফরম্যাট স্বয়ংক্রিয়ভাবে সেভ থাকে। পরের বার ওপেন করলে ঠিক আগের অবস্থাতেই চালু হবে।
- ⏱️ **12h / 24h Toggle**: ১২ ঘণ্টা (AM/PM) বা ২৪ ঘণ্টার আন্তর্জাতিক ফরম্যাটে পরিবর্তনের সুবিধা।
- 📌 **Always on Top**: অন্যান্য যেকোনো অ্যাপ্লিকেশন উইন্ডোর ওপর সবসময় দৃশ্যমান রাখার অপশন।
- 🎨 **Custom Color Picker**: রাইট-ক্লিক করে যেকোনো পছন্দের নিয়ন বা পছন্দসই কালার সিলেক্ট করার সুযোগ।
- 🔕 **100% Silent Installer**: ইনস্টলেশনের সময় কোনো প্রকার কালো CMD উইন্ডো ফ্ল্যাশ করে না।
- 🔄 **Weekly GitHub Auto-Updater**: প্রতি ৭ দিন পরপর স্বয়ংক্রিয়ভাবে GitHub Releases থেকে নতুন ভার্সন চেক করে এবং ১-ক্লিকেই আপডেট ও রিস্টার্ট করার সুবিধা দেয় (Right-Click / Tray মেনু থেকেও ম্যানুয়ালি **"Check for Updates"** করা যায়)।

---

## 📥 Downloads (ডাউনলোড লিংক)

সরাসরি ব্যবহারের জন্য পাইথন বা কোনো জটিল সেটআপের প্রয়োজন নেই:

| ফাইল | ধরন | ডাউনলোড |
| :--- | :--- | :--- |
| **`Setup_DesktopDigitalClock_AsR.exe`** | 📦 **ফুল উইন্ডোজ ইনস্টলার** | [Direct Download (v1.5.0)](https://github.com/mdhamzadul/DesktopDigitalClock/releases/latest/download/Setup_DesktopDigitalClock_AsR.exe) |
| **`DesktopDigitalClock_AsR.exe`** | ⚡ **পোর্টেবল ভার্সন (No Install)** | [Direct Download (v1.5.0)](https://github.com/mdhamzadul/DesktopDigitalClock/releases/latest/download/DesktopDigitalClock_AsR.exe) |

👉 **অথবা [Releases](https://github.com/mdhamzadul/DesktopDigitalClock/releases) পেজ থেকেও সরাসরি নামিয়ে নিতে পারবেন।**

---

## ⌨️ Controls & Shortcuts (নিয়ন্ত্রণ ও শর্টকাট)

| অ্যাকশন | কীভাবে করবেন? |
| :--- | :--- |
| **স্থান পরিবর্তন (Move)** | ঘড়ির ওপর মাউসের বাম বাটন চেপে ধরে স্ক্রিনের যেকোনো স্থানে ড্র্যাগ করুন (লক থাকলে ড্র্যাগ হবে না)। |
| **লক/আনলক (Lock Position)** | রাইট-ক্লিক মেনু বা ট্রে থেকে **Lock Position** এ ক্লিক করুন। |
| **ডাবল-ক্লিক (Quick Alarm/Clock)** | ঘড়ির ওপর ডাবল-ক্লিক করলে উইন্ডোজের অফিসিয়াল Clock & Alarm অ্যাপ ওপেন হবে। |
| **সাইজ বড়/ছোট করা (Resize)** | ঘড়ির ওপর মাউস আনলে কোণায় `⤡` আসবে, সেটি চেপে ধরে ড্র্যাগ করুন। অথবা `Ctrl +` ও `Ctrl -` চাপুন। |
| **ডিফল্ট সাইজ (Reset Size)** | `Ctrl + 0` চাপুন অথবা রাইট-ক্লিক মেনু থেকে নির্বাচন করুন। |
| **মেনু ওপেন করা (Menu)** | ঘড়ির ওপর মাউসের **ডান বাটন (Right Click)** ক্লিক করুন। |
| **সিস্টেম ট্রে (System Tray)** | টাস্কবারের ট্রে বক্সে ঘড়ির আইকনে রাইট-ক্লিক করে Show/Hide, Color বা Exit করতে পারেন। |
| **আপডেট চেক (Check for Updates)** | রাইট-ক্লিক মেনু, সিস্টেম ট্রে বা About উইন্ডো থেকে **Check for Updates** এ ক্লিক করুন। |
| **ঘড়ি বন্ধ করা (Exit)** | রাইট-ক্লিক করে **Exit Clock** সিলেক্ট করুন। |

---

## 🛠️ Run from Source (ডেভেলপারদের জন্য)

সোর্স কোড থেকে চালাতে চাইলে আপনার কম্পিউটারে Python 3.10+ থাকতে হবে:

```bash
# Clone the repository
git clone https://github.com/mdhamzadul/DesktopDigitalClock.git

# Enter project directory
cd DesktopDigitalClock

# Install dependencies
pip install pystray pillow

# Run the clock directly
python desktop_clock.py
```

### Build Executables (EXE ফাইল তৈরি করতে)
সহজে বিল্ড করতে `build.bat` ফাইলে ডাবল-ক্লিক করুন, অথবা টার্মিনালে রান করুন:
```bash
build.bat
```
ম্যানুয়ালি বিল্ড করতে চাইলে:
```bash
# Build Portable Clock
pyinstaller --clean --onefile --noconsole --icon clock.ico --add-data "clock.ico;." --name DesktopDigitalClock_AsR desktop_clock.py

# Build Setup Wizard
pyinstaller --clean --onefile --noconsole --icon clock.ico --add-data "DesktopDigitalClock_AsR.exe;." --add-data "clock.ico;." --name Setup_DesktopDigitalClock_AsR installer.py
```

---

## 📄 Project Structure (ফাইল পরিচিতি)

```text
DesktopDigitalClock/
├── desktop_clock.py                 # মূল ডিজিটাল ঘড়ির পাইথন সোর্স কোড
├── installer.py                     # ইনস্টলেশন উইজার্ডের পাইথন সোর্স কোড
├── clock.ico                        # অ্যাপের অফিসিয়াল আইকন
├── build.bat                        # ১-ক্লিক অটো বিল্ড স্ক্রিপ্ট (PyInstaller)
├── DesktopDigitalClock_AsR.exe      # পোর্টেবল এক্সিকিউটেবল
├── Setup_DesktopDigitalClock_AsR.exe  # ফুল ইনস্টলার এক্সিকিউটেবল
├── README.md                        # প্রজেক্ট ডকুমেন্টেশন
└── .gitignore                       # গিট ইগনোর কনফিগ
```

---

## 📜 License
This project is licensed under the [MIT License](LICENSE) — free for personal, educational, and commercial use.  
Developed & Signed by **Hamza**. All rights reserved.
