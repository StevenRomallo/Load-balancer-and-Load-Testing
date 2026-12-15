import http from 'k6/http';
import { check } from 'k6';
export function run() {
  const r = http.get(`http://127.0.0.1:${__ENV.LAB_PORT || '8128'}/work`);
  let body = {}; try { body = r.json(); } catch (_) {}
  check(r, { 'status 200': x => x.status === 200, 'replica ID': () => !!body.served_by_container_id, 'Lab ID': () => body.lab_id === __ENV.LAB_ID, 'iterations': () => body.iterations === Number(__ENV.WORK_ITERATIONS || 162800) });
}
