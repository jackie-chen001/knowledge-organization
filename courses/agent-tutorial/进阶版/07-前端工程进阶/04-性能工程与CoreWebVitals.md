# 第 4 章 性能工程与 Core Web Vitals

> 模块：07-前端工程进阶  
> 预计时间：2.5 小时  
> 配套 demo：[demo/cwv-lab.html](demo/cwv-lab.html)

---

## 4.1 线上问题卡片

Lighthouse 分数 95，但用户仍然抱怨「打开慢、点了没反应」。

原因：

- Lighthouse 是实验室数据，不是真实用户分布；
- 只看 LCP，不看 INP/CLS；
- 没有按第 75 百分位评估；
- 优化了首屏图片，却把一个 1MB 的 JS 放进了主线程。

**性能不是一次跑分，是持续度量的产品指标。**

---

## 4.2 Core Web Vitals

| 指标 | 衡量 | 好 | 需改进 | 差 |
| --- | --- | --- | --- | --- |
| LCP | 加载：视口内最大内容绘制 | ≤2.5s | 2.5–4.0s | >4.0s |
| INP | 交互：点击/键盘到下次绘制 | ≤200ms | 200–500ms | >500ms |
| CLS | 视觉稳定：最大 session window | ≤0.1 | 0.1–0.25 | >0.25 |

评估口径：按**第 75 百分位**，移动端/桌面分开，三项都达标才算通过。

### 字段数据 vs 实验室数据

- **字段（RUM）**：真实用户，用 `web-vitals` 上报 `onLCP/onINP/onCLS`，按百分位聚合；或 CrUX/PageSpeed Insights；
- **实验室**：DevTools Performance / Lighthouse；无法测真实 INP，用 TBT 代理；
- 两者都要看：字段发现问题，实验室定位原因。

---

## 4.3 优化手段

### LCP

- 首屏大图压缩/正确尺寸/`fetchpriority="high"`；
- 去掉阻塞 CSS/JS；
- 服务端直接输出关键内容（SSR/Streaming）；
- 图片写 `width`/`height` 或 `aspect-ratio` 防 CLS。

### INP

- 拆分长任务（`scheduler.yield`/分片/Worker）；
- 减少主线程 JS：代码分割、按需 import、延迟非关键第三方脚本；
- 避免同步布局抖动；
- hydration 成本控制（islands/partial hydration）。

### CLS

- 图片/广告/横幅预留尺寸；
- 字体加载策略（`font-display`、尺寸匹配）；
- 动态插入内容放在预留区域。

---

## 4.4 资源加载、代码分割与缓存

**代码分割**：

```js
button.onclick = async () => {
  const { renderReport } = await import('./report.js'); // 点击后才加载
  renderReport(el);
};
```

- 按路由/交互拆包；过细会造成请求瀑布；
- 常用功能可预测预加载。

**HTTP 缓存**：

| 资源 | 策略 |
| --- | --- |
| 带内容哈希的 JS/CSS | `Cache-Control: public, max-age=31536000, immutable` |
| HTML / 未哈希资源 | `Cache-Control: no-cache` + ETag（未变返回 304） |
| 敏感接口 | `Cache-Control: private, no-store` |

注意：`no-cache` 是「可存但用前验证」，`no-store` 才是「不存」。

**CDN**：边缘缓存、就近接入、TLS、压缩、HTTP/2/3；但要设计缓存键、`Vary: Origin`、部署刷新。

---

## 4.5 动手实验

启动本地静态服务（`python3 -m http.server 8000`），打开 `demo/cwv-lab.html`：

1. 正常访问：观察 LCP、CLS、INP；
2. `?slow=1`：大图 3 秒后才插入，LCP 变差；**3 秒内不要点击**（首次输入会停止 LCP 记录）；
3. `?shift=1`：1.2 秒后插入无占位横幅，CLS 超标；给横幅预留高度后复测；
4. 点击慢按钮（350ms 忙等）：INP 跳到约 350ms；
5. 打开 DevTools 4x CPU 降速 + Network Slow 4G，重复观察；
6. 记录「正常 vs 优化」的 LCP/INP/CLS 对比表。

生产接入 `web-vitals`：

```js
import { onCLS, onINP, onLCP } from 'web-vitals';
const send = (metric) => navigator.sendBeacon('/analytics', JSON.stringify(metric));
onLCP(send); onINP(send); onCLS(send);
```

---

## 4.6 深入阅读

- [web.dev: Web Vitals](https://web.dev/articles/vitals)｜[LCP](https://web.dev/articles/lcp)｜[INP](https://web.dev/articles/inp)｜[CLS](https://web.dev/articles/cls)｜[阈值](https://web.dev/articles/defining-core-web-vitals-thresholds)
- [web.dev: Learn Performance](https://web.dev/learn/performance/)｜[Reduce JavaScript payloads](https://web.dev/articles/reduce-javascript-payloads-with-code-splitting)｜[Use long-term caching](https://web.dev/articles/use-long-term-caching)
- [MDN: HTTP caching](https://developer.mozilla.org/en-US/docs/Web/HTTP/Guides/Caching)｜[MDN: LCP](https://developer.mozilla.org/en-US/docs/Web/API/LargestContentfulPaint)｜[MDN: LayoutShift](https://developer.mozilla.org/en-US/docs/Web/API/LayoutShift)
- [Chrome DevTools Performance](https://developer.chrome.com/docs/devtools/performance/)（访问不稳定时用 [Edge DevTools](https://learn.microsoft.com/en-us/microsoft-edge/devtools/)）

---

## 4.7 发散思考

1. 为什么 Lighthouse 95 分但用户仍然觉得慢？字段数据和实验室数据差异来自哪？
2. LCP 很好但 INP 很差，先查什么？反过来呢？
3. 代码分割是不是越细越好？什么情况下会造成请求瀑布？
4. `no-cache` 和 `no-store` 在发布新版本/敏感接口上分别怎么用？
5. CDN 缓存了带 `Vary: Origin` 的响应，配置错会发生什么？
6. 如果第三次第三方脚本拖慢 INP，你会怎么和业务方谈取舍？
7. 如何给团队设性能预算并让它在 CI 中阻断回归？

---

## 本章小结

- 三个核心指标：LCP/INP/CLS，按第 75 百分位；
- 字段数据发现问题，实验室数据定位原因；
- 优化路径：关键路径/资源/长任务/布局稳定性/缓存/CDN；
- 性能是持续度量与门禁，不是一次性跑分。

下一章：[第 5 章 Web 安全与网络](05-Web安全与网络.md)
