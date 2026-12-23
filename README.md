# math-to-amplify

**수학 교과서·학습지 PDF나 문제 사진 → Amplify Classroom(구 데스모스 클래스룸) 활동**

자료를 Claude에 올리고 "이 자료로 Amplify 활동 만들어 줘"라고 말하면, 끌어서 움직이는 그래프와 자동 채점이 들어간 수업 활동을 만들어 주는 [Claude 스킬](https://support.claude.com/)입니다. 코드나 Computation Layer(CL)를 몰라도 쓸 수 있습니다.

> **만든 사람:** Gabriel Math
>
> **참고한 스킬과 원작자:** [amplify-activities-skill](https://github.com/violindrumplay-oss/amplify-activities-skill) — **violindrumplay-oss** 님 (MIT 라이선스)
>
> 이 스킬은 위 스킬의 화면 형식, 채점 패턴, 그래프 조작 패널 등을 가져와 고쳐 만들었습니다. 공개해 주신 원작자께 감사드립니다.

![학생 화면: 점을 끌어 조건을 맞추고 문제를 풀면 풀이가 나온다](docs/images/mission.jpg)

*조건부확률 개념을 설명한 사진 한 장으로 만든 14화면 활동의 한 장면입니다.*

## 무엇을 해 주나요

- **자료 읽기:** PDF와 사진에서 개념, 문항, 조건, 보기를 읽습니다. 글자만 뽑지 않고 쪽을 그림으로도 확인합니다.
- **다시 풀고 검산하기:** 모든 문제를 직접 풀고, 다른 방법으로 구한 값과 맞지 않으면 결과 파일을 만들지 않습니다.
- **수업 흐름 짜기:** 자료에 맞는 활동 꼴을 고릅니다.
- **채점과 피드백 넣기:** 처음 틀리면 힌트, 두 번째부터 풀이가 보입니다. 끝에는 점수 화면이 나옵니다.
- **교사용 팁 넣기:** 발문, 예시 답, 정답과 풀이가 화면마다 들어갑니다. 학생에게는 보이지 않습니다.

| 활동 꼴 | 어울리는 자료 | 흐름 |
|---|---|---|
| 개념 탐구형 | 개념 설명이 있는 교과서 | 예상 → 탐색 → 실습 → 개념화 → 일반화 → 논쟁 → 적용 → 채점 결과 → 성찰 |
| 문제 풀이형 | 문제만 있는 학습지 | 안내 → 문제 5~8개 → 채점 결과 → 성찰 |

| 답을 내면 바로 풀이 | 끝에 자동 채점 결과 |
|---|---|
| ![정답을 내면 풀이가 보이는 화면](docs/images/feedback.jpg) | ![문항별 정답, 오답, 미제출과 점수](docs/images/score.jpg) |

## 준비물

- Claude 계정. 스킬을 쓰려면 코드 실행(파일 만들기) 기능이 켜져 있어야 합니다. 학교·기관 계정은 관리자가 막아 두었을 수 있습니다.
- [Amplify Classroom](https://classroom.amplify.com/) 교사 계정
- 컴퓨터의 크롬 또는 엣지 브라우저

## 설치

### Claude 앱·웹
1. [`dist/math-to-amplify.skill`](dist/math-to-amplify.skill)을 엽니다. 오른쪽 위의 내려받기(Download raw file) 버튼을 누릅니다.
2. Claude의 스킬 설정 화면에서 이 파일을 올립니다. 압축은 풀지 않습니다.

### Claude Code
```
/plugin marketplace add Gabriel17bj/math-to-amplify
/plugin install math-to-amplify@math-to-amplify
```
또는 `skills/math-to-amplify` 폴더를 `~/.claude/skills/` 안에 복사합니다.

## 쓰는 법

### 1. 자료를 올리고 말하기
한 번에 한 차시 분량이 좋습니다.

- "이 자료로 Amplify 활동 만들어 줘"
- "3번부터 8번까지 자동 채점되는 문제 풀이 활동으로 만들어 줘"
- "개념 탐구형으로, 그래프를 움직여 보는 화면을 넣어 줘"
- "숫자와 상황을 바꾼 변형 문항으로 만들어 줘"
- "이 활동 링크를 검토하고 고칠 곳을 알려 줘"

### 2. 검토하기
`○○ 검토와 복사.html` 파일을 받습니다. 크롬이나 엣지에서 열어 화면 내용과 맨 아래 정답표를 확인합니다.

![검토와 복사 페이지: 화면별 내용과 복사 단추](docs/images/review-page.png)

고치고 싶으면 "2번 문제를 더 쉽게", "논쟁 질문은 빼 줘"처럼 말합니다.

### 3. Amplify에 넣기
1. Amplify에서 새 활동을 만들고 편집 화면을 엽니다. 처음 공유 설정은 '링크'입니다. 혼자 볼 때는 '비공개'로 바꿉니다.
2. 검토 페이지에서 **[화면 복사]** 를 누릅니다.
3. 편집 화면에서 마지막 화면의 작은 그림(썸네일)을 한 번 클릭하고 `Ctrl`+`V`(맥은 `⌘`+`V`)를 누릅니다.
4. 끝까지 되풀이한 뒤 [미리보기]로 풀어 보고 발행합니다.

Claude가 브라우저를 다룰 수 있는 환경이라면 "직접 넣어 줘"라고 할 수도 있습니다. 로그인과 발행은 선생님이 합니다.

## 잘 안 될 때

| 증상 | 할 일 |
|---|---|
| 붙여넣기를 해도 아무 일이 없음 | 편집 화면의 썸네일을 한 번 클릭한 뒤 다시 붙입니다 |
| 첫 화면을 붙였는데 화면 수가 그대로 | 정상입니다. 비어 있던 1번 화면이 채워진 것입니다 |
| 순서가 섞임 | 화면은 지금 고른 화면 바로 뒤에 들어갑니다. 마지막 화면을 고르고 붙입니다 |
| 사파리·파이어폭스·휴대폰에서 안 됨 | 컴퓨터의 크롬이나 엣지에서 엽니다 |
| ⚠ 표시가 뜸 | 다른 화면과 이름이 겹쳤거나 참조하는 화면이 빠진 것입니다. Claude에게 말하면 다시 만들어 줍니다 |

## 만들 수 있는 것과 없는 것

| 됩니다 | 안 되거나 직접 해야 합니다 |
|---|---|
| 수(분수·근호 포함), 한 문자의 식, 하나 고르기 객관식 채점 | '모두 고르기' 객관식은 합답형으로 바꿉니다 |
| 끌어서 바꾸는 2D 그래프, 조건을 맞추면 완료되는 미션 | 교재의 그림은 직접 넣습니다. 넣을 화면은 검토 페이지에 표시됩니다 |
| 서술형 답 모으기, 제출 뒤 모범 답안 보여 주기 | 서술형 채점은 교사가 합니다 |

## 어디까지 확인했나요 (2026-12-23)

- 실제 Amplify 편집기에 14화면 활동을 자동으로 넣어 코드 경고가 없음을 확인했습니다. 학생 미리보기에서 그래프 조작, 힌트, 풀이, 점수 화면이 작동했습니다.
- [화면 복사]로 담은 내용이 다른 사이트의 붙여넣기로 그대로 전달되는 것을 크롬에서 확인했습니다.
- **아직 확인하지 못한 것:** 손으로 붙여 넣는 과정 전체를 실제 편집기에서 해 보는 것, 객관식과 식 답 칸, 여러 학생이 함께 쓰는 실제 수업. 문제가 있으면 [Issues](../../issues)에 알려 주세요.

## 꼭 알아 두세요

- **정답을 확인하세요.** 검산을 거치지만 틀릴 수 있습니다. 수업 전에 정답표를 보고 미리보기로 한 번 풀어 보세요.
- **저작권을 살피세요.** 교과서와 문제집에는 저작권이 있습니다. 활동을 널리 공유할 때는 변형 문항을 쓰고 책의 그림은 새로 그리세요.
- **학생 개인정보를 넣지 마세요.** 이름이나 성적이 든 자료는 가리고 올립니다.
- **비공식 도구입니다.** Amplify, Desmos, Anthropic과 관계가 없습니다. 붙여넣기는 편집기의 화면 복사 형식을 쓰며 공식으로 약속된 기능이 아니어서, Amplify가 바뀌면 안 될 수 있습니다.

## 어떻게 움직이나요

```
자료 → Claude가 읽고 풀기 → activity.json(활동 내용) → build_activity.py → 검토와 복사.html
                                                       ├ 검산과 표기 점검
                                                       └ 화면, 채점 CL, 그래프 조작 패널 만들기
```

Claude는 활동의 내용만 씁니다. 오류가 나기 쉬운 채점 코드와 그래프 조작 장치는 스크립트가 늘 같은 방식으로 만듭니다. 검산이 안 맞거나 수식이 화면에 안 보일 꼴이면 멈춥니다.

스크립트만 따로 써 볼 수도 있습니다. 파이썬 3 표준 라이브러리만 씁니다.

```bash
cd skills/math-to-amplify
python3 scripts/build_activity.py assets/example-probability.json --out 결과
```

| 파일 | 내용 |
|---|---|
| [`SKILL.md`](skills/math-to-amplify/SKILL.md) | Claude가 따르는 순서 |
| [`references/design.md`](skills/math-to-amplify/references/design.md) | 활동 설계 틀, 단원별로 끌어 볼 것, 점검표 |
| [`references/spec.md`](skills/math-to-amplify/references/spec.md) | `activity.json` 쓰는 법 |
| [`references/insert.md`](skills/math-to-amplify/references/insert.md) | Amplify에 넣는 법과 확인하는 법 |
| [`assets/example.json`](skills/math-to-amplify/assets/example.json) | 예시: 이차함수의 그래프와 직선 |
| [`assets/example-probability.json`](skills/math-to-amplify/assets/example-probability.json) | 예시: 조건부확률 |

## 출처와 라이선스

| 구분 | 이름 | 가져온 것 | 라이선스 |
|---|---|---|---|
| 만든 사람 | Gabriel Math | 이 스킬 | [MIT](LICENSE) |
| 참고한 스킬의 원작자 | **violindrumplay-oss** · [amplify-activities-skill](https://github.com/violindrumplay-oss/amplify-activities-skill) | 화면 JSON 형식, 채점·피드백 CL 패턴, 그래프 조작 패널, 화면 붙여넣기 방법 | MIT |
| 수식 표시 | [KaTeX](https://katex.org/) (Khan Academy와 기여자들) | `katex.min.js` | MIT |

자유롭게 쓰고, 고치고, 나눌 수 있습니다. 나눌 때는 **원작자 표시와 저작권 문구(`LICENSE`, `NOTICE.md`)를 꼭 함께 남겨 주세요.** 방탈출, 폴리그래프, 대량 제작 같은 더 넓은 기능은 원작자의 스킬을 보세요. 자세한 내용은 [NOTICE.md](skills/math-to-amplify/NOTICE.md)에 있습니다.

---

**English:** By Gabriel Math, adapted in part from [amplify-activities-skill](https://github.com/violindrumplay-oss/amplify-activities-skill) by violindrumplay-oss (MIT). A Claude skill that turns math textbook pages, worksheets, or photos into Amplify Classroom (formerly Desmos Classroom) activities with draggable graphs, hints, and auto-grading. It outputs a review page with per-screen copy buttons for pasting into the Activity Builder. Instructions and generated activities are in Korean. Unofficial; not affiliated with Amplify, Desmos, or Anthropic.
