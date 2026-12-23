# Amplify에 넣기

## 1. 기본: 교사가 복사해서 붙인다 (도구가 없어도 됨)
검토 페이지를 **컴퓨터의 크롬이나 엣지**에서 연다. 순서는 페이지 맨 위에 적혀 있다. 막힐 때:

| 증상 | 할 일 |
|---|---|
| 붙여넣기를 눌러도 아무 일이 없음 | 편집 화면의 작은 화면 그림(썸네일)을 한 번 클릭한 뒤 다시 붙임. 글상자에 커서가 있으면 안 들어감 |
| 첫 화면을 붙였는데 화면 수가 그대로 | 정상. 새 활동의 빈 1번 화면이 채워진 것 |
| 순서가 섞임 | 붙인 화면은 **지금 고른 화면 바로 뒤**에 들어감. 마지막 화면을 고르고 붙임 |
| 사파리·파이어폭스·휴대폰에서 안 됨 | 크롬이나 엣지로 엶. 이 방식은 크롬 계열끼리만 전달됨 |
| 채팅 안 미리보기에서 복사가 안 됨 | 파일을 내려받아 크롬으로 엶 |
| ⚠ 표시가 뜸 | 이름이 겹친 것일 수 있음. `prefix`를 주고 다시 만듦 |

## 2. Claude가 브라우저로 직접 넣는다
사용자가 부탁했고, 자바스크립트를 실행할 수 있는 브라우저 도구가 있을 때만.
1. 사용자가 Amplify에 로그인하고 **새 빈 활동의 편집 화면**을 연다. 로그인은 사용자가 한다.
2. 화면 썸네일을 실제로 클릭해 포커스를 둔다.
3. `scripts/paste_screens.js`를 그 탭에서 실행하고 `screens.json`을 넣는다. 파일을 올리는 도구가 있으면 `__m2a.input()`이 만든 칸에 올린 뒤 `await __m2a.fromInput()`. 없으면 `screens.min.js`를 읽어 그대로 실행한다(화면을 줄여 담은 것). 돌려받은 값이 만들 때 나온 '화면 묶음 지문(check)'과 같아야 옮기는 동안 바뀐 것이 없다. 다르면 넣지 않는다.
   새 활동은 공유 설정이 처음에 '링크'로 되어 있다. 시험용이면 **비공개**로 바꾼다. 창이 좁으면 "화면이 작습니다"가 떠서 편집 화면이 안 나오니 폭을 1300 이상으로 한다.
4. `await __m2a.paste(0, 6)`, `await __m2a.paste(6, 12)`처럼 나눠 붙인다. 돌려받은 화면 수가 늘었는지 본다.
5. 미리보기에서 정답·오답을 하나씩 넣어 본다. 오류가 나면 멈추고 1번 방법을 안내한다.

이 붙여넣기는 편집기의 화면 복사 기능과 같은 형식을 쓰지만 공식으로 약속된 기능은 아니다. Amplify가 바뀌면 안 될 수 있다. 발행·배정·공유 바꾸기·화면 삭제는 하지 않는다. 수업 중인 활동은 고치기 전에 묻는다.

## 3. 그래프를 실제 데스모스로 확인
`classroom.amplify.com/activity/…` 공개 활동 페이지에는 데스모스 계산기가 실려 있다(로그인 불필요). 그 탭에서 보이는 칸을 하나 만들어 `calculatorState`를 넣는다.
```js
const d = document.createElement('div'); d.id = 'm2a'; d.style.cssText = 'position:fixed;left:20px;top:20px;width:804px;height:600px;z-index:99999;background:#fff';
document.body.append(d); window.m2a = Desmos.GraphingCalculator(d, {expressions: false}); m2a.setState(상태);
await new Promise(r => setTimeout(r, 2500));
JSON.stringify(Object.entries(m2a.expressionAnalysis).filter(([, v]) => v.isError).map(([k, v]) => [k, v.errorMessage]))   // [] 이면 식 오류 없음
```
화면을 캡처하고, 손잡이를 실제로 끌어 미션 목표값에 닿는지 본다. 끝나면 `m2a.destroy()` 하고 칸을 지운다.

## 4. 있는 활동 읽기
활동 페이지를 연 탭에서 `await (await fetch('/activity/<id>', {headers: {accept: 'application/json'}})).json()` → `content.steps`. 링크로 공유된 활동만 열린다. 사용자의 활동이거나 사용자가 검토를 맡긴 것만 읽고, 남의 활동을 그대로 옮겨 만들지 않는다. 브라우저 도구가 없으면 화면 캡처를 부탁한다.
