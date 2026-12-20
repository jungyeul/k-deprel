# 다시 다시 쓰는 한국어 UD 주석 지침

기존 「다시 쓰는 한국어 UD 주석 지침」의 관계 목록과 연구 예문을 유지하면서, 현재 Penn Korean·KLUE 자료에 적용한 한국어 핵 선택·관계표지·구문 범위를 기술합니다.

- [지침 첫 화면](https://jungyeul.github.io/k-deprel/)
- [KLUE 실제 예문](https://jungyeul.github.io/k-deprel/klue-examples.html)
- [공통 주석 원칙](https://jungyeul.github.io/k-deprel/principles.html)
- [이전 지침과의 비교](https://jungyeul.github.io/k-deprel/comparison.html)
- [지침과 자료의 대응 점검](https://jungyeul.github.io/k-deprel/data-audit.html)
- [자료와 출처](https://jungyeul.github.io/k-deprel/sources.html)
- [이전 지침](https://jungyeul.github.io/k-ud-deprel/)

위 웹 주소는 이 저장소의 GitHub Pages 게시 주소입니다. 로컬에서는 `index.html`을 열거나 아래 방법으로 확인할 수 있습니다.

## 지침의 구성

기본 관계 37개와 하위 표지 29개, 총 66개 관계 페이지를 제공합니다. 각 페이지에는 현재 정의와 적용 기준, 이전 지침과의 관계, 실제 Penn 용례, 출처를 보존한 이전 연구 예문을 함께 둡니다.

이전 연구 예문 204개와 SVG를 보존했습니다. 이 수는 관계 페이지별 제시 횟수이며 같은 문장이 중복될 수 있습니다. 현재 Penn의 30개 관계에서 대표 용례를 선정했습니다. 해당 표지가 현재 자료에 없으면 미출현으로 표시하고 한국어에서 불가능하다고 해석하지 않습니다.

보조용언·분리 인용·대등접속·일부 명칭의 대표 핵은 현재 채택한 기준을 설명합니다. 이 기준이 보편 UD의 내용어 우선·첫 접속항·flat 첫 요소 관례와 달라지는 범위와 언어학적 이유를 명시합니다. 문장부호의 범위, 선택 논항과 핵심 목적어, 필수 통제와 담화상 주어 생략도 구별합니다.

이전 연구의 분석과 현재 Penn 분석은 서로 다른 예문일 수 있습니다. 같은 Penn 문장에서 원래 HEAD·DEPREL을 함께 제시할 때에도 이를 이전 지침의 정답 자료나 가상 변환안과 동일시하지 않습니다.

## 지침과 전체 자료의 대응

보조용언 전체 4,058쌍을 실제 관계표지와 대조했습니다. 채택한 ccomp 기준은 2,968쌍에 적용돼 있지만 1,090쌍에는 기존 xcomp가 남아 있습니다. 이 1,090쌍은 미부착이 아니라 현재 기준과의 대응을 점검할 집합입니다. 전부 오류로 확정하거나 지침의 모범 xcomp 예문으로 간주하지 않습니다. 사전과 원본을 대조한 뒤 별도 판정해야 하며 이 보조용언 대응 점검에서는 자료 표지를 변경하지 않았습니다.

[대조 결과와 대표 예문](https://jungyeul.github.io/k-deprel/data-audit.html)에 근거와 범위를 기록했습니다.

## 예문의 근거

현재 Penn 용례는 확정된 11열 HEAD와 12열 DEPREL에서 읽습니다. 원래 7·8열은 비교에 보존합니다. 원본 문장 ID, split, 실제 토큰·형태·품사, 가능한 세종사전 문형, 기존 수정 PropBank와 실제 표준국어대사전 조회 근거를 함께 기록합니다. 사전 어의의 유일 확정과 구문 관계 판정은 별개입니다.

원자료는 [Penn Korean Universal Dependency Treebank (LDC2023T05)](https://catalog.ldc.upenn.edu/LDC2023T05)입니다. 전체 코퍼스와 전체 사전은 이 저장소에 포함하지 않습니다. 원자료·논문·그림의 이용 조건은 각 출처를 따릅니다. 이전 SVG 렌더러·글꼴 고지는 `LICENSES/`에 보존했습니다.

## 로컬 확인과 재생성

HTML 생성·대응 검사는 Python 3.10 이상과 표준 라이브러리를 사용합니다. SVG를 다시 그릴 때에는 아래의 brat·Playwright 환경을 사용합니다. 브라우저 JavaScript나 외부 CDN은 필요하지 않습니다.

```sh
python3 scripts/build_site.py
python3 scripts/validate_site.py
python3 -m http.server 8000
```

브라우저에서 `http://localhost:8000/`을 엽니다. GitHub Pages는 `main` 브랜치의 `/(root)`를 게시 위치로 사용할 수 있습니다.

## 선별 예문 다시 만들기

입력 자료는 이전 지침 디렉터리와 현재 판정이 반영된 Penn 12열 자료입니다.

| 환경 변수 | 입력 |
| --- | --- |
| `PREVIOUS_GUIDELINE` | 기존 지침의 HTML·SVG·예문 디렉터리 |
| `PENN_DEPENDENCY` | 현재 판정이 반영된 Penn 12열 자료 디렉터리 |
| `PENN_HEAD_EVIDENCE` | 원본 범위·보조 그룹을 보존한 HEAD 근거 디렉터리 |
| `SEJONG_DICTIONARY` | 입력 세종사전 SQLite |
| `STDICT_SNAPSHOT` | 실제 조회 결과를 보존한 표준국어대사전 `entries.json` |


```sh
python3 scripts/prepare_examples.py \
  --previous "$PREVIOUS_GUIDELINE" \
  --penn "$PENN_DEPENDENCY" --dictionary "$SEJONG_DICTIONARY"
python3 scripts/audit_corpus.py \
  --corpus "$PENN_DEPENDENCY" --heads "$PENN_HEAD_EVIDENCE" \
  --dictionary "$SEJONG_DICTIONARY" --stdict "$STDICT_SNAPSHOT"
python3 scripts/build_diagrams.py
python3 scripts/build_site.py
python3 scripts/validate_site.py \
  --previous "$PREVIOUS_GUIDELINE" \
  --corpus "$PENN_DEPENDENCY"
```

`prepare_examples.py`는 주석을 새로 예측하지 않으며 대표 예문과 실제 열 값을 추출합니다. 사전 문형을 보충할 때는 입력 SQLite의 해당 항목을 실제 조회하고 `resources/dictionary-context.json`의 문형 ID·내용을 대조합니다.

## 원문과 생성 파일

- `resources/annotation-rules.json`: 현행 공통 원칙과 관계별 기준·차이의 설명
- `resources/previous-guidelines.json`: 이전 정의·연구별 논의·원래 예문과 출처
- `resources/penn-examples.json`: 선별한 실제 Penn 용례와 원래·현재 관계
- `resources/dictionary-context.json`: 설명에 직접 관련되는 실제 세종사전 문형
- `scripts/audit_corpus.py`: 보조용언 전체의 실제 표지·현행 기준 대응 점검
- `resources/corpus-correspondence.json`: 대응 점검 집계와 대표 예문 근거
- `scripts/build_site.py`: 지침 페이지 생성과 현재 Penn SVG 연결
- `scripts/build_diagrams.py`: 기존 지침과 같은 brat 엔진으로 Penn SVG 생성
- `scripts/validate_site.py`: 링크·출처·관계·SVG의 원자료 대응 검사
- `research-examples.txt`: 이전 연구 예문 텍스트
- `validation.json`: 검증 결과

주석 원문과 생성 페이지는 함께 갱신합니다. 검사 결과는 자료·그림의 대응 검증이며 독립적인 주석 정확도 평가와 구별합니다.


## 분리 표지의 중개 구조

분리된 로·으로와 명칭 표지의 같은 표면형 전체 119개를 확인했습니다. 이미 중개 연결을 갖춘 53개를 보존하고, 일반 case로 남았던 66개를 사전·Penn 원본·기존 의미역으로 판정하여 40문장 80개의 연결을 수정했습니다. 수단·시간·금액 등의 일반 격조사 26개는 보존했습니다.

`많은 공화당원들은 … 매케인을 … 이단자로 보고 …`의 현재 연결은 **보고_11 → 로_10 → 이단자_8**입니다. 보다의 `N0-이 N1-을 N2-로` 문형과 원본의 목적어·보어 대응을 근거로 하며 조사 품사나 따옴표만으로 판정하지 않습니다. [일반 격조사와의 구별](https://jungyeul.github.io/k-deprel/comparison.html#case) · [수정 예문과 사전 근거](https://jungyeul.github.io/k-deprel/xcomp.html)

원래 10열과 내부 수식·인용부호·PropBank는 보존했습니다. 이 표지 수정은 위 보조용언의 기존 xcomp 집합을 일괄 재판정한 작업과 구별합니다.


## 화면과 SVG 재현

기존 `k-ud-deprel`과 동일한 기본 CSS, 관계 분류표, 알파벳순 색인과 예문 표시 방식을 사용합니다. 새 Penn 그림도 같은 고정 버전의 brat 렌더러로 생성합니다. 분석·토큰·HEAD·DEPREL은 바꾸지 않으며 그림의 간선과 토큰 번호를 실제 예문 자료와 대조합니다. 기존 연구 SVG 204개는 그대로 보존합니다.

```sh
npm ci
npx playwright install chromium
npm run build:diagrams
npm run build
npm run check:diagrams
npm run check
```

이미 설치된 Chrome을 사용할 수도 있습니다. 렌더러 자산은 기존 사이트와 같은 고정 소스에서 받아 내용의 일치를 확인하고 `.cache/`에 보관합니다. 이 캐시와 실행 환경은 Git에 포함하지 않습니다. 게시되는 페이지는 정적 HTML·CSS·SVG이므로 사이트를 읽을 때 별도 프로그램이나 브라우저 스크립트가 필요하지 않습니다. HTML만 다시 생성할 때도 최신 SVG가 필요하며, 예문·HEAD·표지가 바뀌면 그림을 먼저 다시 생성해야 합니다.

`style.css`는 이전 사이트의 기본 스타일과 동일하고 새 비교·근거 내용에 필요한 최소한의 배치만 `site-extra.css`에 둡니다. SVG 출처·고정 버전·스타일 검증은 `scripts/renderer-assets.json`과 `resources/diagram-style-validation.json`에 기록합니다.


## KLUE 예문

최종 KLUE 의존구조의7문장에서12사례를 선별해 관계별 페이지와 [KLUE 예문 모음](https://jungyeul.github.io/k-deprel/klue-examples.html)에 함께 제시합니다. 분리 계사·보조용언, 공유 술어, 앞 제목·부제, 첫의 수식 범위, 마지막 접속항·쉼표, 격·한정사·선택 사격을 포함합니다. 실제11·12열과 원래7·8열을 구별하며, 사례·토큰·split·사전 근거를 보존합니다. 구구조 대응 자료는 의존구조에서 유도한 silver이며 독립적인 원본 정답이 아닙니다. 문형 후보를 KLUE 금 의미역 주석으로 취급하지 않습니다.

```sh
python3 scripts/prepare_klue_examples.py --corpus "$KLUE_CURRENT" --dictionary "$SEJONG_DICTIONARY"
python3 scripts/build_diagrams.py
python3 scripts/build_site.py
python3 scripts/validate_site.py --previous "$PREVIOUS_GUIDE" --corpus "$PENN_CURRENT" --klue-corpus "$KLUE_CURRENT"
```

[선별 기준](https://github.com/jungyeul/k-deprel/blob/main/resources/klue-example-selection.json)과 [예문·현재 관계·근거](https://github.com/jungyeul/k-deprel/blob/main/resources/klue-examples.json)를 공개합니다. 전체 말뭉치와 사전은 포함하지 않습니다. SVG는 기존 연구·Penn과 동일한 고정 brat 렌더러를 사용합니다.
