# wot-ramming-fx

World of Tanks 클라이언트 모드 2종 (작성자: **cowboy0416**, MIT License).
Two small World of Tanks client mods by cowboy0416. Written against client **2.4.2 (EU)**; not tested on other versions.

두 모드는 독립적이라 각각 따로 설치/제거할 수 있습니다.

## 1. RammingFxAll (`mods/ramming_fx_all`)
내가 주는 모든 피해에 KR-1 램밍 체력바 이펙트 + 소리.
- `VehicleMarkerPlugin._updateHealthMarker`를 후킹: 피해 종류를 `ramming`, 최소 데미지를 `MIN_DAMAGE`로 바꿔 AS3 마커의 이펙트 조건을 만족시킵니다.
- `HIT_SOUND`(기본 `abl_improv_ram`)를 이펙트와 함께 2D로 재생합니다. 소리가 안 나면 `collision_tank_pc`로 바꾸세요. `''`이면 소리가 꺼집니다.
- 설정 상수는 `mod_ramming_fx_all.py` 상단: `ONLY_FROM_PLAYER`, `MIN_DAMAGE`, `HIT_SOUND`.

## 2. RammingFxCollision (`mods/ramming_fx_collision`)
전차끼리 충돌할 때 KR-1의 램밍 충돌 파티클(`improved_ramming_light/heavy.eff`)과 소리(`abl_improv_ram`) 재생.
- `Vehicle.showCollisionEffect`를 후킹: `collisionVehicle*` 이름일 때 KR-1의 `rammingCollisionLight/Heavy`를 그 호출 동안만 빌려 씁니다. Light/Heavy 선택은 게임 기본 로직 그대로입니다.
- 지형/오브젝트 충돌과 서버가 보내는 램밍 이펙트(`rammingCollision*`)는 건드리지 않습니다.
- 첫 충돌 때 KR-1 데이터를 한 번 로드합니다(잠깐 끊길 수 있음).

## 빌드 (Python 2.7 필요)
WoT 클라이언트는 Python 2.7 바이트코드만 읽으므로 Python 2.7로 빌드해야 합니다.
```
python27 build.py ramming_fx_all 1.1.0
python27 build.py ramming_fx_collision 1.0.0
```
결과: `dist/cowboy0416.<이름>_<버전>.wotmod` (압축 없는 zip)

## 설치
`.wotmod` 파일을 `<게임폴더>\mods\<게임버전>\` 에 복사합니다. `python.log`에서 로딩 확인:
- `[RammingFxAll] health marker hook installed`
- `[RammingFxCollision] collision effect hook installed` (첫 충돌 뒤 `loaded effects of ussr:R228_KR_1`)

## 주의
- **테스트 상태**: 클라이언트 소스를 읽고 작성했으며, 실제 게임에서의 동작은 사용자 테스트로 확인 중입니다.
- 이펙트/소리만 바꾸는 외형 모드이며 게임 성능이나 정보를 바꾸지 않습니다. 그래도 사용 전 공식 [금지 모드 안내](https://worldoftanks.com/content/guide/fair_play/prohibited_mods)를 확인하세요.
- 이 저장소는 Wargaming과 무관한 비공식 모드이며, 게임 파일이나 에셋을 포함하지 않습니다. 모드는 설치된 클라이언트의 KR-1 데이터를 실행 시점에 참조할 뿐입니다.
