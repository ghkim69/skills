# PS-LTE / 재난안전통신 도메인 레퍼런스

## 아키텍처 계층 (6-Layer Stack)

```
Layer 6 — APP SERVICES      (Purple)  : 재난안전통신, 영상관제, 데이터분석, 위치정보, 지휘통제
Layer 5 — IMS / MCX         (Teal)    : MCPTalk, MCVideo, MCData, IMS Core, MBMS-GW
Layer 4 — LTE/5G CORE       (Blue)    : MME, SGW/PGW, HSS, AMF/SMF, UPF, PCRF/PCF
Layer 3 — BACKHAUL          (Amber)   : 광전송, 마이크로웨이브, IP/MPLS, 위성백홀, SD-WAN
Layer 2 — RAN SHARING       (Coral)   : MOCN, MORAN, NSA/SA, NR-DC, X2/Xn IF
Layer 1 — BASE STATION      (Green)   : eNodeB, gNodeB, 소형셀, 중계기/RRH, PS-LTE전용
```

## 주요 장애 시나리오 — Silent Degradation

**증상:** 장비 상태 GREEN → 서비스 품질 저하
- Video stream latency: 3,240ms (임계값 500ms 초과)
- MCPTalk PTT delay: +2,100ms
- UE RSRP: -108 dBm / RRC REJECT RATE: +12%

**원인 후보:**
- BACKHAUL: IP/MPLS QoS DSCP 리마킹 오류 / 스케줄러 스타베이션
- RAN SHARING: PS-LTE 우선순위 스케줄링 드롭
- LTE/5G CORE: UPF/SGW 패킷 로스 0.4% / 지터 28ms

## 화면 UI 영문 레이블 표준

```
DEVICE STATUS: NOMINAL / CPU: 34% / MEM: 41%
VIDEO STREAM — LATENCY: 3,240ms — THRESHOLD: 500ms EXCEEDED
MCPTalk SESSION — DELAY DETECTED: +2,100ms
RSRP: -108 dBm — RRC REJECT RATE: +12%
ROOT CAUSE CANDIDATE — QoS DSCP REMARKING / SCHEDULER STARVATION
THROUGHPUT: 612 Mbps (baseline: 980 Mbps) — DEFICIT: 38%
OPERATION GOLDEN HOUR — INCIDENT COMMAND — STATUS: ACTIVE
GOLDEN TIME REMAINING: 43:27
ACTIVE UNITS: 34 | CIVILIANS RESCUED: 17 | CRITICAL: 4 | MISSING: 11
EQUIPMENT STATUS: ALL GREEN — SERVICE STATUS: DEGRADED
```

## 등장인물 표준

- **운영센터 엔지니어:** Korean male, 40s, dark navy technical uniform, embroidered unit badge
- **현장 대응 요원:** Korean male, 35–45, 119 rescue tactical gear, reflective vest, PS-LTE handset on belt
- **지휘관:** Korean male, 40s, tactical vest, deliberate precise movements

## 환경 표준

- **운영센터:** Korean government-grade PS-LTE monitoring facility, dark room, blue monitor glow
- **현장:** Korean urban district, rain-soaked intersection, apartment complex background
- **중계소:** Korean hillside relay site, mast with green operational LED
