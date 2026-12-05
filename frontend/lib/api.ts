import type {CalendarEvent} from "@/types/calendar";
const API=process.env.NEXT_PUBLIC_API_BASE_URL || "https://shared-ai-calendar-api.onrender.com";
async function req<T>(path:string,init:RequestInit={}):Promise<T>{
 const res=await fetch(`${API}${path}`,{...init,credentials:"include",headers:{"Content-Type":"application/json",...(init.headers||{})},cache:"no-store"});
 const data=await res.json().catch(()=>({}));if(!res.ok)throw new Error(typeof data.detail==="string"?data.detail:JSON.stringify(data.detail||data));return data as T;
}
export const api={me:()=>req<{email:string}>("/auth/me"),events:()=>req<{events:CalendarEvent[]}>("/api/events"),create:(v:unknown)=>req("/api/events",{method:"POST",body:JSON.stringify(v)}),update:(id:string,v:unknown)=>req(`/api/events/${id}`,{method:"PATCH",body:JSON.stringify(v)}),remove:(id:string)=>req(`/api/events/${id}`,{method:"DELETE"}),logout:()=>req("/auth/logout",{method:"POST"})};
