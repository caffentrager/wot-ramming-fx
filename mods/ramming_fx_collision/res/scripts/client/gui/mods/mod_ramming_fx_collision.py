# -*- coding: utf-8 -*-
# Copyright (c) 2026 cowboy0416 - MIT License (see LICENSE)
# RammingFxCollision: play the KR-1 improved-ramming collision effects
# (particles + sound) on every vehicle-vs-vehicle collision. Python 2.7.
#
# How it works (verified in client source 2.4.2):
#   Avatar.handleVehicleCollidedVehicle / Avatar.onCollisionWithVehicle
#     -> Vehicle.showVehicleCollisionEffect -> Vehicle.showCollisionEffect(name, ...)
#   showCollisionEffect looks the effect up in self.typeDescriptor.type.effects[name].
#   For the names below we temporarily point that entry at the KR-1's own
#   'rammingCollisionLight' / 'rammingCollisionHeavy' effect list
#   (particles/tank/mechanics/improved_ramming_*.eff + sound abl_improv_ram).
#   Light/Heavy selection stays exactly as the game decides it.

from debug_utils import LOG_NOTE, LOG_CURRENT_EXCEPTION

MOD_NAME = 'RammingFxCollision'

# Vehicle whose collision effects are borrowed.
SOURCE_VEHICLE = 'ussr:R228_KR_1'

# game effect name -> effect name in SOURCE_VEHICLE
EFFECT_MAP = {
    'collisionVehicleLight': 'rammingCollisionLight',
    'collisionVehicleHeavy': 'rammingCollisionHeavy',
    'collisionVehicleHeavy1': 'rammingCollisionHeavy',
    'collisionVehicleHeavy2': 'rammingCollisionHeavy',
    'collisionVehicleHeavy3': 'rammingCollisionHeavy',
}

_installed = False
_sourceEffects = None
_sourceFailed = False
_MISSING = object()


def _getSourceEffects():
    global _sourceEffects, _sourceFailed
    if _sourceEffects is not None:
        return _sourceEffects
    if _sourceFailed:
        return None
    try:
        from items import vehicles
        nationID, vehicleTypeID = vehicles.g_list.getIDsByName(SOURCE_VEHICLE)
        _sourceEffects = vehicles.g_cache.vehicle(nationID, vehicleTypeID).effects
        LOG_NOTE('[%s] loaded effects of %s' % (MOD_NAME, SOURCE_VEHICLE))
    except Exception:
        _sourceFailed = True
        LOG_CURRENT_EXCEPTION()
    return _sourceEffects


def _install():
    global _installed
    if _installed:
        return
    from Vehicle import Vehicle

    original = Vehicle.showCollisionEffect

    def showCollisionEffect(self, hitPos, collisionEffectName='collisionVehicle', collisionNormal=None, isTracks=False, damageFactor=0, impulse=None, pcEnergy=None):
        effects = None
        old = _MISSING
        name = None
        try:
            name = EFFECT_MAP.get(collisionEffectName)
            if name is not None:
                source = _getSourceEffects()
                borrowed = source.get(name) if source else None
                if borrowed:
                    effects = self.typeDescriptor.type.effects
                    old = effects.get(collisionEffectName, _MISSING)
                    effects[collisionEffectName] = borrowed
        except Exception:
            LOG_CURRENT_EXCEPTION()
            effects = None
        try:
            return original(self, hitPos, collisionEffectName, collisionNormal, isTracks, damageFactor, impulse, pcEnergy)
        finally:
            if effects is not None:
                if old is _MISSING:
                    effects.pop(collisionEffectName, None)
                else:
                    effects[collisionEffectName] = old

    Vehicle.showCollisionEffect = showCollisionEffect
    _installed = True
    LOG_NOTE('[%s] collision effect hook installed' % MOD_NAME)


def init():
    try:
        _install()
    except Exception:
        LOG_CURRENT_EXCEPTION()


def fini():
    pass
