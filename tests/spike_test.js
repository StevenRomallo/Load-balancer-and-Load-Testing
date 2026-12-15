import { run } from './common.js';
const peak = Number(__ENV.PEAK_VUS || 58);
export const options = { stages: [{duration:"10s",target:20},{duration:"9s",target:20},{duration:"1s",target:peak},{duration:"39s",target:peak},{duration:"1s",target:20},{duration:"10s",target:0}], thresholds: {http_req_duration:['p(95)<300'],http_req_failed:['rate<0.01'],checks:['rate==1']} };
export default run;
