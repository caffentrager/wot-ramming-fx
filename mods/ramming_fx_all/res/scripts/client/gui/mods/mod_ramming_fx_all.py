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
# Minimum damage that triggers the effect (AS3 compares: damage >= this value).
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
                dealt = _trackDamage(self, vehicleID, newHealth) if HIT_SOUND else 0
                if not ONLY_FROM_PLAYER or args[0] == settings.DamageType.FROM_PLAYER:
                    args = (args[0], constants.ATTACK_REASON.RAM, MIN_DAMAGE) + tuple(args[3:])
                    if HIT_SOUND and dealt >= MIN_DAMAGE:
                        import SoundGroups
                        SoundGroups.g_instance.playSound2D(HIT_SOUND)
        except Exception:
            LOG_CURRENT_EXCEPTION()
        return original(self, vehicleID, handle, newHealth, *args)

    VehicleMarkerPlugin._updateHealthMarker = _updateHealthMarker
    _installed = True
    LOG_NOTE('[%s] health marker hook installed' % MOD_NAME)


def init():
    try:
        _install()
    except Exception:
        LOG_CURRENT_EXCEPTION()


def fini():
    pass
