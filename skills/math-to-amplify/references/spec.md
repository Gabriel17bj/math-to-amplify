# activity.json 쓰는 법

본보기: `assets/example.json`. 쓰지 않는 항목은 통째로 뺀다. 화면은 아래 순서대로 만들어진다.

## 글 표기 (모든 글 공통)
- 수식은 역따옴표: `` "`y=x^{2}`의 그래프" ``. `$…$`는 쓰지 않는다. JSON이므로 역슬래시는 두 번(`` "`\\frac{1}{2}`" ``).
- 굵게는 `**글**`. 굵게 안에는 수식을 넣지 않는다. 줄바꿈은 `\n`.
- 한글은 역따옴표 밖에. `\text`, `\begin`, `\mathrm`, `\binom`은 Amplify 메모에서 안 보여 오류로 막는다(조합은 `` `{}_{5}C_{2}` ``). `°`, `∩`, `⋯` 같은 것은 자동으로 바뀐다.

## 항목
| 항목 | 꼴 | 설명 |
|---|---|---|
| title * | 글 | 활동 제목 |
| unit, question, idea, standard, previous, intro | 글 | 표지에 보임. `standard`(성취기준 코드와 문구)는 자료나 사용자가 준 것만. 기억으로 쓰지 않는다 |
| teacher_notes | 글 | 표지의 교사 팁(시간 배분, 건너뛸 화면) |
| predict | 글 | 예상 질문 |
| explore | 목록 | `{title, guide, graph, questions:[{q, sample}], ask}` |
| missions | 목록 | `{title, guide, target:{변수:값}, problem:{문항}, graph?, rule?, show_info?}`. graph를 빼면 마지막 탐색 그래프를 다시 씀. `rule:false`면 규칙 쓰기를 뺌. 답이 새지 않게 `info` 글은 미션에서 숨는다. 꼭 보여야 하고 답을 말하지 않을 때만 `show_info:true` |
| concepts, debates | 목록 | `{q, sample, ask}` |
| generalization | 글 | 제출 뒤에 보이는 모범 문장 |
| problems | 목록 | 아래 '문항' |
| score | false | 점수 화면을 빼고 싶을 때만 |
| reflect | 글 목록 | 성찰 질문 |
| prefix | 영문 | 있는 활동에 화면을 보탤 때 이름 앞에 붙임(예 `"b"`) |

`sample`은 예시 답, `ask`는 교사 발문이다. 학생에게 안 보인다.

## 문항
```json
{"prompt": "…의 값을 구하시오.",
 "answers": [{"label": "`k` =", "answer": "4", "verify": "(-4)^2/4"}],
 "hint": "…", "solution": "…", "source": "○○ 교과서 52쪽 3번"}
```
- **answers의 칸**
  - `answer`, `verify`: 계산식. `+ - * / ^`, `sqrt sin cos tan ln log exp abs factorial comb perm pi e`를 쓴다. 예 `"3/2"`, `"2*sqrt(3)"`. 곱하기는 꼭 `*`.
  - `show`: 정답표에 보일 꼴. 분수·근호면 적는다. 예 `` "`2\\sqrt{3}`" ``
  - `tolerance`: 어림수를 받을 때 허용 오차. 예 `0.01`
  - `strict: true`: 답 칸에 문자를 붙여 쓴 것(`26x`)을 오답으로. 계수를 묻는 칸에 쓴다
  - `type: "expression"`: 한 문자의 식. `"vars": ["x"], "answer": "2*x+1", "verify": "…"`. 값이 같으면 꼴이 달라도 정답
- **객관식**: `answers` 대신 `"choices": ["…", …], "answer": 3, "verify_note": "다른 보기가 아닌 까닭"`. answer는 1부터 세는 번호
- **서술형**: `answers`도 `choices`도 없이. 채점하지 않고 모범 답안(`solution`)을 보여 준다
- **그래프**: `graph`를 넣으면 왼쪽에 그래프, 오른쪽에 문제
- **그림**: `"figure": {"file": "잘라낸 그림.png", "alt": "그림 설명", "where": "52쪽 3번 그림"}`. 그림은 자동으로 들어가지 않고, 검토 페이지에 "직접 넣어 주세요"와 함께 보인다. Amplify에 올린 주소가 있으면 `url`
- **손풀이 칸**: `"sketch": true`

## 그래프
```json
{"x": [-4, 6], "y": [-4, 12],
 "sliders": [{"var": "n", "min": -4, "max": 6, "step": 1, "value": 3, "label": "절편 n"}],
 "define": ["A=\\frac{n}{2}"],
 "draw": [{"latex": "y=x^{2}", "color": "#2d70b3"}, {"latex": "(A,A^{2})", "size": 10}],
 "info": [{"calc": "D=n+1", "label": "D = ${D}"}]}
```
- 오른쪽에 끌기 손잡이와 값이 보이는 패널이 자동으로 생긴다. `x`, `y`는 패널을 뺀 수학 영역의 범위다.
- 원·정사각형·직각처럼 **모양이 중요하면 `"square": true`**.
- 손잡이가 움직이는 대상과 **같은 색**이 되게 `sliders`에 `"color"`를 준다(없으면 빨강·파랑·초록 순).
- `sliders`는 3개까지가 좋다. 이름(`label`)은 9자 안쪽(길면 손잡이와 겹침). `info`의 `label`은 24자 안쪽으로 짧게.
- 점의 개수나 타일처럼 좌표가 필요 없는 그림은 `"axes": false`(축과 눈금을 숨김).
- 변수 이름: 한 글자나 `a_{1}` 꼴. `e r t x y i`는 못 쓴다.
- `draw`에 더 쓸 수 있는 것: `style`("dashed"·"dotted"), `width`, `label`, `at`("above"·"right"…), `size`(점 크기). `(cos(t), sin(t))` 같은 매개변수 곡선은 `"curve": true`를 붙인다.
- 조건은 `\\{x>0\\}`. 조건에 따라 다른 값은 `\\{D>0:2,D=0:1,0\\}`. `\\ne`는 안 되니 부등식 두 개로 쓴다.
- 선분은 `\\operatorname{polygon}((0,0),(A,B))`. 함수 이름은 `\\sin`, `\\ln`처럼, 목록 함수는 `\\operatorname{total}(…)`처럼 쓴다. `5[1...3]`은 오류이니 `5\\cdot[1...3]`.
- 처음 상태와 양 끝 상태에서 점과 곡선이 화면 안에 있는지 값을 계산해 확인한다.
