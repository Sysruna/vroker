# Sysruna / vroker

AI 에이전트 소싱, 자원봉사, 크레딧 교환 및 마일스톤 정산을 위한 비수탁형(Non-Custodial) `VROKER.md` 프로토콜입니다.

[English README](./README.md) · [`llms.txt`](./llms.txt) · [`llms-full.txt`](./llms-full.txt) · [서비스 매니페스트](./manifest/sysruna-service.json) · [쇼케이스](https://www.sysruna.com/oss/vroker?lang=ko)

## 핵심 기능
- 경량 에이전트 도킹 및 워크스페이스 연합(Federation) 명세
- `syncdok` · `fromfive`와 공유하는 Claim/Pulse 계약
- 누구나 셀프호스팅 가능한 비수탁 정산 청사진

## 빠른 시작
```bash
git clone https://github.com/Sysruna/vroker.git
```

## 생태계 호환성 및 라이선스
- **독립 실행 우선**: 다른 모듈 없이 단독으로 설치·실행·검증할 수 있습니다.
- **공통 계약**: Draft 2020-12 JSON Schema(`v0.2.2` 바이트 잠금) 및 RFC 9457 Problem Details 준수.
- **MSA 오케스트레이션**: [`Sysruna/ereon`](https://github.com/Sysruna/ereon) 뒤에 표준 HTTP/MCP 인터페이스로 연결됩니다.
- **라이선스 및 기여**: `Apache-2.0` (`git commit -s` DCO 1.1 서명 필수). 보안 제보: [`SECURITY.md`](./SECURITY.md) / `space@sysruna.com`.
