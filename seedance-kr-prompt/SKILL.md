---
name: seedance-kr-prompt
description: |
  한국 환경에 특화된 Seedance Text-to-Video 프롬프트를 생성하는 스킬.
  PS-LTE, 재난안전, 스마트시티, 공공안전, 기술 인프라, 기업 홍보 등
  다양한 도메인의 영상 프롬프트를 한국 환경·한국인 등장인물·한국어 대사 기반으로
  자동 생성한다. 한글 깨짐 방지, 멀티씬 일괄 생성, Magnific 업스케일 연계,
  자막 파이프라인 안내까지 포함한 통합 영상 제작 워크플로우를 지원한다.

  다음 요청이 들어오면 반드시 이 스킬을 사용할 것:
  - "Seedance 프롬프트 만들어줘", "영상 프롬프트 작성해줘"
  - "텍스트 to 비디오", "text to video 프롬프트"
  - 재난, PS-LTE, 네트워크, 기지국, 지휘통제, 현장대응 관련 영상 제작
  - "한국 배경으로 영상 만들어줘", "한국인 등장인물로 프롬프트"
  - 씬 연출, 카메라워크, 색감 지정이 포함된 영상 기획 요청
  - Magnific 업스케일, 자막 합성, 후처리 파이프라인 요청
  - 멀티씬 일괄 프롬프트, Timeline Prompting, Multi-Shot Montage 요청
---

# Seedance KR Prompt — 한국 특화 영상 프롬프트 생성 스킬

## 스킬 개요

이 스킬은 다음 3가지 핵심 원칙을 모든 프롬프트에 자동 적용한다:

1. **한국 환경** — 배경·지형·시설이 항상 한국 컨텍스트
2. **한국인 등장인물** — 연령·직업·복장이 씬 맥락에 맞는 한국인
3. **한국어 대사** — 로마자 발음 + 영어 번역 병기로 음성 연출
4. **한글 깨짐 방지** — 모든 화면 텍스트 영문·숫자 전용, 씬 말미 고정 삽입

---

## STEP 1 — 요청 분석 및 씬 구조 결정

### 1-1. 도메인 파악

| 도메인 | 참조 레퍼런스 |
|--------|--------------|
| PS-LTE / 재난안전 통신 | `references/domain-pslte.md` |
| 재난 현장 (폭우/산불/해상) | `references/domain-disaster.md` |
| 네트워크 아키텍처 시각화 | `references/domain-network-viz.md` |
| 기업/기관 홍보 일반 | `references/domain-general.md` |

→ 요청 도메인에 맞는 레퍼런스 파일을 먼저 `view`로 읽은 후 프롬프트 작성 시작

### 1-2. 생성 방식 선택

```
보유 레퍼런스 이미지/영상 없음 + 연속 스토리 (10–15초)
  → Timeline Prompting (STEP 3-A)

보유 레퍼런스 없음 + 빠른 다중 컷 (6샷 이내)
  → Multi-Shot Montage (STEP 3-B)

레퍼런스 이미지/영상 보유 + 최고 품질
  → Multiframe @Asset (STEP 3-C)

씬 1개만 필요
  → Single Scene (STEP 3-D)
```

---

## STEP 2 — 4대 필수 블록 조립

모든 프롬프트는 아래 4개 블록을 반드시 포함한다.

### 블록 A — 환경 설정 (Korean Environment)

```
[씬 유형별 환경 템플릿]

도심 재난:
Korean dense urban district — narrow alleyways between
aging multi-story apartment complexes (billa/villa-type),
underground parking entrance submerged, convenience store
signage flickering. Korean urban nightscape.
All background signage blurred beyond depth of field.

산악/산불:
Korean mountain ridge — dense pine and oak forest typical
of Taebaek or Sobaek mountain range, steep rocky terrain.
Korean rural hillside environment.

해안/해상:
Korean coastal environment — East Sea (Donghae) or
Yellow Sea (Seohae), Korean port facility, coast guard
infrastructure typical of Korean maritime standards.

운영센터/지휘통제:
Korean government-grade network operations center /
public safety command facility. Dark room, blue monitor
glow, Korean public safety infrastructure aesthetic.
Cable management trays overhead, multiple wall screens.
```

### 블록 B — 캐릭터 앵커 (Character Anchor)

```
All characters are Korean. Realistic Korean facial features,
appropriate age and profession per scene context.
Costumes, uniforms, and equipment reflect Korean public
safety or technical standards.

[직업별 세부 설정]

소방/구조대원:
Korean [male/female], [age range], wearing Korean 119
rescue tactical gear — navy/dark uniform, reflective vest,
PS-LTE handset on belt, helmet with visor.

경찰:
Korean [male/female], [age range], Korean police tactical
uniform — dark navy, badge visible, radio equipment.

해경:
Korean [male/female], [age range], Korea Coast Guard
operational uniform — white/navy combination,
"KOREA COAST GUARD" equipment markings.

네트워크/IT 엔지니어:
Korean [male/female], [age range], dark navy or charcoal
technical uniform with embroidered unit badge.
Short black hair with slight graying at temples (40s).
Calm, focused, experienced professional demeanor.

현장 지휘관:
Korean male, [age range], weathered experienced appearance,
deliberate precise movements. Tactical vest over uniform.
```

### 블록 C — 한국어 대사 (Korean Dialogue)

```
Natural spoken Korean ambient audio throughout scene.
All dialogue delivered in realistic Korean speech —
urgent, clipped, professional cadence.

[상황별 대사 템플릿]

장비 이상 발견:
Character speaks aloud in Korean:
"Wae ireoke neuryeo? Sinsho!" ("Why is it this slow?!")
Into radio: "Isang itneunde, hwagin balagesseo!"
("Something's wrong, please verify!")

현장 통신 두절:
"Dasi malsseum haeju-seyo, mos deureot-sseumnida!"
("Please say again, I couldn't hear you!")
"Tto kkeokkyeo — jeil jungyohan jangmyeon-eseo!"
("Frozen again — right at the critical moment!")

단말 접속 실패:
"Yeogiseo-do ahn doeyeo — dan-mal deung-rok jacha!"
("No signal here either — UE registration failing!")
"Gijunguk bul-kkeot-neunde wae ahn dwaeo?"
("Base station light is on — why won't it connect?")

재난 현장 긴박:
"Ppalli! Goldeun-taim 30bun bakkae an namasseo!"
("Hurry! Less than 30 minutes of golden time left!")
"Yeogiseo saramdeul galhyeo itda! Baek-eop chuksi!"
("People trapped here! Immediate evacuation!")

지휘 명령:
"Jeon budae hyeonjang hwakbo haseyo! Jeulbal!"
("All units secure the scene! Move out!")
```

### 블록 D — 한글 깨짐 방지 (Text Rendering Constraints)

```
CRITICAL TEXT RENDERING CONSTRAINTS: All on-screen text,
UI labels, status indicators, terminal output, device panels,
and overlays must be English and numerals only.
No Korean Hangul, no CJK characters, no Asian script of any kind.
Negative: Hangul, CJK, Asian script, garbled glyphs, blurry text,
unreadable characters, mixed-script artifacts.
```

→ **반드시 각 씬 프롬프트 본문 마지막에 삽입. 별도 공통 블록으로 분리 금지.**

---

## STEP 3 — 씬 구조별 프롬프트 작성

### 3-A. Timeline Prompting (연속 스토리)

```
[GLOBAL STYLE]
Cinematic 24fps, 8K hyper-realistic.
[color grade 지정]

[CHARACTER ANCHOR]
[블록 B 삽입]

[0:00–0:XX] BEAT 1
[환경 + 씬 묘사]
[대사 삽입]
Camera: [카메라워크]

[0:XX–0:XX] BEAT 2
[환경 + 씬 묘사]
[대사 삽입]
Camera: [카메라워크]

[0:XX–0:XX] BEAT 3
[환경 + 씬 묘사]
[대사 삽입]
Camera: [카메라워크]

[블록 D 삽입]
```

### 3-B. Multi-Shot Montage (빠른 다중 컷)

```
Montage, multi-shot cinematic sequence,
don't use one camera angle or single cut.
Cinematic lighting, photorealistic, 35mm film quality.
Total: [N] shots, [duration] seconds, 16:9.

[CHARACTER ANCHOR]
[블록 B 삽입]

Natural spoken Korean ambient audio throughout.

SHOT 1 (0–Xs): [환경 + 액션 + 대사]
SHOT 2 (X–Xs): [환경 + 액션 + 대사]
...
SHOT N (...): [환경 + 액션 + 대사]

[블록 D 삽입]
```

### 3-C. Multiframe @Asset (레퍼런스 기반)

```
Reference @Image1 as [씬1 환경/캐릭터].
Reference @Image2 as [씬2 환경/캐릭터].
Reference @Video1 for camera movement style.

[CHARACTER ANCHOR]
[블록 B 삽입]

Multi-scene sequence using all references:
Scene A — @Image1 environment. [묘사 + 대사]
Scene B — @Image2 environment. [묘사 + 대사]
Camera: @Video1 motion style applied throughout.

[블록 D 삽입]
```

### 3-D. Single Scene (단일 씬)

```
[환경 블록 A]

[캐릭터 블록 B]

[씬 핵심 묘사 — 카메라워크, 조명, 색감, 액션]

[대사 블록 C — 씬 감정 전환 포인트에 삽입]

Camera: [카메라워크]
Color grade: [색감 지정]
Cinematic 24fps, 8K.

[블록 D]
```

---

## STEP 4 — 도메인별 화면 UI 텍스트 치환표

화면에 표시되는 모든 한국어 레이블은 아래 영문으로 치환한다.

| 한국어 원문 | 영문 치환 |
|------------|----------|
| 골든타임 | GOLDEN TIME |
| 재난상황실 | INCIDENT COMMAND CENTER |
| 긴급출동 | EMERGENCY DISPATCH |
| 소방서 / 119 | FIRE STATION / 119 (숫자 유지) |
| 해경 | KOREA COAST GUARD |
| 경찰 | KOREA NATIONAL POLICE |
| 기지국 | BASE STATION (eNB/gNB) |
| 백홀 | BACKHAUL |
| 장비정상 | DEVICE STATUS: NOMINAL |
| 통신두절 | COMM LOST |
| 구조대 | RESCUE UNIT |
| 지휘통제 | COMMAND & CONTROL |
| 영상전송지연 | VIDEO STREAM DELAY |
| 접속실패 | CONNECTION FAILED |
| 단말등록 | UE REGISTRATION |

---

## STEP 5 — Seedance 파라미터 권장값

| 씬 유형 | Duration | Motion | Camera | Resemblance |
|--------|----------|--------|--------|-------------|
| 운영센터 드라마 | 7–8s | Low–Med | Rack focus / Dolly | HIGH |
| 현장 재난 액션 | 6–8s | High | Handheld tracking | MED |
| 네트워크 시각화 | 8s | Medium | Orbital / Upward | HIGH |
| 3분할 동시 연출 | 8s | High | 3-panel handheld | HIGH |
| 장비/UI 클로즈업 | 5–6s | Low | Pull-focus / Macro | HIGH |

**공통 설정:**
- `aspect_ratio`: 16:9
- `Creativity`: Low (원본 충실도 유지)
- `Smart Grain`: ON (시네마틱 필름 그레인)
- `Optimization Preset`: Films & Photography

---

## STEP 6 — 후처리 파이프라인 (선택)

### Magnific 업스케일 연계

```
Seedance 출력 (1080p MP4)
  → Magnific AI (magnific.ai)
     - Preset: Films & Photography
     - Creativity: LOW
     - Resemblance: HIGH
     - Smart Grain: ON
     - Output: 2K (1440p)
  → 업스케일 완료 MP4 다운로드
```

**주의:** 자막은 반드시 Magnific 업스케일 완료 후 합성
(업스케일 시 텍스트 왜곡 발생 가능)

### 자막 합성 파이프라인

```
[자동 자막 생성]
ElevenLabs 또는 CapCut → 한국어 자동 자막 → SRT 추출

[스타일 적용]
VEED.io → 폰트: Noto Sans KR Bold
           색상: 흰색 (#FFFFFF) + 검정 외곽선 2px
           위치: 하단 10% 세이프존
           배경: 반투명 블랙 박스 (opacity 60%)

[최종 Burn-in]
CapCut 또는 After Effects → MP4 H.264 인코딩
```

---

## 프롬프트 품질 체크리스트

프롬프트 작성 완료 후 반드시 아래를 확인한다:

```
□ 환경이 한국 지형/시설로 특정되어 있는가
□ 등장인물에 Korean 명시 + 연령/직업/복장 기술되어 있는가
□ 한국어 대사가 로마자 + 영어 번역 병기로 삽입되어 있는가
□ 화면 내 한국어 레이블이 모두 영문으로 치환되어 있는가
□ 블록 D (CRITICAL TEXT RENDERING CONSTRAINTS)가
  각 씬 본문 마지막에 삽입되어 있는가 (공통 블록으로 분리되어 있으면 ❌)
□ 카메라워크, 색감, fps, 해상도가 명시되어 있는가
□ 씬 감정 전환 포인트에 대사가 배치되어 있는가
```
