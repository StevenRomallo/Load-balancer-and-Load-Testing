import { run } from './common.js';
export const options={vus:1,duration:'5s',thresholds:{http_req_duration:['p(95)<0'],checks:['rate==1']}};
export default run;
