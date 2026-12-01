import { useEffect, useState } from 'react'
import api, { getErrorMessage } from './api'
export interface Report {id:string;title:string;description?:string;report_type:'lost'|'found';category:string;status:string;item_date:string;location_id?:string|null;location_description?:string|null;color?:string|null;processing_status?:string;is_owner?:boolean;score?:number}
export interface Location {id:string;name:string}
export interface Match {id:string;lost_report_id:string;found_report_id:string;score:number;status:string;match_level:string;evidence_coverage:number;breakdown:Record<string,unknown>;matched_item:Report}
export interface Question {id:string;question:string;expected_answer?:string;submitted_answer?:string}
export interface ClaimEvaluation {available:boolean;reason?:string;score?:number;match_level?:string;evidence_coverage?:number;breakdown?:Record<string,unknown>}
export interface Claim {evaluation?:ClaimEvaluation;id:string;report_id:string;lost_report_id:string|null;status:string;message:string;review_note?:string;is_finder:boolean;is_claimant:boolean;report:{id:string;title:string;status:string};verification:Question[]}
export interface Notice {id:string;type:string;title:string;message:string;is_read:boolean;created_at:string;related_report_id?:string;claim_id?:string}
export interface Conversation {claim_id:string;claim_status:string;item_title:string;participant_name:string;last_message:string|null;can_send:boolean}
export interface Message {id:string;message:string;created_at:string;is_mine:boolean}
export interface History {claim_id:string;item_title:string;claim_status:string;can_send:boolean;messages:Message[]}
export interface Dashboard {active_reports:number;potential_matches:number;recovered_reports:number;submitted_pending_claims:number;received_pending_claims:number}
export interface Profile {full_name:string;department:string|null;semester:number|null;email:string}
export interface Preferences {theme:'light'|'dim'|'dark'|'system';match_notifications:boolean;claim_notifications:boolean;message_notifications:boolean;email_notifications:boolean}
export const categories=['wallet','backpack','water bottle','mobile phone','laptop','charger','earphones','headphones','keys','identity card','notebook','textbook','umbrella','watch','glasses','calculator','pen','clothing','lunch box','other']
export function localDate(){const d=new Date();return `${d.getFullYear()}-${String(d.getMonth()+1).padStart(2,'0')}-${String(d.getDate()).padStart(2,'0')}`}
export function useGet<T>(url:string|null,interval=0){const [state,setState]=useState<{url:string|null;data:T|null;error:string;loading:boolean}>({url:null,data:null,error:'',loading:true});const [revision,setRevision]=useState(0);useEffect(()=>{if(!url)return;let live=true;let busy=false;async function load(){if(busy)return;busy=true;try{const {data}=await api.get<T>(url!);if(live)setState({url,data,error:'',loading:false})}catch(e){if(live)setState(s=>({url,data:s.url===url?s.data:null,error:getErrorMessage(e),loading:false}))}finally{busy=false}}void load();const timer=interval?window.setInterval(load,interval):undefined;return()=>{live=false;if(timer!==undefined)clearInterval(timer)}},[url,revision,interval]);return {...(state.url===url?state:{data:null,error:'',loading:!!url}),reload:()=>setRevision(x=>x+1)}}
