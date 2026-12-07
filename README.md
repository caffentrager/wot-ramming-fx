# wot-ramming-fx

World of Tanks 클라이언트 모드 2종 (작성자: **cowboy0416**, MIT License).
Two small World of Tanks client mods by cowboy0416. Written against client **2.4.2 (EU)**; not tested on other versions.

두 모드는 독립적이라 각각 따로 설치/제거할 수 있습니다.

## 1. RammingFxAll (`mods/ramming_fx_all`)
내가 주는 피해에 KR-1 램밍 체력바 이펙트 + 소리를 띄웁니다. 어느 정도 피해부터 띄울지 정할 수 있습니다.

- `VehicleMarkerPlugin._updateHealthMarker`를 후킹해 피해 종류를 `ramming`으로 바꿔 AS3 마커의 이펙트 조건을 만족시킵니다.
- 이펙트와 함께 소리(기본 `abl_improv_ram`)를 2D로 재생합니다.

### 언제 뜨는가 (알파데미지 기준)
알파데미지는 **지금 타고 있는 전차의 포**에서 자동으로 읽습니다(전차를 바꿔도 따로 설정할 필요 없음). 한 방 피해가 아래 기준 이상일 때만 뜨고, 기준 미만은 원래 체력바 그대로입니다.

| 설정 | 알파 320 기준 |
|---|---|
| 모든 피격 | 전부 |
| 알파 +0% | 320 이상 |
| 알파 +10% | 352 이상 |
| 알파 +25% | 400 이상 |

알파데미지는 ±25% 편차가 있어서, +25%는 가장 높게 나온 경우만 뜨는 설정입니다. 설정창에서는 -25%~+25%를 1% 단위로 고를 수 있습니다.

### 설정 바꾸는 법
1. **F8 키 (로비/전투 어디서든)**: 누를 때마다 `모든 피격 → +0% → +5% → +10% → +15% → +20% → +25% → 끔 → …` 순서로 바뀌고, 전투 채팅(또는 로비 알림)에 현재 기준이 표시됩니다.
2. **설정창 (선택)**: [modsSettingsApi](https://github.com/izeberg/modssettingsapi)가 설치돼 있으면 게임 설정의 모드 항목에 패널이 생깁니다. 효과 켜기/끄기, 조건(무조건/알파 기준), 슬라이더(-25~+25%), 소리(KR-1 램밍 / 일반 충돌 / 없음)를 고릅니다. 이 모드는 따로 설치해야 하며 없어도 F8 키로 쓸 수 있습니다.
3. **설정 파일**: 바꾼 값은 `<게임 설정 폴더>\mods\configs\cowboy0416\ramming_fx_all.json`에 저장되어 다음 실행에도 유지됩니다.
   - `alphaRatio`: `0`=모든 피격, `1.0`=알파 이상, `1.25`=알파+25%, `null`=끔
   - `cycleKey`: 순환 키 이름(`KEY_F9`, `KEY_NUMPAD0` 등). 바꾸고 게임을 다시 시작하세요.

기본값은 "모든 피격"입니다. 코드 상단 상수(`ONLY_FROM_PLAYER`, `MIN_DAMAGE`, `HIT_SOUND` 등)로도 조정할 수 있습니다. 소리가 안 나면 `HIT_SOUND`를 `collision_tank_pc`로 바꾸세요.

## 2. RammingFxCollision (`mods/ramming_fx_collision`)
전차끼리 충돌할 때 KR-1의 램밍 충돌 파티클(`improved_ramming_light/heavy.eff`)과 소리(`abl_improv_ram`) 재생.
- `Vehicle.showCollisionEffect`를 후킹: `collisionVehicle*` 이름일 때 KR-1의 `rammingCollisionLight/Heavy`를 그 호출 동안만 빌려 씁니다. Light/Heavy 선택은 게임 기본 로직 그대로입니다.
- 지형/오브젝트 충돌과 서버가 보내는 램밍 이펙트(`rammingCollision*`)는 건드리지 않습니다.
- 첫 충돌 때 KR-1 데이터를 한 번 로드합니다(잠깐 끊길 수 있음).

## 빌드 (Python 2.7 필요)
WoT 클라이언트는 Python 2.7 바이트코드만 읽으므로 Python 2.7로 빌드해야 합니다.
```
python27 build.py ramming_fx_all 1.2.0
python27 build.py ramming_fx_collision 1.0.0
```
결과: `dist/cowboy0416.<이름>_<버전>.wotmod` (압축 없는 zip)

## 설치
`.wotmod` 파일을 `<게임폴더>\mods\<게임버전>\` 에 복사합니다. 같은 모드의 예전 버전 파일은 지우세요. `python.log`에서 로딩 확인:
- `[RammingFxAll] health marker hook installed` (설정창 연동 시 `settings window registered`)
- `[RammingFxCollision] collision effect hook installed` (첫 충돌 뒤 `loaded effects of ussr:R228_KR_1`)

## 주의
- **테스트 상태**: 클라이언트 소스를 읽고 작성했으며, 실제 게임에서의 동작은 사용자 테스트로 확인 중입니다. 특히 소리 재생, 충돌 모드, 설정창 연동은 아직 게임에서 확인되지 않았습니다.
- **다른 모드와의 호환**: RammingFxAll은 게임의 차량 표식(머리 위 체력바) 처리 함수를 후킹합니다. 같은 부분을 건드리는 다른 표식(마커) 모드와 함께 쓰면 **작동하지 않거나 서로 충돌할 수 있습니다.** 문제가 생기면 다른 표식 모드를 빼고 확인해 보세요. / May not work, or may conflict, when used together with other vehicle-marker mods that hook the same code.
- 이펙트/소리만 바꾸는 외형 모드이며 게임 성능이나 정보를 바꾸지 않습니다. 그래도 사용 전 공식 [금지 모드 안내](https://worldoftanks.com/content/guide/fair_play/prohibited_mods)를 확인하세요.
- 이 저장소는 Wargaming과 무관한 비공식 모드이며, 게임 파일이나 에셋을 포함하지 않습니다. 모드는 설치된 클라이언트의 KR-1 데이터를 실행 시점에 참조할 뿐입니다.
