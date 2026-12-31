# 第 2 章 JavaScript 运行时与事件循环

> 模块：07-前端工程进阶  
> 预计时间：2 小时  
> 配套 demo：[demo/event-loop.html](demo/event-loop.html)

---

## 2.1 线上问题卡片

一个搜索框输入越来越卡：

- 每次 `input` 都同步跑一大段过滤逻辑；
- 页面上的 loading 动画停住；
- 键盘输入有 300ms 延迟；
- 你以为「异步了」，但代码里是 `for` 循环 CPU 密集计算。

**JS 是单线程的：一个长任务会阻塞渲染和交互。**

---

## 2.2 执行模型与事件循环

1. 取一个任务，执行到调用栈清空（run-to-completion）；
2. 清空微任务队列（包括执行中新增的微任务）；
3. 浏览器判断是否渲染：`requestAnimationFrame` → Style → Layout → Paint → Composite；
4. 取下一个任务。

- **任务（宏任务）**：timer 回调、I/O、用户事件、消息事件、脚本执行；
- **微任务**：Promise 回调、`await` 之后继续执行、`queueMicrotask`、`MutationObserver`；
- 微任务清空后才会渲染；无限微任务链会饿死渲染；
- 长任务一般指 >50ms。

### 经典顺序题

```js
console.log('1: script start');
setTimeout(() => console.log('2: timeout'), 0);
Promise.resolve().then(() => console.log('3: then'));
(async () => {
  console.log('4: async start');
  await null;
  console.log('5: after await');
})();
console.log('6: script end');
```

输出：

```
1: script start
4: async start
6: script end
3: then
5: after await
2: timeout
```

解释：同步代码输出 1、4、6；`then` 入微任务 M1；`await null` 把后续排到 M2；栈清空后按 FIFO 清微任务（3、5）；最后才取 timer 任务（2）。

---

## 2.3 阻塞主线程

```js
button.onclick = () => {
  const start = performance.now();
  while (performance.now() - start < 1500) {} // 忙等 1.5s
};
```

点击后 1.5 秒内：旋转动画冻结、按钮无反馈、键盘输入卡住。

修复方式：

```js
for (let i = 0; i < items.length; ) {
  const end = Math.min(i + 50, items.length);
  for (; i < end; i++) work(items[i]);
  await new Promise((r) => setTimeout(r, 0)); // 让出到新任务
  // 现代 Chrome 可尝试 await scheduler.yield()
}
```

注意：`await Promise.resolve()` 只是微任务，**不能让出渲染**。

---

## 2.4 Web Worker

CPU 密集计算放到 Worker，主线程继续处理交互。

```js
// worker.js
self.onmessage = ({ data }) => {
  const start = performance.now();
  while (performance.now() - start < data.ms) {}
  self.postMessage({ done: true, ms: data.ms });
};
```

```js
const worker = new Worker('./worker.js');
worker.onmessage = ({ data }) => console.log('done', data.ms);
worker.postMessage({ ms: 1500 });
```

注意：

- Worker 没有 DOM；
- 消息默认结构化克隆，大 `ArrayBuffer` 可用转移列表零拷贝；
- 页面必须通过 `http://` 访问（`python3 -m http.server`），`file://` 常常加载不了 Worker。

---

## 2.5 内存与泄漏

常见泄漏：

- 组件卸载后没移除 `addEventListener` / 定时器 / 订阅；
- 闭包引用了大对象；
- 全局缓存只增不减；
- `MutationObserver` 未 disconnect。

排查：

- Chrome DevTools Memory：Heap snapshot / Allocation timeline；
- 对比操作前后的对象数量和 detached DOM 节点；
- 用 `WeakMap`/`WeakRef` 前先确认业务语义（不要依赖 `FinalizationRegistry` 时机）。

---

## 2.6 动手实验

打开 `demo/event-loop.html`：

1. 先手写预测，再运行顺序题；加入 `queueMicrotask`、`await new Promise(r => setTimeout(r, 0))`；
2. 点阻塞按钮，观察 rAF 计数/最大帧间隔；
3. 运行 Worker 页面（需要本地 http server），对比主线程卡顿；
4. 把 32MB `ArrayBuffer` 用转移列表发给 Worker，观察主线程 `byteLength` 变 0。

---

## 2.7 深入阅读

- [MDN: JavaScript execution model](https://developer.mozilla.org/en-US/docs/Web/JavaScript/Reference/Execution_model)
- [MDN: Using microtasks](https://developer.mozilla.org/en-US/docs/Web/API/HTML_DOM_API/Microtask_guide)
- [MDN: Memory management](https://developer.mozilla.org/en-US/docs/Web/JavaScript/Guide/Memory_management)
- [web.dev: Optimize long tasks](https://web.dev/articles/optimize-long-tasks)
- [MDN: Using Web Workers](https://developer.mozilla.org/en-US/docs/Web/API/Web_Workers_API/Using_web_workers)

---

## 2.8 发散思考

1. 为什么 `setTimeout(fn, 0)` 不是「立即执行」？它和微任务的区别是什么？
2. `await Promise.resolve()` 为什么不能解决主线程阻塞？什么时候必须用 Worker？
3. 一行微任务链无限递归会发生什么？为什么浏览器会「卡死」？
4. 事件循环里哪个阶段会渲染？如何验证某段代码阻塞了渲染？
5. Worker 和主线程传大对象，什么时候用转移（transferable）？
6. 如何排查一个 SPA 路由切换后的内存泄漏？你会看哪些快照字段？

---

## 本章小结

- JS 单线程 + 事件循环：任务→微任务→渲染机会→下一个任务；
- 长任务阻塞渲染和交互；切片或 Worker；
- 事件循环顺序题靠「同步→微任务 FIFO→宏任务」；
- 内存泄漏多来自监听器/定时器/闭包/缓存。

下一章：[第 3 章 框架、状态与渲染模式](03-框架状态与渲染模式.md)
