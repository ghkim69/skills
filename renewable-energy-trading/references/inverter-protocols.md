# 인버터 프로토콜 및 제어

## 1. 통신 프로토콜 (Communication Protocol)

### 표준: Modbus & SunSpec

가장 범용적인 표준은 **Modbus**이며, 이를 체계화한 **SunSpec Alliance** 표준을 권장합니다.

#### Modbus RTU (Serial, RS-485)

**특징**:
- 현장에서 가장 널리 사용
- 노이즈에 강하고 배선 단순
- 속도 느림 (9600/19200 bps)

**PM 체크포인트**:
- RS-485는 **Daisy-chain(직렬 연결)** 원칙
- 스타(Star) 결선으로 잘못 시공 시 통신 에러 (현장 시공 오류 90%)

#### Modbus TCP (Ethernet)

**특징**:
- 최근 대형 발전소 추세
- 속도 빠름, 동시 접속 가능

**PM 체크포인트**:
- Port 번호 (기본 502) 확인
- Unit ID (Slave ID) 설정 정확성

#### SunSpec Alliance

**개념**: Modbus 레지스터 주소(Map)를 표준화

**장점**:
- 제조사 무관하게 동일 주소(예: 40072번지)에서 발전량 읽기 가능
- SI 개발 공수 획기적 절감

**PM 권고사항**: 인버터 발주 사양서에 **"SunSpec Modbus Certified 지원 필수"** 항목 포함

## 2. 출력 제어 (Curtailment/Power Control)

KPX나 한전의 급전 지시 이행 로직입니다. 단순 On/Off가 아니라 **출력량 조절(Active Power Limitation)**이 핵심입니다.

### 제어 명령 처리 흐름 (Control Loop)

```
1. 지시 수신
   KPX 급전지령시스템(MX) → VPP 플랫폼
   (Target: 00시~00시, 30% 감발)

2. 배분 알고리즘
   플랫폼 → 각 발전소 RTU로 명령 분배
   (예: 100kW 발전소에 70kW 상한 설정)

3. 명령 하달
   RTU → 인버터 (Modbus Write Command)

4. 이행 확인
   인버터 → RTU (Feedback Loop: 실제 출력 감소 확인)
```

### 제어 방식 및 레지스터 (SunSpec 모델 123 기준)

| 제어 방식 | 레지스터 명 | 동작 설명 | PM 코멘트 |
|-----------|-------------|-----------|-----------|
| **비율 제어 (%)** | `WMaxLimPct` (Uint16) | 정격 용량 대비 % 설정 (예: 50%) | 가장 일반적이고 안전 |
| **절대값 제어 (kW)** | `WMaxLim_Ena` (Enum) | 특정 kW 값으로 상한 고정 | 세밀한 제어 필요 시 |
| **비상 정지** | `OutPfSet_Ena` (Enum) | Inverter Stop / Standby | 계통 사고 시에만 사용 권장 |

### Ramp Rate (변화율) 설정 ★필수

**중요성**: 출력을 100% → 0%로 급격히 줄이면 인버터 무리 및 계통 전압 요동

**권장값**: **분당 10% 감소**

**구현**: Ramp Rate 레지스터를 제어 명령과 함께 설정

## 3. 역률 제어 (Power Factor Control)

전압 안정화를 위해 **무효전력(Reactive Power)**을 공급하거나 흡수하는 기능입니다.

### 배경

태양광 발전이 많으면 전압 상승(Voltage Rise) 발생
→ 이를 막기 위해 지상(Lagging, 진상 무효전력 흡수) 역률 운전 요구

### 설정 기준 (한전 분산형전원 기준)

- **기본 역률**: 0.90 ~ 0.95 (현장 계통 상황에 따라 한전 지정)
- **방식**:
  - 고정 역률(Fixed PF) 모드
  - Volt-Var(전압-무효전력) 곡선 모드

### 제어 레지스터

- `OutPFSet`: 역률 목표값 (예: 9500 = 0.95)
- `OutPFSet_Ena`: 역률 제어 기능 Enable/Disable

## 4. 주요 제조사별 특이사항 (PM Cheat Sheet)

현장에서 가장 많이 부딪히는 이슈들입니다.

### SMA

**프로토콜**: Modbus TCP (권장), Speedwire(UDP)

**주의사항**:
- 레지스터 주소에 **Offset +1** 또는 **+40001** 보정 필요
- 보안 강화: 관리자 계정 로그인 후 'Modbus TCP Server On' 설정 필수
- 기본적으로 Modbus 비활성화 상태

### Huawei

**프로토콜**: Modbus TCP (via SmartLogger)

**주의사항**:
- 인버터가 아니라 **SmartLogger**와 통신하는 구조
- SmartLogger 내부에서 하위 인버터들의 Unit ID 매핑 선 확인 필수
- 기본 1번이 아닐 수 있음

### Sungrow

**프로토콜**: Modbus RTU / TCP

**주의사항**:
- **1-based vs 0-based** 주소 혼동 다수 (문서: 5000번지 → 실제: 4999번지)
- 펌웨어 버전에 따라 맵(Map) 미세 차이
- 모델명별 레지스터 맵 관리 필수

### SolarEdge

**프로토콜**: Modbus TCP

**주의사항**:
- 기본적으로 **클라우드(API) 중심**
- 제어는 로컬 Modbus TCP만 허용
- **SetApp**을 통해 'SunSpec' 모드 활성화 필수 (비활성화 시 표준 레지스터 미지원)

### LS일렉트릭

**프로토콜**: Modbus RTU

**주의사항**:
- 국산이라 문서화 양호
- 구형 모델은 비표준 맵 사용
- **모델명별 맵 관리** 필수

## 5. 제어 시나리오별 구현 예시

### 시나리오 1: 급전 지시 30% 출력 제한

```python
# SunSpec Modbus 기준
register_address = 0x7000  # WMaxLimPct
value = 7000  # 70% (100% = 10000)
ramp_rate = 1000  # 10%/min (100%/10min)

# Modbus Write
write_register(slave_id=1, address=register_address, value=value)
write_register(slave_id=1, address=0x7001, value=ramp_rate)
```

### 시나리오 2: 역률 0.95 설정

```python
# 역률 제어 활성화
write_register(slave_id=1, address=0x8000, value=1)  # Enable

# 역률 목표값 설정
write_register(slave_id=1, address=0x8001, value=9500)  # 0.95
```

## 트러블슈팅 체크리스트

제어 명령이 안 먹힐 때 확인사항:

- [ ] Modbus 서버 활성화 여부 (SMA, SolarEdge)
- [ ] Unit ID (Slave ID) 정확성
- [ ] 레지스터 주소 Offset (1-based vs 0-based)
- [ ] SunSpec 모드 활성화 여부 (SolarEdge)
- [ ] 펌웨어 버전별 레지스터 맵 확인
- [ ] Ramp Rate 설정 (급격한 변화 방지)
- [ ] Write 권한 (Read-only vs Read-Write)
- [ ] 통신 타임아웃 설정 (응답 지연 고려)
