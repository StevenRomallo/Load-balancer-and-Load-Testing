import { run } from './common.js';
export const options = { vus: 2, duration: '8s', thresholds: {http_req_failed:['rate<0.01'], checks:['rate==1']} };
export default run;
