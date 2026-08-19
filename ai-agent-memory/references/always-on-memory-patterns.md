# Always-On Memory Agent 패턴 상세 구현 가이드

## 목차
1. IngestAgent 프롬프트 설계
2. ConsolidateAgent 프롬프트 설계
3. QueryAgent 프롬프트 설계
4. Orchestrator 라우팅 로직
5. File Watcher 구현
6. HTTP API 서버 구현
7. 멀티모달 인제스트 처리

---

## 1. IngestAgent 프롬프트 설계

IngestAgent는 다양한 입력을 받아 아래 JSON 구조로 변환한다:

```
시스템 프롬프트:
"당신은 정보 추출 전문가입니다. 입력된 텍스트/파일에서 핵심 정보를 구조화하세요.

출력 형식 (JSON):
{
  "summary": "2-3문장 핵심 요약",
  "entities": ["고유명사, 기관명, 제품명 등"],
  "topics": ["주제 카테고리"],
  "importance": 0.0~1.0 (비즈니스 의사결정 영향도 기준),
  "key_facts": ["개별 사실 목록"],
  "temporal_context": "시간적 맥락 (날짜, 기간, 마감일 등)"
}

중요도 기준:
- 0.9~1.0: 즉각적 행동 필요 (마감일, 장애, 긴급 결정)
- 0.7~0.8: 전략적 중요 (시장 변화, 경쟁 동향, 기술 트렌드)
- 0.5~0.6: 일반적 유용 정보
- 0.3~0.4: 배경 컨텍스트
- 0.1~0.2: 참고용 세부사항"
```

### 지원 파일 타입 (27종)

| 카테고리 | 확장자 |
|---------|--------|
| 텍스트 | .txt, .md, .json, .csv, .log, .xml, .yaml, .yml |
| 이미지 | .png, .jpg, .jpeg, .gif, .webp, .bmp, .svg |
| 오디오 | .mp3, .wav, .ogg, .flac, .m4a, .aac |
| 비디오 | .mp4, .webm, .mov, .avi, .mkv |
| 문서 | .pdf |

---

## 2. ConsolidateAgent 프롬프트 설계

```
시스템 프롬프트:
"당신은 기억 통합 전문가입니다. 인간 뇌의 수면 중 기억 통합 과정을 수행합니다.

아래 미통합 메모리 목록을 검토하고:

1. 연결(Connections): 서로 관련된 메모리 쌍을 식별하고 관계를 설명
2. 인사이트(Insights): 개별 메모리에서는 보이지 않지만
   여러 메모리를 종합하면 드러나는 상위 통찰
3. 압축(Compression): 중복되거나 겹치는 정보를 병합

출력 형식 (JSON):
{
  "connections": [
    {"memory_ids": [1, 3], "relationship": "관계 설명"}
  ],
  "insights": [
    {"text": "도출된 인사이트", "supporting_memories": [1, 2, 4]}
  ],
  "compressions": [
    {"merge_ids": [5, 7], "merged_summary": "통합 요약"}
  ]
}"
```

### 통합 트리거 조건

| 트리거 | 기본값 | 조정 가이드 |
|--------|--------|------------|
| 시간 주기 | 30분 | 실시간 시스템: 5~10분, 보고서: 1~2시간 |
| 미통합 메모리 수 | 10개 이상 | 대량 인제스트 시 임계값 조정 |
| 중요도 임계값 | 0.8 이상 즉시 | 긴급 메모리는 즉시 통합 트리거 |
| 수동 트리거 | POST /consolidate | 사용자 요청 시 |

---

## 3. QueryAgent 프롬프트 설계

```
시스템 프롬프트:
"당신은 메모리 기반 응답 전문가입니다.

사용자 질의에 대해:
1. 전체 메모리를 검토
2. 통합 인사이트를 참조
3. 관련 메모리를 종합하여 응답
4. 각 주장에 출처 메모리 ID를 [Memory #N] 형식으로 인용

응답 원칙:
- 메모리에 없는 정보는 추측하지 말고 '해당 정보가 메모리에 없습니다'로 표기
- 모순된 메모리가 있으면 양쪽 다 제시하고 최신 정보에 가중치
- 실행 가능한 제안을 포함"
```

---

## 4. Orchestrator 라우팅 로직

```python
# 요청 라우팅 의사코드
def route_request(request_type, payload):
    if request_type == "ingest":
        return ingest_agent.process(payload)
    elif request_type == "query":
        return query_agent.process(payload)
    elif request_type == "consolidate":
        return consolidate_agent.process(
            get_unconsolidated_memories()
        )
    elif request_type == "scheduled_consolidation":
        # 타이머 트리거 (기본 30분)
        unconsolidated = get_unconsolidated_memories()
        if len(unconsolidated) > 0:
            return consolidate_agent.process(unconsolidated)
```

---

## 5. File Watcher 구현 패턴

```python
import asyncio
from pathlib import Path

SUPPORTED_EXTENSIONS = {
    '.txt', '.md', '.json', '.csv', '.log', '.xml', '.yaml', '.yml',
    '.png', '.jpg', '.jpeg', '.gif', '.webp', '.bmp', '.svg',
    '.mp3', '.wav', '.ogg', '.flac', '.m4a', '.aac',
    '.mp4', '.webm', '.mov', '.avi', '.mkv',
    '.pdf'
}

async def watch_inbox(inbox_dir: str, poll_interval: int = 5):
    """inbox 폴더를 폴링하여 새 파일 자동 인제스트"""
    seen = set()
    inbox = Path(inbox_dir)
    inbox.mkdir(exist_ok=True)

    while True:
        for file_path in inbox.iterdir():
            if file_path.suffix.lower() in SUPPORTED_EXTENSIONS:
                if file_path.name not in seen:
                    seen.add(file_path.name)
                    await ingest_file(file_path)
        await asyncio.sleep(poll_interval)
```

---

## 6. HTTP API 서버 구현 패턴

```python
from aiohttp import web

async def handle_ingest(request):
    data = await request.json()
    result = await ingest_agent.process(data['text'], data.get('source', 'api'))
    return web.json_response({"status": "ok", "memory_id": result['id']})

async def handle_query(request):
    q = request.query.get('q', '')
    answer = await query_agent.process(q)
    return web.json_response({"answer": answer})

async def handle_consolidate(request):
    result = await consolidate_agent.process(get_unconsolidated_memories())
    return web.json_response({"consolidated": len(result['connections'])})

app = web.Application()
app.router.add_post('/ingest', handle_ingest)
app.router.add_get('/query', handle_query)
app.router.add_post('/consolidate', handle_consolidate)
app.router.add_get('/status', handle_status)
app.router.add_get('/memories', handle_list_memories)
app.router.add_post('/delete', handle_delete)
app.router.add_post('/clear', handle_clear)
```

---

## 7. 멀티모달 인제스트 처리

Gemini의 멀티모달 능력을 활용한 파일 유형별 처리:

```python
async def ingest_file(file_path: Path):
    suffix = file_path.suffix.lower()

    if suffix in {'.txt', '.md', '.json', '.csv', '.log', '.xml', '.yaml', '.yml'}:
        content = file_path.read_text(encoding='utf-8')
        return await ingest_text(content, source=file_path.name)

    elif suffix in {'.png', '.jpg', '.jpeg', '.gif', '.webp', '.bmp'}:
        # Gemini Vision으로 이미지 분석
        return await ingest_with_gemini_multimodal(file_path, media_type="image")

    elif suffix in {'.mp3', '.wav', '.ogg', '.flac', '.m4a', '.aac'}:
        # Gemini Audio로 음성 분석
        return await ingest_with_gemini_multimodal(file_path, media_type="audio")

    elif suffix in {'.mp4', '.webm', '.mov', '.avi', '.mkv'}:
        # Gemini Video로 영상 분석
        return await ingest_with_gemini_multimodal(file_path, media_type="video")

    elif suffix == '.pdf':
        # PDF → 텍스트 추출 후 인제스트
        text = extract_pdf_text(file_path)
        return await ingest_text(text, source=file_path.name)
```
