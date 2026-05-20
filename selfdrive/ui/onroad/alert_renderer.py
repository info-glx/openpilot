import time
import pyray as rl
from dataclasses import dataclass
from cereal import messaging, log
from openpilot.selfdrive.ui.ui_state import ui_state
from openpilot.system.hardware import TICI
from openpilot.system.ui.lib.application import gui_app, FontWeight
from openpilot.system.ui.lib.multilang import tr, display_text, text_is_arabic
from openpilot.system.ui.lib.text_measure import measure_text_cached
from openpilot.system.ui.widgets import Widget
from openpilot.system.ui.widgets.label import Label

AlertSize = log.SelfdriveState.AlertSize
AlertStatus = log.SelfdriveState.AlertStatus

ALERT_MARGIN = 40
ALERT_PADDING = 60
ALERT_LINE_SPACING = 45
ALERT_BORDER_RADIUS = 30

ALERT_FONT_SMALL = 66
ALERT_FONT_MEDIUM = 74
ALERT_FONT_BIG = 88

ALERT_HEIGHTS = {
  AlertSize.small: 271,
  AlertSize.mid: 420,
}

SELFDRIVE_STATE_TIMEOUT = 5  # Seconds
SELFDRIVE_UNRESPONSIVE_TIMEOUT = 10  # Seconds

ALERT_COLORS = {
  AlertStatus.normal: rl.Color(0x15, 0x15, 0x15, 0xF1),
  AlertStatus.userPrompt: rl.Color(0xDA, 0x6F, 0x25, 0xF1),
  AlertStatus.critical: rl.Color(0xC9, 0x22, 0x31, 0xF1),
}

AR_ALERT_TRANSLATIONS = {
  "sunnypilot Unavailable": "القائد الآلي غير متوفر",
  "Waiting to start": "بانتظار التشغيل",
  "TAKE CONTROL IMMEDIATELY": "تحكم بالمركبة فورا",
  "TAKE CONTROL": "تحكم بالمركبة",
  "Take Control": "تحكم بالمركبة",
  "System Unresponsive": "النظام لا يستجيب",
  "Reboot Device": "أعد تشغيل الجهاز",
  "System Initializing": "جاري تهيئة النظام",
  "Be ready to take over at any time": "كن مستعدا للتحكم بالمركبة في أي وقت",
  "Dashcam mode": "وضع كاميرا التسجيل",
  "Dashcam Mode": "وضع كاميرا التسجيل",
  "Dashcam mode for unsupported car": "وضع كاميرا التسجيل لسيارة غير مدعومة",
  "Car Unrecognized": "السيارة غير معروفة",
  "Security Key Not Available": "مفتاح الأمان غير متوفر",
  "BRAKE!": "فرمل!",
  "Emergency Braking: Risk of Collision": "فرملة طارئة :خطر اصطدام",
  "AEB: Risk of Collision": "فرملة الطوارئ :خطر اصطدام",
  "Stock AEB: Risk of Collision": "فرملة الطوارئ الأصلية :خطر اصطدام",
  "Risk of Collision": "خطر اصطدام",
  "Lane Departure Detected": "تم رصد خروج عن المسار",
  "Stock LKAS: Lane Departure Detected": "نظام المسار الأصلي :تم رصد خروج عن المسار",
  "Steering Assist Temporarily Unavailable": "مساعد التوجيه غير متوفر مؤقتا",
  "Steering Temporarily Unavailable": "التوجيه غير متوفر مؤقتا",
  "Vehicle Steering Time Limit": "تم بلوغ حد وقت توجيه المركبة",
  "Pay Attention": "انتبه للطريق",
  "Driver Distracted": "السائق مشتت",
  "Driver Unresponsive": "السائق لا يستجيب",
  "Touch Steering Wheel": "المس عجلة القيادة",
  "Touch Steering Wheel: No Face Detected": "المس عجلة القيادة :لم يتم رصد الوجه",
  "Resume Driving Manually": "استأنف القيادة يدويا",
  "Press Resume to Exit Standstill": "اضغط Resume للخروج من التوقف",
  "Press Resume to Exit Brake Hold": "اضغط Resume للخروج من تثبيت الفرامل",
  "Press Set to Engage": "اضغط Set للتفعيل",
  "Release Brake to Engage": "ارفع قدمك عن الفرامل للتفعيل",
  "Steer Left to Start Lane Change Once Safe": "وجه يسارا لبدء تغيير المسار عند الأمان",
  "Steer Right to Start Lane Change Once Safe": "وجه يمينا لبدء تغيير المسار عند الأمان",
  "Car Detected in Blindspot": "تم رصد مركبة في النقطة العمياء",
  "Changing Lanes": "جاري تغيير المسار",
  "Turn Exceeds Steering Limit": "المنعطف يتجاوز حد التوجيه",
  "Fan Malfunction": "خلل في المروحة",
  "Likely Hardware Issue": "غالبا مشكلة في العتاد",
  "Camera Malfunction": "خلل في الكاميرا",
  "Camera Malfunction: Reboot Your Device": "خلل في الكاميرا :أعد تشغيل الجهاز",
  "Camera Frame Rate Low": "معدل إطارات الكاميرا منخفض",
  "Camera Frame Rate Low: Reboot Your Device": "معدل إطارات الكاميرا منخفض :أعد تشغيل الجهاز",
  "Reboot your Device": "أعد تشغيل الجهاز",
  "Calibration Invalid": "المعايرة غير صحيحة",
  "Calibration Invalid: Remount Device & Recalibrate": "المعايرة غير صحيحة :أعد تركيب الجهاز وعاير من جديد",
  "Calibration Incomplete": "المعايرة غير مكتملة",
  "Calibration in Progress": "المعايرة جارية",
  "Device Remount Detected: Recalibrating": "تم رصد إعادة تركيب الجهاز :جاري إعادة المعايرة",
  "Remount Detected: Recalibrating": "تم رصد إعادة التركيب :جاري إعادة المعايرة",
  "Door Open": "الباب مفتوح",
  "Seatbelt Unlatched": "حزام الأمان غير مربوط",
  "Electronic Stability Control Disabled": "نظام الثبات الإلكتروني معطل",
  "Low Battery": "البطارية منخفضة",
  "Communication Issue Between Processes": "مشكلة اتصال بين عمليات النظام",
  "Low Communication Rate Between Processes": "معدل الاتصال بين عمليات النظام منخفض",
  "System Lagging": "النظام متأخر في الاستجابة",
  "Selfdrive Process Lagging: Reboot Your Device": "عملية القيادة متأخرة :أعد تشغيل الجهاز",
  "Process Not Running": "إحدى العمليات لا تعمل",
  "Radar Error: Restart the Car": "خطأ في الرادار :أعد تشغيل السيارة",
  "Radar Temporarily Unavailable": "الرادار غير متوفر مؤقتا",
  "Driving Model Lagging": "نموذج القيادة متأخر",
  "Sensor Data Invalid": "بيانات الحساسات غير صالحة",
  "Possible Hardware Issue": "قد تكون مشكلة في العتاد",
  "Distraction Level Too High": "مستوى التشتت مرتفع جدا",
  "Excessive Actuation": "تحكم زائد بالمركبة",
  "System Overheated": "النظام مرتفع الحرارة",
  "Gear not D": "القير ليس على وضع D",
  "Cancel Pressed": "تم ضغط زر الإلغاء",
  "Parking Brake Engaged": "فرامل الوقوف مفعلة",
  "Pedal Pressed": "تم ضغط الدواسة",
  "Steering Pressed": "تم الضغط على المقود",
  "Adaptive Cruise Disabled": "مثبت السرعة التكيفي معطل",
  "Invalid LKAS setting": "إعداد نظام المسار غير صحيح",
  "Toggle stock LKAS on or off to engage": "بدل نظام المسار الأصلي للتفعيل",
  "Enable your car's LKAS to engage": "فعل نظام المسار في السيارة للتفعيل",
  "Disable your car's stock LKAS to engage": "عطل نظام المسار الأصلي في السيارة للتفعيل",
  "Switch to Traffic-Aware Cruise Control to engage": "انتقل إلى مثبت السرعة التكيفي للتفعيل",
  "Reverse Gear": "القير على الرجوع",
  "Out of Storage": "مساحة التخزين ممتلئة",
  "Low Memory": "الذاكرة منخفضة",
  "High CPU Usage": "استخدام المعالج مرتفع",
  "Joystick Mode": "وضع عصا التحكم",
  "Longitudinal Maneuver Mode": "وضع المناورة الطولية",
  "Lateral Maneuver Mode": "وضع المناورة الجانبية",
  "Ensure road ahead is clear": "تأكد أن الطريق أمامك واضح",
  "Cruise Fault: Restart the car to engage": "عطل في المثبت :أعد تشغيل السيارة للتفعيل",
  "Cruise Fault": "عطل في مثبت السرعة",
  "Recording Audio Feedback": "جاري تسجيل الملاحظات الصوتية",
  "Turning Left": "انعطاف يسارا",
  "Turning Right": "انعطاف يمينا",
  "Turning": "انعطاف",
  "Changing Lane": "تغيير المسار",
  "Lane Change Left": "تغيير المسار يسارا",
  "Lane Change Right": "تغيير المسار يمينا",
  "openpilot will disengage": "القائد الآلي سيلغي التحكم",
  "openpilot Will Disengage": "القائد الآلي سيلغي التحكم",
  "openpilot Canceled": "تم إلغاء القائد الآلي",
  "openpilot Unavailable": "القائد الآلي غير متاح",
  "Take Control Immediately": "تول القيادة فورا",
  "Steer Left": "اتجه يسارا",
  "Steer Right": "اتجه يمينا",

}


def tr_alert(text: str) -> str:
  if not text:
    return text
  translated = tr(text)
  if translated == text:
    translated = AR_ALERT_TRANSLATIONS.get(text, text)
  return translated  # NMK_KSA: display_text يطبق في _draw_centered (نمط Label)


@dataclass
class Alert:
  text1: str = ""
  text2: str = ""
  size: int = 0
  status: int = 0


ALERT_STARTUP_PENDING = Alert(
  text1=tr_alert("sunnypilot Unavailable"),
  text2=tr_alert("Waiting to start"),
  size=AlertSize.mid,
  status=AlertStatus.normal,
)

ALERT_CRITICAL_TIMEOUT = Alert(
  text1=tr_alert("TAKE CONTROL IMMEDIATELY"),
  text2=tr_alert("System Unresponsive"),
  size=AlertSize.full,
  status=AlertStatus.critical,
)

ALERT_CRITICAL_REBOOT = Alert(
  text1=tr_alert("System Unresponsive"),
  text2=tr_alert("Reboot Device"),
  size=AlertSize.mid,
  status=AlertStatus.normal,
)


class AlertRenderer(Widget):
  def __init__(self):
    super().__init__()
    self.font_regular: rl.Font = gui_app.font(FontWeight.NORMAL)
    self.font_bold: rl.Font = gui_app.font(FontWeight.BOLD)
    # NMK_KSA: نسخ IBMPlexSansArabic لرسم النصوص العربية
    self.font_regular_ar: rl.Font = gui_app.arabic_variant(self.font_regular)
    self.font_bold_ar: rl.Font = gui_app.arabic_variant(self.font_bold)

    self._full_text1_label = Label("", font_size=0, font_weight=FontWeight.BOLD, text_alignment=rl.GuiTextAlignment.TEXT_ALIGN_CENTER,
                                   text_alignment_vertical=rl.GuiTextAlignmentVertical.TEXT_ALIGN_TOP)
    self._full_text2_label = Label("", font_size=ALERT_FONT_BIG, text_alignment=rl.GuiTextAlignment.TEXT_ALIGN_CENTER,
                                   text_alignment_vertical=rl.GuiTextAlignmentVertical.TEXT_ALIGN_TOP)

  def get_alert(self, sm: messaging.SubMaster) -> Alert | None:
    ss = sm['selfdriveState']

    recv_frame = sm.recv_frame['selfdriveState']
    if not sm.updated['selfdriveState']:
      time_since_onroad = time.monotonic() - ui_state.started_time

      waiting_for_startup = recv_frame < ui_state.started_frame
      if waiting_for_startup and time_since_onroad > 5:
        return ALERT_STARTUP_PENDING

      if TICI and not waiting_for_startup:
        ss_missing = time.monotonic() - sm.recv_time['selfdriveState']
        if ss_missing > SELFDRIVE_STATE_TIMEOUT:
          if ss.enabled and (ss_missing - SELFDRIVE_STATE_TIMEOUT) < SELFDRIVE_UNRESPONSIVE_TIMEOUT:
            return ALERT_CRITICAL_TIMEOUT
          return ALERT_CRITICAL_REBOOT

    if ss.alertSize == 0:
      return None

    if recv_frame < ui_state.started_frame:
      return None

    return Alert(
      text1=tr_alert(ss.alertText1),
      text2=tr_alert(ss.alertText2),
      size=ss.alertSize.raw,
      status=ss.alertStatus.raw
    )

  def _render(self, rect: rl.Rectangle):
    alert = self.get_alert(ui_state.sm)

    if gui_app.sunnypilot_ui():
      ui_state.onroad_brightness_handle_alerts(ui_state, alert)

    if not alert:
      return

    alert_rect = self._get_alert_rect(rect, alert.size)
    self._draw_background(alert_rect, alert)

    text_rect = rl.Rectangle(
      alert_rect.x + ALERT_PADDING,
      alert_rect.y + ALERT_PADDING,
      alert_rect.width - 2 * ALERT_PADDING,
      alert_rect.height - 2 * ALERT_PADDING
    )
    self._draw_text(text_rect, alert)

  def _get_alert_rect(self, rect: rl.Rectangle, size: int) -> rl.Rectangle:
    if size == AlertSize.full:
      return rect

    h = ALERT_HEIGHTS.get(size, rect.height)
    return rl.Rectangle(rect.x + ALERT_MARGIN, rect.y + rect.height - h + ALERT_MARGIN,
                        rect.width - ALERT_MARGIN * 2, h - ALERT_MARGIN * 2)

  def _draw_background(self, rect: rl.Rectangle, alert: Alert) -> None:
    color = ALERT_COLORS.get(alert.status, ALERT_COLORS[AlertStatus.normal])

    if alert.size != AlertSize.full:
      roundness = ALERT_BORDER_RADIUS / (min(rect.width, rect.height) / 2)
      rl.draw_rectangle_rounded(rect, roundness, 10, color)
    else:
      rl.draw_rectangle_rec(rect, color)

  def _draw_text(self, rect: rl.Rectangle, alert: Alert) -> None:
    # NMK_KSA: اختر الخط حسب لغة النص
    is_ar = text_is_arabic(alert.text1) or text_is_arabic(alert.text2)
    font_regular = self.font_regular_ar if is_ar else self.font_regular
    font_bold = self.font_bold_ar if is_ar else self.font_bold

    if alert.size == AlertSize.small:
      self._draw_centered(alert.text1, rect, font_bold, ALERT_FONT_MEDIUM)

    elif alert.size == AlertSize.mid:
      self._draw_centered(alert.text1, rect, font_bold, ALERT_FONT_BIG, center_y=False)
      rect.y += ALERT_FONT_BIG + ALERT_LINE_SPACING
      self._draw_centered(alert.text2, rect, font_regular, ALERT_FONT_SMALL, center_y=False)

    else:
      is_long = len(alert.text1) > 15
      font_size1 = 132 if is_long else 177

      top_offset = 200 if is_long or '\n' in alert.text1 else 270
      title_rect = rl.Rectangle(rect.x, rect.y + top_offset, rect.width, 600)
      self._full_text1_label.set_font_size(font_size1)
      self._full_text1_label.set_text(alert.text1)
      self._full_text1_label.render(title_rect)

      bottom_offset = 361 if is_long else 420
      subtitle_rect = rl.Rectangle(rect.x, rect.y + rect.height - bottom_offset, rect.width, 300)
      self._full_text2_label.set_text(alert.text2)
      self._full_text2_label.render(subtitle_rect)

  def _draw_centered(self, text, rect, font, font_size, center_y=True, color=rl.WHITE) -> None:
    text_size = measure_text_cached(font, text, font_size)
    x = rect.x + (rect.width - text_size.x) / 2
    y = rect.y + ((rect.height - text_size.y) / 2 if center_y else 0)
    # NMK_KSA: تطبيق Arabic shaping قبل الرسم (مطابقة ل Label widget)
    rl.draw_text_ex(font, display_text(text), rl.Vector2(x, y), font_size, 0, color)
