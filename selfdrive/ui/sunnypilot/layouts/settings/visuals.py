"""
Copyright (c) 2021-, Haibin Wen, sunnypilot, and a number of other contributors.

This file is part of sunnypilot and is licensed under the MIT License.
See the LICENSE.md file in the root directory for more details.
"""
from openpilot.common.params import Params
from openpilot.selfdrive.ui.ui_state import ui_state
from openpilot.system.ui.lib.multilang import tr, tr_noop
from openpilot.system.ui.sunnypilot.widgets.list_view import toggle_item_sp, multiple_button_item_sp
from openpilot.system.ui.widgets.scroller_tici import Scroller
from openpilot.system.ui.widgets import Widget

CHEVRON_INFO_DESCRIPTION = {
  "enabled": tr_noop("Display useful metrics below the chevron that tracks the lead car " +
                     "تنطبق فقط على السيارات ذات التحكم الطولي للقائد الآلي."),
  "disabled": tr_noop("تتطلب هذه الميزة تفعيل التحكم الطولي للقائد الآلي.")
}


class VisualsLayout(Widget):
  def __init__(self):
    super().__init__()

    self._params = Params()
    items = self._initialize_items()
    self._scroller = Scroller(items, line_separator=True, spacing=0)

  def _initialize_items(self):
    self._toggle_defs = {
      "BlindSpot": (
        lambda: tr("Show Blind Spot Warnings"),
        tr("ØªÙØ¹ÙÙ ÙØ°Ø§ Ø³ÙØ¹Ø±Ø¶ ØªØ­Ø°ÙØ±Ø§Øª Ø¹ÙØ¯ Ø§ÙØªØ´Ø§Ù ÙØ±ÙØ¨Ø© ÙÙ Ø§ÙÙÙØ·Ø© Ø§ÙØ¹ÙÙØ§Ø¡ Ø·Ø§ÙÙØ§ Ø£Ù Ø³ÙØ§Ø±ØªÙ ØªØ¯Ø¹Ù ÙØ¸Ø§Ù BSM."),
        None,
      ),
      "TorqueBar": (
        lambda: tr("Steering Arc"),
        tr("عرض قوس التوجيه على شاشة القيادة عند تفعيل التحكم الجانبي."),
        None,
      ),
      "RainbowMode": (
        lambda: tr("Enable Tesla Rainbow Mode"),
        tr("ØªØ£Ø«ÙØ± ÙÙØ³ ÙØ²Ø­ Ø¬ÙÙÙ Ø¹ÙÙ Ø§ÙÙØ³Ø§Ø± Ø§ÙØ°Ù ÙØ±ÙØ¯ Ø§ÙÙÙÙØ°Ø¬ Ø§ØªØ®Ø§Ø°Ù. ÙØ§ ÙØ¤Ø«Ø± Ø¹ÙÙ Ø§ÙÙÙØ§Ø¯Ø© Ø¨Ø£Ù Ø´ÙÙ."),
        None,
      ),
      "StandstillTimer": (
        lambda: tr("Enable Standstill Timer"),
        tr("عرض مؤقت على واجهة HUD عندما تكون السيارة متوقفة."),
        None,
      ),
      "RoadNameToggle": (
        lambda: tr("Display Road Name"),
        tr("يعرض اسم الطريق الذي تسير عليه السيارة.<br>يجب تحميل قاعدة بيانات OpenStreetMap للموقع من لوحة OSM لجلب اسم الطريق."),
        None,
      ),
      "GreenLightAlert": (
        lambda: tr("Green Traffic Light Alert (Beta)"),
        tr("سيشتغل تنبيه صوتي ورسالة على الشاشة عندما تتحول الإشارة المرورية التي تنتظرها " +
           "إلى الأخضر ولا توجد أمامك مركبة." +
           "<br>ملاحظة: هذا التنبيه مصمم كإشعار فقط. " +
           "تقع على السائق مسؤولية مراقبة المحيط واتخاذ القرارات المناسبة."),
        None,
      ),
      "LeadDepartAlert": (
        lambda: tr("Lead Departure Alert (Beta)"),
        tr("سيشتغل تنبيه صوتي ورسالة على الشاشة عند التوقف وتحرك المركبة أمامك." +
           "<br>ملاحظة: هذا التنبيه مصمم كإشعار فقط. " +
           "تقع على السائق مسؤولية مراقبة المحيط واتخاذ القرارات المناسبة."),
        None,
      ),
      "TrueVEgoUI": (
        lambda: tr("Speedometer: Always Display True Speed"),
        tr("للسيارات المتوافقة، عرض السرعة الحقيقية للمركبة دائما من مستشعرات سرعة العجلات."),
        None,
      ),
      "HideVEgoUI": (
        lambda: tr("Speedometer: Hide from Onroad Screen"),
        tr("عند التفعيل، لا يتم عرض عداد السرعة على شاشة القيادة."),
        None,
      ),
      "ShowTurnSignals": (
        lambda: tr("Display Turn Signals"),
        tr("عند التفعيل، يتم رسم مؤشرات الانعطاف المرئية على شاشة HUD."),
        None,
      ),
      "RocketFuel": (
        lambda: tr("Real-time Acceleration Bar"),
        tr("Ø¹Ø±Ø¶ ÙØ¤Ø´Ø± Ø¹ÙÙ Ø§ÙØ¬Ø§ÙØ¨ Ø§ÙØ£ÙØ³Ø± ÙÙ Ø§ÙØ´Ø§Ø´Ø© ÙØ¥Ø¸ÙØ§Ø± Ø§ÙØªØ³Ø§Ø±Ø¹ ÙØ§ÙØªØ¨Ø§Ø·Ø¤ Ø§ÙÙÙØ±Ù ÙÙÙØ±ÙØ¨Ø©. ÙØ¹Ø±Ø¶ ÙØ§ ØªÙØ¹ÙÙ Ø§ÙØ³ÙØ§Ø±Ø© Ø­Ø§ÙÙØ§Ø ÙÙÙØ³ ÙØ§ ÙØ·ÙØ¨Ù Ø§ÙÙØ®Ø·Ø·."),
        None,
      ),
    }
    self._toggles = {}
    for param, (title, desc, callback) in self._toggle_defs.items():
      toggle = toggle_item_sp(
        title=title,
        description=desc,
        param=param,
        initial_state=ui_state.params.get_bool(param),
        callback=callback,
      )
      self._toggles[param] = toggle

    self._chevron_info = multiple_button_item_sp(
      title=lambda: tr("Display Metrics Below Chevron"),
      description="",
      buttons=[lambda: tr("Off"), lambda: tr("Distance"), lambda: tr("Speed"), lambda: tr("Time"), lambda: tr("All")],
      param="ChevronInfo",
      inline=False
    )
    self._dev_ui_info = multiple_button_item_sp(
      title=lambda: tr("Developer UI"),
      description=lambda: tr("Display real-time parameters and metrics from various sources."),
      buttons=[lambda: tr("Off"), lambda: tr("Bottom"), lambda: tr("Right"), lambda: tr("Right & Bottom")],
      param="DevUIInfo",
      button_width=350,
      inline=False
    )

    items = list(self._toggles.values()) + [
      self._chevron_info,
      self._dev_ui_info,
    ]
    return items

  def _update_state(self):
    super()._update_state()

    for param in self._toggle_defs:
      self._toggles[param].action_item.set_state(self._params.get_bool(param))

    self._dev_ui_info.action_item.set_selected_button(ui_state.params.get("DevUIInfo", return_default=True))

    if ui_state.has_longitudinal_control:
      self._chevron_info.set_description(tr(CHEVRON_INFO_DESCRIPTION["enabled"]))
      self._chevron_info.action_item.set_selected_button(ui_state.params.get("ChevronInfo", return_default=True))
      self._chevron_info.action_item.set_enabled(True)
    else:
      self._chevron_info.set_description(tr(CHEVRON_INFO_DESCRIPTION["disabled"]))
      self._chevron_info.action_item.set_enabled(False)
      ui_state.params.put("ChevronInfo", 0)

  def _render(self, rect):
    self._scroller.render(rect)

  def show_event(self):
    self._scroller.show_event()
    if not ui_state.has_longitudinal_control:
      self._chevron_info.set_description(tr(CHEVRON_INFO_DESCRIPTION["disabled"]))
      self._chevron_info.show_description(True)
