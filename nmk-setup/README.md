# NMK-Ai AGNOS Customization

سكربت تخصيص نظام AGNOS لأجهزة القائد الآلي — الجيل الثالث.

## الاستخدام

على جهاز AGNOS نظيف بعد فلاش:

```bash
cd /data/openpilot/nmk-setup
sudo bash install.sh
```

ثم اخرج وادخل من جديد عبر SSH.

## ماذا يفعل السكربت؟

| الخطوة | الوصف |
|--------|-------|
| 1 | إعادة تحميل partition النظام للكتابة |
| 2 | تثبيت شعار NMK-Ai في شاشة الترحيب SSH |
| 3 | تحديث `flash.comma.ai` → `flash.nmk.ai` |
| 4 | تغيير hostname من `comma-XXXX` إلى `nmk-XXXX` |
| 5 | إنشاء مستخدم `nmk` يشارك `/home/comma` (UID 1000) |
| 6 | إعدادات SSH للسماح بـ login |
| 7 | تخصيص prompt بلون أخضر/أزرق يعرض اسم المستخدم الفعلي |

## ملاحظات

- التعديلات على **system partition** (`/etc/...`).
- **تعيش** عبر إعادة التشغيل العادية.
- **تُمسح** عند `reflash AGNOS` — يجب إعادة تشغيل السكربت.
- يدعم `comma` و `nmk` معاً (نفس الـ UID، نفس مجلد البيت).

## البنية

```
nmk-setup/
├── install.sh                  # السكربت الرئيسي
├── README.md                   # هذا الملف
└── files/
    ├── bashrc-append.txt       # إعدادات PS1
    └── motd/
        ├── 00-comma            # شعار NMK ASCII art
        └── 10-header           # عنوان "Welcome to NMK-Ai"
```

## التحقق بعد التثبيت

```bash
hostname              # nmk-XXXX
whoami                # nmk
ssh nmk@<ip>          # يعمل
echo $PS1             # يحتوي ${LOGNAME}
```
