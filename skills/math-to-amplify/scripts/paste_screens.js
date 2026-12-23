// Amplify 편집 화면 탭에서 실행. screens.json의 화면을 차례로 붙인다. 발행하지 않는다.
// __m2a.input() → 만들어진 파일 칸에 screens.json을 올림 → await __m2a.fromInput() → 썸네일 클릭 → await __m2a.paste(0, 6) …
window.__m2a = {
  steps: window.__m2a?.steps || null,   // screens.min.js를 먼저 실행했으면 그 화면을 씀
  count: () => document.querySelectorAll('[role=option]').length,
  input() {
    let i = document.getElementById('__m2a_file');
    if (!i) {
      i = document.createElement('input'); i.type = 'file'; i.id = '__m2a_file'; i.setAttribute('aria-label', 'screens.json upload');
      i.style.cssText = 'position:fixed;left:-9999px;top:0'; document.body.appendChild(i);
    }
    return 'ready';
  },
  async fromInput() {
    this.steps = JSON.parse(await document.getElementById('__m2a_file').files[0].text());
    return this.steps.length + '장 읽음';
  },
  async paste(from, to) {
    if (!/\/edit/.test(location.pathname)) return '편집 화면이 아님: ' + location.pathname;
    const log = [];
    for (let i = from; i < Math.min(to, this.steps.length); i++) {
      if (document.activeElement) document.activeElement.blur();
      const data = new DataTransfer();
      data.setData('vnd.desmos.ab.screen', JSON.stringify({version: 3, stepConfig: {version: 1, steps: [this.steps[i]]}, licenses: [], retailAssetIds: [], copyType: 'screen'}));
      document.dispatchEvent(new ClipboardEvent('paste', {clipboardData: data, bubbles: true, cancelable: true}));
      await new Promise(r => setTimeout(r, 2800));
      log.push(`${i + 1}/${this.steps.length} ${this.steps[i].title} → 화면 ${this.count()}장`);
    }
    return log.join('\n');
  }
};
