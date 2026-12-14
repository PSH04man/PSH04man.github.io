---
layout: post
title: "AWS SRA 기반 보안 설계를 돕는 오픈소스 MCP 서버 SA3 분석"
date: 2026-12-15
categories: ["보안"]
source_url: "https://aws.amazon.com/blogs/security/introducing-security-architect-agent-for-aws-an-mcp-server-for-aws-sra-alignment/"
description: "AWS가 AI 어시스턴트와 보안 참조 아키텍처를 연동하는 오픈소스 MCP 서버 SA3를 공개하여 클라우드 보안 설계와 구현 계획 수립 시간을 대폭 단축했습니다."
---

## 무슨 발표인가

Amazon Web Services는 클라우드 환경에서 체계적인 보안 구조를 구축하고 검증할 수 있도록 돕는 오픈소스 도구인 Security Architect Agent for AWS, 줄여서 SA3를 공개했습니다. SA3는 인공지능 모델과 도구를 연결해 주는 오픈 표준인 Model Context Protocol 서버 형태로 동작하며, 사용자의 AI 코딩 어시스턴트를 AWS Security Reference Architecture의 모범 사례 및 분석 도구와 직접 연결합니다. 개발자와 보안 담당자는 Kiro나 Claude Code 같은 개발 환경을 벗어나지 않고도 단일 세션 안에서 조직의 현재 클라우드 구성을 AWS SRA 기준과 대조하고, 맞춤형 설계 및 구현 계획을 도출할 수 있습니다.

SA3는 자연어 대화를 통해 엔터프라이즈 보안 요구사항을 분석하고 이를 권장 아키텍처와 구조화된 작업 목록으로 변환합니다. 초기 버전에서는 클라우드 보안 아키텍처의 핵심 기반이 되는 AWS Organizations 조직 구조를 비롯하여 Amazon GuardDuty, AWS Security Hub CSPM, AWS Config, AWS CloudTrail의 설정 상태를 판독합니다. 규정 준수 여부를 합격 또는 불합격으로만 나누는 기존 도구와 달리, 에이전트 워크플로와 승인 단계를 바탕으로 실제 배포 가능한 구체적인 개선 로드맵을 작성합니다.

## 왜 중요한가

멀티 계정 환경에서 보안 모범 사례를 적용하고 아키텍처를 검토하는 작업은 통상적으로 수개월에 달하는 시간과 많은 인적 자원을 필요로 했습니다. 계정 분리 원칙이나 조직 단위 구조, 중앙 집중식 로깅 체계를 일일이 수작업으로 검토해야 했기 때문입니다. SA3는 이러한 분석과 계획 수립에 걸리는 기간을 수개월 단위에서 몇 시간 또는 몇 분 단위로 단축할 잠재력이 있습니다. 원문에 따르면 약 300개 계정으로 구성된 조직을 대상으로 진행한 내부 부하 테스트에서 전체 평가가 약 1분 만에 완료되었고, 우선순위가 지정된 실행 계획이 2분 이내에 도출되었습니다.

또한 SA3는 발견된 취약점들을 단편적인 과제로 나열하지 않고, 상호 의존성을 고려해 에픽과 사용자 스토리 단위의 애자일 구현 계획으로 묶어 줍니다. 각 사용자 스토리에는 인수 기준, 완료 조건, 근거가 되는 AWS SRA 지침 문서 위치까지 구체적으로 명시되어 프로젝트 관리 도구로 바로 내보낼 수 있습니다. 이와 함께 현재 상태의 아키텍처 구성도와 갭 분석 다이어그램, 모범 사례가 적용된 권장 목표 아키텍처 다이어그램까지 시각적으로 함께 생성합니다.

사용자는 관리형 키와 고객 위임 키 선택 문제나 운영 로그 보관 위치와 같은 세부적인 설계 결정을 자연어로 질의할 수 있으며, 에이전트는 지식 기반을 참조해 타당한 이유와 권장 사항을 제시합니다. 보안 아키텍처 설계와 검토가 소수 전문가 중심으로 이뤄지던 방식에서 벗어나 일반 엔지니어의 일상적인 개발 워크플로 안으로 들어온다는 점에서도 주목할 만한 변화입니다.

## 도입 전에 확인할 것

SA3를 실무 환경에 도입하기 전에는 몇 가지 기술적 제약과 운영상 요구사항을 미리 점검해야 합니다. 먼저 로컬 환경에는 uv와 git, 그리고 Kiro나 Claude Code 같은 MCP 지원 클라이언트가 준비되어 있어야 합니다. 또한 지식 기반 역할을 수행하는 Amazon Bedrock Knowledge Bases 구성 요소는 현재 ap-southeast-1 및 us-west-1 리전에서 사용할 수 없습니다. 해당 리전에 필요한 Amazon Bedrock 기능이 아직 제공되지 않기 때문입니다.

계정 권한 구성도 사전에 정비해야 합니다. 전체 조직을 탐색할 수 있도록 Security Tooling 계정이 Amazon GuardDuty나 AWS Security Hub 같은 핵심 보안 서비스의 위임된 관리자로 지정되어 있어야 합니다. 이후 AWS CloudFormation StackSets를 통해 전체 멤버 계정에 읽기 전용 IAM 역할을 배포하고 오퍼레이터 역할을 연결해야 합니다. 권장 기본 설정에서는 보안상의 이유로 최상위 관리 계정에 역할을 배포하지 않도록 되어 있으므로, 관리 계정 점검 항목은 평가되지 않은 상태로 표시될 수 있다는 점을 인지해야 합니다.

마지막으로 지원 범위와 모델 결과물의 특성을 고려해야 합니다. SA3는 Apache License 2.0 등의 오픈소스 라이선스로 제공되는 프로젝트이며 AWS Support 공식 기술 지원 대상에 포함되지 않습니다. 따라서 프로덕션 계정에 직접 연결하기 전에 비프로덕션 환경에서 충분히 검증해야 합니다. 에이전트가 제시하는 규정 준수 매핑과 설계 권고는 Amazon Bedrock Knowledge Bases에 저장된 문서를 바탕으로 생성되므로, 실제 감사나 최종 구현 단계에서는 감사 기준 원문과 대조하여 엔지니어가 직접 최종 판단을 내려야 합니다.

---

원문: [Introducing Security Architect Agent for AWS: An MCP server for AWS SRA alignment](https://aws.amazon.com/blogs/security/introducing-security-architect-agent-for-aws-an-mcp-server-for-aws-sra-alignment/)

<p class="post-notice">※ 공개된 원문을 바탕으로 자동 작성·발행한 글이며, 사람이 사전에 검토하지 않았습니다. 정확한 내용은 원문을 확인하세요.</p>
