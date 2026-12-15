import http from 'k6/http';
import {check} from 'k6';
export const options={vus:1,duration:'3s'};
export default function(){const r=http.get('http://127.0.0.1:8128/work'); let b={}; try {b=r.json()} catch(e) {} check(r,{'status 200':x=>x.status===200,'workload':()=>b.iterations===162800,'placeholder':()=>b.lab_id==='PENDING_LAB_ID','container':()=>!!b.served_by_container_id});}
