# 07 前端工程进阶

> 面向会基础 HTML/CSS/JS、写过简单页面的开发者。  
> 目标：不再只会「调样式/装组件」，而是能解释浏览器怎么渲染、性能为什么慢、安全边界在哪、框架和渲染模式怎么取舍。

## 章节地图

| 章 | 标题 | 核心内容 | 实验 / 产出 |
| --- | --- | --- | --- |
| 1 | [浏览器渲染与关键渲染路径](01-浏览器渲染与关键渲染路径.md) | DOM/CSSOM、Style/Layout/Paint/Composite、重排/重绘、合成层、CSP/阻塞资源 | 用 DevTools 录制页面加载与动画，标出每个阶段 |
| 2 | [JavaScript 运行时与事件循环](02-JavaScript运行时与事件循环.md) | 执行上下文、调用栈、任务/微任务、Promise/async、内存与泄漏、长任务、Web Worker | 预测事件循环输出；复现主线程阻塞并用 Worker 修复 |
| 3 | [框架、状态与渲染模式](03-框架状态与渲染模式.md) | React/Vue 更新模型、VDOM vs Signals、状态分层、CSR/SSR/SSG/Streaming、hydration、BFF | 用无构建示例对比 VDOM/Signals；做一次 SSR 取舍分析 |
| 4 | [性能工程与 Core Web Vitals](04-性能工程与CoreWebVitals.md) | LCP/INP/CLS、字段 vs 实验室数据、关键渲染路径、资源加载、代码分割、HTTP 缓存/CDN | 本地 CWV 页面：正常/慢 LCP/CLS/INP，写优化前后报告 |
| 5 | [Web 安全与网络](05-Web安全与网络.md) | CORS、Cookie/SameSite、CSRF、XSS、CSP、安全响应头、缓存语义 | 运行安全 demo：CORS 预检、CSP 拦截、CSRF token、HttpOnly |
| 6 | [工程化、测试与可访问性](06-工程化测试与可访问性.md) | TypeScript、Vite、Monorepo、Vitest/Playwright、axe、WCAG、键盘与读屏 | 给一个表单写单测 + E2E + axe；做键盘/读屏检查 |

## Demo

| Demo | 路径 | 用途 |
| --- | --- | --- |
| 渲染流水线实验 | [demo/render-lab.html](demo/render-lab.html) | 对比 left/background/transform 动画与主线程阻塞 |
| 事件循环实验 | [demo/event-loop.html](demo/event-loop.html) | 预测并验证同步/微任务/宏任务顺序 |
| CWV 本地实验 | [demo/cwv-lab.html](demo/cwv-lab.html) | `?slow=1` 测 LCP、`?shift=1` 测 CLS、点击测 INP |
| 安全演示 | [demo/security_demo.py](demo/security_demo.py) | 纯标准库：缓存头、CORS 预检、CSP nonce、CSRF token |
| VDOM vs Signals | [demo/mini-vdom-signals.html](demo/mini-vdom-signals.html) | 无构建对比两种更新模型 |

## 深入阅读

- [MDN Web Docs](https://developer.mozilla.org/zh-CN/)｜[How browsers work](https://developer.mozilla.org/en-US/docs/Web/Performance/Guides/How_browsers_work)｜[Critical rendering path](https://developer.mozilla.org/en-US/docs/Web/Performance/Guides/Critical_rendering_path)
- [web.dev: Web Vitals](https://web.dev/articles/vitals)｜[Rendering on the Web](https://web.dev/articles/rendering-on-the-web)｜[Learn Performance](https://web.dev/learn/performance/)
- [现代 JavaScript 教程](https://zh.javascript.info/)｜[MDN Execution model](https://developer.mozilla.org/en-US/docs/Web/JavaScript/Reference/Execution_model)｜[MDN Microtasks](https://developer.mozilla.org/en-US/docs/Web/API/HTML_DOM_API/Microtask_guide)
- [TypeScript Handbook](https://www.typescriptlang.org/docs/handbook/intro.html)｜[Vite 中文文档](https://cn.vite.dev/guide/)｜[React Learn](https://zh-hans.react.dev/learn)｜[Vue 指南](https://cn.vuejs.org/guide/introduction.html)
- [Playwright](https://playwright.dev/docs/intro)｜[Vitest](https://vitest.dev/guide/)｜[WCAG 2.2 Quick Reference](https://www.w3.org/WAI/WCAG22/quickref/)（脚本访问可能 403，可用 [WebAIM Checklist](https://webaim.org/standards/wcag/checklist)）
- [OWASP Cheat Sheet Series](https://cheatsheetseries.owasp.org/)：XSS、CSRF、CSP、CORS、Session

## 发散思考

1. 为什么改 `left` 的动画比改 `transform` 更容易卡？如果两个都写成 60fps，用户体感有差别吗？
2. 为什么 `await Promise.resolve()` 不能解决主线程阻塞？什么时候必须用 Worker？
3. SSR 一定比 CSR 快吗？在什么业务里 SSR 反而让 INP 更差？
4. VDOM 和 Signals 各自适合什么规模/更新模式？为什么「更细粒度」不等于「所有场景更快」？
5. LCP 很好但 INP 很差，你会先查什么？反过来呢？
6. `localStorage` 存 JWT 和 `HttpOnly` Cookie 存 Session，各自的攻击面是什么？
7. CORS 不是授权，那它到底解决什么问题？为什么表单 POST 能绕过预检做 CSRF？
8. CSP 应该一上来就全量拦截还是先 Report-Only？为什么？
9. 你会怎么给一个 5 人团队制定前端性能/安全/测试门禁，而不是只加一堆工具？

## 完成标准

- 能用 DevTools 解释一次页面加载的渲染阶段和瓶颈；
- 能写对事件循环顺序题，并解释微任务/渲染机会；
- 能说清 CORS/CSRF/XSS/CSP/Cookie 的关系，并给出防护；
- 能根据业务选择 CSR/SSR/SSG/流式渲染，写出取舍与代价。
