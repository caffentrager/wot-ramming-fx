# -*- coding: utf-8 -*-
# Copyright (c) 2026 cowboy0416 - MIT License (see LICENSE)
# RammingFxAll: show the KR-1 "improved ramming" health bar effect on every hit
# the player deals. Python 2.7 (World of Tanks client).
#
# How it works (verified in client source 2.4.2):
#   VehicleMarkerPlugin._updateHealthMarker(vehicleID, handle, newHealth,
#                                           damageType, attackReason, animDamage)
#   -> AS3 VehicleMarker.updateHealth plays the ramming effect when
#      animDamage >= 0 and damageType == FROM_PLAYER and attackReason == 'ramming'
#      and (damage dealt) >= animDamage.
#   We rewrite attackReason/animDamage so every player hit satisfies it.

from debug_utils import LOG_NOTE, LOG_CURRENT_EXCEPTION

MOD_NAME = 'RammingFxAll'

# Only rewrite hits dealt by the player (never other players' hits).
ONLY_FROM_PLAYER = True
# A hit triggers the effect/sound when its damage is at least
#   max(MIN_DAMAGE, ALPHA_RATIO * alpha damage of the player's own gun)
# Smaller hits are left untouched (normal health bar behaviour).
# ALPHA_RATIO follows the vehicle automatically (alpha = nominal damage, shots roll +-25%):
#   0    = every hit (no alpha check, only MIN_DAMAGE)
#   1.0  = hits of at least the alpha damage (alpha 320 -> 320+)
#   1.25 = only the best rolls (alpha 320 -> 400)
# It can be changed in-game with CYCLE_KEY or the settings window.
ALPHA_RATIO = 0.0

# Press this key (in the lobby or in battle) to cycle through ALPHA_PRESETS; the choice
# is shown in the battle chat / lobby notifications and saved between sessions
# (<preferences dir>\mods\configs\cowboy0416\ramming_fx_all.json).
# The key can be changed without rebuilding: edit "cycleKey" in that json file
# (e.g. "KEY_F9", "KEY_NUMPAD0", "KEY_BACKSLASH") and restart the game.
# After the last preset the effect is switched OFF; pressing again starts over.
# CYCLE_KEY = '' disables the hotkey.
CYCLE_KEY = 'KEY_F8'
ALPHA_PRESETS = (0.0, 1.0, 1.05, 1.10, 1.15, 1.20, 1.25)  # all hits, alpha +0% ... +25%
# Absolute floor in HP. 1 = no extra floor.
MIN_DAMAGE = 1

# Wwise event played (2D) together with the effect. '' = no sound.
# 'abl_improv_ram' is the KR-1 ramming sound; 'collision_tank_pc' is the generic
# tank collision sound. If the KR-1 one is silent (its sound bank may not be
# loaded), switch to 'collision_tank_pc'.
HIT_SOUND = 'abl_improv_ram'

_installed = False
_lastHealth = {}


def _trackDamage(plugin, vehicleID, newHealth):
    """Return the health lost by vehicleID in this update (tracked for every hit)."""
    import BigWorld
    arenaKey = getattr(BigWorld.player(), 'arenaUniqueID', 0)
    key = (arenaKey, vehicleID)
    prev = _lastHealth.get(key)
    if prev is None:
        vInfo = plugin.sessionProvider.getArenaDP().getVehicleInfo(vehicleID)
        prev = vInfo.vehicleType.maxHealth
    health = max(newHealth, 0)
    _lastHealth[key] = health
    return prev - health


def _getAlpha():
    """Alpha damage of the player's current gun (best armor damage over its shells), 0 if unknown."""
    import BigWorld
    descr = BigWorld.player().getVehicleDescriptor()
    return max(shot.shell.armorDamage[0] for shot in descr.gun.shots)


def _getThreshold():
    """Damage a hit needs to trigger the effect, or None when the effect is switched off."""
    if ALPHA_RATIO is None:
        return None
    threshold = MIN_DAMAGE
    if ALPHA_RATIO > 0:
        try:
            threshold = max(threshold, ALPHA_RATIO * _getAlpha())
        except Exception:
            LOG_CURRENT_EXCEPTION()  # fall back to MIN_DAMAGE
    return threshold


def _describe(ratio):
    if ratio is None:
        return 'OFF'
    if ratio <= 0:
        return 'all hits'
    diff = int(round((ratio - 1.0) * 100))
    text = 'alpha %s%d%% or more' % ('+' if diff >= 0 else '-', abs(diff))
    try:
        text += ' (%d+)' % round(max(MIN_DAMAGE, ratio * _getAlpha()))
    except Exception:
        pass
    return text


def _configPath():
    import os
    from helpers import getPreferencesDirPath
    return os.path.join(getPreferencesDirPath(), 'mods', 'configs', 'cowboy0416', 'ramming_fx_all.json')


def _loadConfig():
    """Restore the last ratio chosen in-game (lobby or battle)."""
    global ALPHA_RATIO, CYCLE_KEY
    import json
    import os
    try:
        path = _configPath()
        if os.path.isfile(path):
            with open(path, 'rb') as f:
                data = json.load(f)
            ratio = data.get('alphaRatio', ALPHA_RATIO)
            if ratio is None or isinstance(ratio, (int, float)):
                ALPHA_RATIO = ratio
            key = data.get('cycleKey', CYCLE_KEY)
            if isinstance(key, basestring):
                CYCLE_KEY = str(key)
        else:
            _saveConfig()  # create the file so the key can be edited
    except Exception:
        LOG_CURRENT_EXCEPTION()


def _saveConfig():
    import json
    import os
    try:
        path = _configPath()
        if not os.path.isdir(os.path.dirname(path)):
            os.makedirs(os.path.dirname(path))
        with open(path, 'wb') as f:
            json.dump({'alphaRatio': ALPHA_RATIO, 'cycleKey': CYCLE_KEY}, f, indent=2)
    except Exception:
        LOG_CURRENT_EXCEPTION()


def _notify(text):
    import BigWorld
    if getattr(BigWorld.player(), 'arena', None) is not None:
        from messenger import MessengerEntry
        MessengerEntry.g_instance.gui.addClientMessage(text)  # battle chat
    else:
        from gui import SystemMessages
        SystemMessages.pushMessage(text)  # lobby notification


def _cycle():
    global ALPHA_RATIO
    # all hits -> +0% ... +25% -> OFF -> all hits ...
    if ALPHA_RATIO is None:
        ALPHA_RATIO = ALPHA_PRESETS[0]
    else:
        ALPHA_RATIO = next((p for p in ALPHA_PRESETS if p > ALPHA_RATIO + 1e-6), None)  # None = OFF
    _saveConfig()
    text = '[%s] %s' % (MOD_NAME, _describe(ALPHA_RATIO))
    LOG_NOTE(text)
    try:
        _notify(text)
    except Exception:
        LOG_CURRENT_EXCEPTION()


def _onKeyDown(event):
    try:
        if event.key == _cycleKey and not (event.isAltDown() or event.isCtrlDown() or event.isShiftDown()):
            _cycle()
    except Exception:
        LOG_CURRENT_EXCEPTION()


_cycleKey = None

# ---- optional settings window (needs the separate "modsSettingsApi" mod) ----
_LINKAGE = 'cowboy0416_RammingFxAll'
_SOUNDS = ('abl_improv_ram', 'collision_tank_pc', '')
_settingsRegistered = False


def _applySettings(s):
    global ALPHA_RATIO, HIT_SOUND
    if not s.get('enabled', True):
        ALPHA_RATIO = None
    elif int(s.get('mode', 0)) == 0:
        ALPHA_RATIO = 0.0  # every hit
    else:
        # slider = how many % above (+) / below (-) the alpha damage a hit must reach (-25..25)
        ALPHA_RATIO = 1.0 + max(-25, min(25, float(s.get('abovePercent', 0)))) / 100.0
    idx = int(s.get('sound', 0))
    if 0 <= idx < len(_SOUNDS):
        HIT_SOUND = _SOUNDS[idx]


def _onSettingsChanged(linkage, newSettings):
    try:
        if linkage == _LINKAGE:
            _applySettings(newSettings)
            _saveConfig()
    except Exception:
        LOG_CURRENT_EXCEPTION()


def _onButtonClicked(linkage, varName, value):
    pass


def _registerSettings():
    """Add a panel to the game's mod settings. Returns True once registered."""
    global _settingsRegistered
    if _settingsRegistered:
        return True
    try:
        from gui.modsSettingsApi import g_modsSettingsApi
    except ImportError:
        return False
    try:
        isAlphaMode = ALPHA_RATIO is not None and ALPHA_RATIO > 0
        percent = int(round(max(-0.25, min(0.25, (ALPHA_RATIO - 1.0))) * 100)) if isAlphaMode else 0
        template = {
            'modDisplayName': 'RammingFxAll (cowboy0416)',
            'enabled': ALPHA_RATIO is not None,
            'column1': [
                {
                    'type': 'Dropdown',
                    'text': '효과가 뜨는 조건',
                    'options': [{'label': '무조건 (모든 피격)'}, {'label': '알파데미지 기준 (아래 %)'}],
                    'width': 200,
                    'value': 1 if isAlphaMode else 0,
                    'varName': 'mode',
                },
                {
                    'type': 'Slider',
                    'text': '알파데미지 대비 몇 % 이상이어야 효과 (알파 320 기준: -25% = 240, 0% = 320, +25% = 400)',
                    'minimum': -25,
                    'maximum': 25,
                    'snapInterval': 1,
                    'value': percent,
                    'format': '{{value}}%',
                    'varName': 'abovePercent',
                },
            ],
            'column2': [
                {
                    'type': 'Dropdown',
                    'text': '효과와 함께 나는 소리',
                    'options': [{'label': 'KR-1 램밍'}, {'label': '일반 충돌'}, {'label': '없음'}],
                    'width': 200,
                    'value': _SOUNDS.index(HIT_SOUND) if HIT_SOUND in _SOUNDS else 0,
                    'varName': 'sound',
                },
            ],
        }
        saved = g_modsSettingsApi.getModSettings(_LINKAGE, template)
        if saved:
            settings = saved
            g_modsSettingsApi.registerCallback(_LINKAGE, _onSettingsChanged, _onButtonClicked)
        else:
            settings = g_modsSettingsApi.setModTemplate(_LINKAGE, template, _onSettingsChanged, _onButtonClicked)
        _applySettings(settings)
        _settingsRegistered = True
        LOG_NOTE('[%s] settings window registered' % MOD_NAME)
    except Exception:
        LOG_CURRENT_EXCEPTION()
    return _settingsRegistered


def _onAccountShowGUI(ctx):
    _registerSettings()  # retry: modsSettingsApi may load after this mod


def _install():
    global _installed
    if _installed:
        return
    import constants
    from gui.Scaleform.daapi.view.battle.shared.markers2d import settings
    from gui.Scaleform.daapi.view.battle.shared.markers2d.vehicle_plugins import VehicleMarkerPlugin

    original = VehicleMarkerPlugin._updateHealthMarker

    def _updateHealthMarker(self, vehicleID, handle, newHealth, *args):
        try:
            # args = (damageType, attackReason, improvedRammingAnimationDamage)
            if len(args) >= 3:
                dealt = _trackDamage(self, vehicleID, newHealth)
                threshold = _getThreshold()
                if threshold is not None and dealt >= threshold and (not ONLY_FROM_PLAYER or args[0] == settings.DamageType.FROM_PLAYER):
                    args = (args[0], constants.ATTACK_REASON.RAM, MIN_DAMAGE) + tuple(args[3:])
                    if HIT_SOUND:
                        import SoundGroups
                        SoundGroups.g_instance.playSound2D(HIT_SOUND)
        except Exception:
            LOG_CURRENT_EXCEPTION()
        return original(self, vehicleID, handle, newHealth, *args)

    VehicleMarkerPlugin._updateHealthMarker = _updateHealthMarker
    _installed = True
    _loadConfig()
    if CYCLE_KEY:
        global _cycleKey
        import Keys
        from gui import InputHandler
        _cycleKey = getattr(Keys, CYCLE_KEY, None)
        if _cycleKey is None:
            LOG_NOTE('[%s] unknown cycleKey %r (use names like KEY_F9, KEY_NUMPAD0); hotkey disabled' % (MOD_NAME, CYCLE_KEY))
        else:
            InputHandler.g_instance.onKeyDown += _onKeyDown
    if not _registerSettings():
        from PlayerEvents import g_playerEvents
        g_playerEvents.onAccountShowGUI += _onAccountShowGUI
    LOG_NOTE('[%s] health marker hook installed' % MOD_NAME)


def init():
    try:
        _install()
    except Exception:
        LOG_CURRENT_EXCEPTION()


def fini():
    pass
