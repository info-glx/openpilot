from importlib.resources import files
import json
import os
import re
import unicodedata
from openpilot.common.basedir import BASEDIR
from openpilot.common.swaglog import cloudlog

try:
  from openpilot.common.params import Params
except ImportError:
  Params = None

SYSTEM_UI_DIR = os.path.join(BASEDIR, "system", "ui")
UI_DIR = files("openpilot.selfdrive.ui")
TRANSLATIONS_DIR = UI_DIR.joinpath("translations")
LANGUAGES_FILE = TRANSLATIONS_DIR.joinpath("languages.json")

UNIFONT_LANGUAGES = [
  "th",
  "zh-CHT",
  "zh-CHS",
  "ko",
  "ja",
]

# Plural form selectors for supported languages
PLURAL_SELECTORS = {
  'en': lambda n: 0 if n == 1 else 1,
  'de': lambda n: 0 if n == 1 else 1,
  'fr': lambda n: 0 if n <= 1 else 1,
  'pt-BR': lambda n: 0 if n <= 1 else 1,
  'es': lambda n: 0 if n == 1 else 1,
  'tr': lambda n: 0 if n == 1 else 1,
  'uk': lambda n: 0 if n % 10 == 1 and n % 100 != 11 else (1 if 2 <= n % 10 <= 4 and not 12 <= n % 100 <= 14 else 2),
  'ar': lambda n: 0 if n == 0 else (1 if n == 1 else (2 if n == 2 else (3 if 3 <= n % 100 <= 10 else (4 if 11 <= n % 100 <= 99 else 5)))),
  'th': lambda n: 0,
  'zh-CHT': lambda n: 0,
  'zh-CHS': lambda n: 0,
  'ko': lambda n: 0,
  'ja': lambda n: 0,
}

_ARABIC_FORMS = {
  '\u0621': ('\ufe80', None, None, None), '\u0622': ('\ufe81', '\ufe82', None, None),
  '\u0623': ('\ufe83', '\ufe84', None, None), '\u0624': ('\ufe85', '\ufe86', None, None),
  '\u0625': ('\ufe87', '\ufe88', None, None), '\u0626': ('\ufe89', '\ufe8a', '\ufe8b', '\ufe8c'),
  '\u0627': ('\ufe8d', '\ufe8e', None, None), '\u0628': ('\ufe8f', '\ufe90', '\ufe91', '\ufe92'),
  '\u0629': ('\ufe93', '\ufe94', None, None), '\u062a': ('\ufe95', '\ufe96', '\ufe97', '\ufe98'),
  '\u062b': ('\ufe99', '\ufe9a', '\ufe9b', '\ufe9c'), '\u062c': ('\ufe9d', '\ufe9e', '\ufe9f', '\ufea0'),
  '\u062d': ('\ufea1', '\ufea2', '\ufea3', '\ufea4'), '\u062e': ('\ufea5', '\ufea6', '\ufea7', '\ufea8'),
  '\u062f': ('\ufea9', '\ufeaa', None, None), '\u0630': ('\ufeab', '\ufeac', None, None),
  '\u0631': ('\ufead', '\ufeae', None, None), '\u0632': ('\ufeaf', '\ufeb0', None, None),
  '\u0633': ('\ufeb1', '\ufeb2', '\ufeb3', '\ufeb4'), '\u0634': ('\ufeb5', '\ufeb6', '\ufeb7', '\ufeb8'),
  '\u0635': ('\ufeb9', '\ufeba', '\ufebb', '\ufebc'), '\u0636': ('\ufebd', '\ufebe', '\ufebf', '\ufec0'),
  '\u0637': ('\ufec1', '\ufec2', '\ufec3', '\ufec4'), '\u0638': ('\ufec5', '\ufec6', '\ufec7', '\ufec8'),
  '\u0639': ('\ufec9', '\ufeca', '\ufecb', '\ufecc'), '\u063a': ('\ufecd', '\ufece', '\ufecf', '\ufed0'),
  '\u0641': ('\ufed1', '\ufed2', '\ufed3', '\ufed4'), '\u0642': ('\ufed5', '\ufed6', '\ufed7', '\ufed8'),
  '\u0643': ('\ufed9', '\ufeda', '\ufedb', '\ufedc'), '\u0644': ('\ufedd', '\ufede', '\ufedf', '\ufee0'),
  '\u0645': ('\ufee1', '\ufee2', '\ufee3', '\ufee4'), '\u0646': ('\ufee5', '\ufee6', '\ufee7', '\ufee8'),
  '\u0647': ('\ufee9', '\ufeea', '\ufeeb', '\ufeec'), '\u0648': ('\ufeed', '\ufeee', None, None),
  '\u0649': ('\ufeef', '\ufef0', None, None), '\u064a': ('\ufef1', '\ufef2', '\ufef3', '\ufef4'),
  '\u0671': ('\ufb50', '\ufb51', None, None), '\u067e': ('\ufb56', '\ufb57', '\ufb58', '\ufb59'),
  '\u0686': ('\ufb7a', '\ufb7b', '\ufb7c', '\ufb7d'), '\u06a4': ('\ufb6a', '\ufb6b', '\ufb6c', '\ufb6d'),
  '\u06af': ('\ufb92', '\ufb93', '\ufb94', '\ufb95'), '\u06cc': ('\ufbfc', '\ufbfd', '\ufbfe', '\ufbff'),
}
_ARABIC_DIACRITICS = set(chr(c) for c in range(0x064b, 0x0660))
_ARABIC_RANGES = ((0x0600, 0x06ff), (0x0750, 0x077f), (0x08a0, 0x08ff), (0xfb50, 0xfdff), (0xfe70, 0xfeff))


_UNIFONT_CHAR_RANGES = (
  (0x0E00, 0x0E7F),  # Thai
  (0x3040, 0x30FF), (0x31F0, 0x31FF),  # Japanese kana
  (0x3400, 0x4DBF), (0x4E00, 0x9FFF), (0xF900, 0xFAFF),  # CJK ideographs
  (0x1100, 0x11FF), (0x3130, 0x318F), (0xAC00, 0xD7AF),  # Hangul
)


def text_requires_unifont(text: str) -> bool:
  for ch in text:
    cp = ord(ch)
    if any(start <= cp <= end for start, end in _UNIFONT_CHAR_RANGES):
      return True
  return False


def text_is_arabic(text: str) -> bool:
  for ch in text:
    cp = ord(ch)
    if any(start <= cp <= end for start, end in _ARABIC_RANGES):
      return True
  return False


def _is_arabic_char(ch: str) -> bool:
  cp = ord(ch)
  return any(start <= cp <= end for start, end in _ARABIC_RANGES)


def _is_strong_ltr(ch: str) -> bool:
  return unicodedata.bidirectional(ch) in ('L',)


def _can_connect_before(ch: str) -> bool:
  forms = _ARABIC_FORMS.get(ch)
  return bool(forms and forms[1])


def _can_connect_after(ch: str) -> bool:
  forms = _ARABIC_FORMS.get(ch)
  return bool(forms and forms[2])


def _shape_arabic_run(text: str) -> str:
  chars = list(text)
  shaped: list[str] = []
  for i, ch in enumerate(chars):
    forms = _ARABIC_FORMS.get(ch)
    if not forms:
      shaped.append(ch)
      continue

    prev_ch = next((chars[j] for j in range(i - 1, -1, -1) if chars[j] not in _ARABIC_DIACRITICS), '')
    next_ch = next((chars[j] for j in range(i + 1, len(chars)) if chars[j] not in _ARABIC_DIACRITICS), '')
    connect_prev = _can_connect_after(prev_ch) and _can_connect_before(ch)
    connect_next = _can_connect_after(ch) and _can_connect_before(next_ch)

    if connect_prev and connect_next and forms[3]:
      shaped.append(forms[3])
    elif connect_prev and forms[1]:
      shaped.append(forms[1])
    elif connect_next and forms[2]:
      shaped.append(forms[2])
    else:
      shaped.append(forms[0])
  return ''.join(shaped)


def _first_strong_is_arabic(text: str) -> bool:
  for ch in text:
    if _is_arabic_char(ch):
      return True
    if _is_strong_ltr(ch):
      return False
  return False


def _shape_arabic_for_ltr_renderer(text: str) -> str:
  if not any(_is_arabic_char(ch) for ch in text):
    return text

  runs: list[tuple[bool, str]] = []
  current: list[str] = []
  current_is_arabic: bool | None = None

  for ch in text:
    is_arabic = _is_arabic_char(ch) or ch in _ARABIC_DIACRITICS
    if current and is_arabic != current_is_arabic:
      runs.append((bool(current_is_arabic), ''.join(current)))
      current = []
    current.append(ch)
    current_is_arabic = is_arabic

  if current:
    runs.append((bool(current_is_arabic), ''.join(current)))

  visual_runs = []
  for is_arabic, run in runs:
    visual_runs.append(_shape_arabic_run(run)[::-1] if is_arabic else run)

  if _first_strong_is_arabic(text):
    visual_runs.reverse()
  return ''.join(visual_runs)


def _parse_quoted(s: str) -> str:
  """Parse a PO-format quoted string."""
  s = s.strip()
  if not (s.startswith('"') and s.endswith('"')):
    raise ValueError(f"Expected quoted string: {s!r}")
  s = s[1:-1]
  result: list[str] = []
  i = 0
  while i < len(s):
    if s[i] == '\\' and i + 1 < len(s):
      c = s[i + 1]
      if c == 'n':
        result.append('\n')
      elif c == 't':
        result.append('\t')
      elif c == '"':
        result.append('"')
      elif c == '\\':
        result.append('\\')
      else:
        result.append(s[i:i + 2])
      i += 2
    else:
      result.append(s[i])
      i += 1
  return ''.join(result)


def load_translations(path) -> tuple[dict[str, str], dict[str, list[str]]]:
  """Parse a .po file and return (translations, plurals) dicts.

  translations: msgid -> msgstr
  plurals: msgid -> [msgstr[0], msgstr[1], ...]
  """
  with path.open(encoding='utf-8') as f:
    lines = f.readlines()

  translations: dict[str, str] = {}
  plurals: dict[str, list[str]] = {}

  # Parser state
  msgid = msgid_plural = msgstr = ""
  msgstr_plurals: dict[int, str] = {}
  field: str | None = None
  plural_idx = 0

  def finish():
    nonlocal msgid, msgid_plural, msgstr, msgstr_plurals, field
    if msgid:  # skip header (empty msgid)
      if msgid_plural:
        max_idx = max(msgstr_plurals.keys()) if msgstr_plurals else 0
        plurals[msgid] = [msgstr_plurals.get(i, '') for i in range(max_idx + 1)]
      else:
        if msgstr:
          translations[msgid] = msgstr
    msgid = msgid_plural = msgstr = ""
    msgstr_plurals = {}
    field = None

  for raw in lines:
    line = raw.strip()

    if not line:
      finish()
      continue

    if line.startswith('#'):
      continue

    if line.startswith('msgid_plural '):
      msgid_plural = _parse_quoted(line[len('msgid_plural '):])
      field = 'msgid_plural'
      continue

    if line.startswith('msgid '):
      msgid = _parse_quoted(line[len('msgid '):])
      field = 'msgid'
      continue

    m = re.match(r'msgstr\[(\d+)]\s+(.*)', line)
    if m:
      plural_idx = int(m.group(1))
      msgstr_plurals[plural_idx] = _parse_quoted(m.group(2))
      field = 'msgstr_plural'
      continue

    if line.startswith('msgstr '):
      msgstr = _parse_quoted(line[len('msgstr '):])
      field = 'msgstr'
      continue

    if line.startswith('"'):
      val = _parse_quoted(line)
      if field == 'msgid':
        msgid += val
      elif field == 'msgid_plural':
        msgid_plural += val
      elif field == 'msgstr':
        msgstr += val
      elif field == 'msgstr_plural':
        msgstr_plurals[plural_idx] += val

  finish()
  return translations, plurals


class Multilang:
  def __init__(self):
    self._params = Params() if Params is not None else None
    self._language: str = "ar"
    self.languages: dict[str, str] = {}
    self.codes: dict[str, str] = {}
    self._translations: dict[str, str] = {}
    self._plurals: dict[str, list[str]] = {}
    self._plural_selector = PLURAL_SELECTORS.get('en', lambda n: 0)
    self._load_languages()

  @property
  def language(self) -> str:
    return self._language

  def requires_unifont(self) -> bool:
    """Certain languages require unifont to render their glyphs."""
    return self._language in UNIFONT_LANGUAGES

  def setup(self):
    try:
      po_path = TRANSLATIONS_DIR.joinpath(f'app_{self._language}.po')
      self._translations, self._plurals = load_translations(po_path)
      self._plural_selector = PLURAL_SELECTORS.get(self._language, lambda n: 0)
      cloudlog.debug(f"Loaded translations for language: {self._language}")
    except FileNotFoundError:
      cloudlog.error(f"No translation file found for language: {self._language}, using default.")
      self._translations = {}
      self._plurals = {}

  def change_language(self, language_code: str) -> None:
    self._params.put("LanguageSetting", language_code)
    self._language = language_code
    self.setup()

  def tr(self, text: str) -> str:
    return self._translations.get(text, text) or text

  def trn(self, singular: str, plural: str, n: int) -> str:
    if singular in self._plurals:
      idx = self._plural_selector(n)
      forms = self._plurals[singular]
      if idx < len(forms) and forms[idx]:
        return forms[idx]
    return singular if n == 1 else plural

  def display_text(self, text: str) -> str:
    # NMK_KSA: طبّق Arabic shaping على أي نص يحتوي على عربي، حتى لو لغة النظام ليست "ar"
    # ضروري لأن AR_ALERT_TRANSLATIONS يرجع نصاً عربياً بغض النظر عن إعدادات اللغة
    if self._language == "ar" or text_is_arabic(text):
      return _shape_arabic_for_ltr_renderer(text)
    return text

  def _load_languages(self):
    with LANGUAGES_FILE.open(encoding='utf-8') as f:
      self.languages = json.load(f)
    self.codes = {v: k for k, v in self.languages.items()}

    if self._params is not None:
      lang = str(self._params.get("LanguageSetting")).removeprefix("main_")
      if lang in self.codes:
        self._language = lang


multilang = Multilang()
multilang.setup()

tr, trn = multilang.tr, multilang.trn
display_text = multilang.display_text


# no-op marker for static strings translated later
def tr_noop(s: str) -> str:
  return s
