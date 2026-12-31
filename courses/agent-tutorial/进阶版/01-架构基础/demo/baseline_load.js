import http from 'k6/http';
import { check } from 'k6';

// k6 constant-arrival-rate baseline for 小云网关.
// Start mock upstream + mini gateway first (see 02-LLM网关/demo/README.md).
//
// Run:
//   k6 run -e TARGET=http://127.0.0.1:9200/v1/chat/completions \
//          -e RATE=50 -e DURATION=30s baseline_load.js
//
// Docker (if image is available locally):
//   docker run --rm --network host -i grafana/k6 run - \
//     -e TARGET=http://127.0.0.1:9200/v1/chat/completions < baseline_load.js

export const options = {
  scenarios: {
    steady: {
      executor: 'constant-arrival-rate',
      rate: Number(__ENV.RATE || 50),
      timeUnit: '1s',
      duration: __ENV.DURATION || '30s',
      preAllocatedVUs: Number(__ENV.PRE_VUS || 100),
      maxVUs: Number(__ENV.MAX_VUS || 200),
    },
  },
  thresholds: {
    http_req_failed: ['rate<0.01'],
    http_req_duration: ['p(95)<800', 'p(99)<1500'],
  },
};

const target = __ENV.TARGET || 'http://127.0.0.1:9200/v1/chat/completions';

export default function () {
  const payload = JSON.stringify({
    model: 'mock-model',
    stream: false,
    messages: [{ role: 'user', content: 'hello from k6' }],
  });
  const res = http.post(target, payload, {
    headers: {
      'Content-Type': 'application/json',
      'X-Tenant': 'loadtest',
    },
  });
  check(res, {
    'status is 200': (r) => r.status === 200,
  });
}
