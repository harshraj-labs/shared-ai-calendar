"use client";
import {useCallback,useEffect,useState} from "react";
import {useRouter} from "next/navigation";
import CalendarView from "@/components/CalendarView";
import EventModal,{FormValue} from "@/components/EventModal";
import ConflictAlert from "@/components/ConflictAlert";
import Navbar from "@/components/Navbar";
import {api} from "@/lib/api";
import {localInput,asOffset} from "@/lib/utils";
import type {CalendarEvent} from "@/types/calendar";

export default function CalendarPage(){
 const [email,E]=useState(""),[events,V]=useState<CalendarEvent[]>([]),[modal,M]=useState<null|{event?:CalendarEvent;start?:Date;end?:Date}>(null),[error,X]=useState<any>(null),[message,N]=useState("");
 const router=useRouter();
 const load=useCallback(async()=>{const r=await api.events();V(r.events)},[]);
 useEffect(()=>{(async()=>{try{const u=await api.me();E(u.email);await load()}catch{router.push("/")}})()},[load,router]);
 useEffect(()=>{const t=setInterval(()=>load().catch(()=>{}),5000);return()=>clearInterval(t)},[load]);
 async function save(v:FormValue){X(null);N("");const payload={summary:v.summary,start:asOffset(v.start),end:asOffset(v.end),timezone:v.timezone,description:v.description};try{if(modal?.event)await api.update(modal.event.id,payload);else await api.create(payload);M(null);await load();N("Calendar updated.")}catch(err:any){try{const p=JSON.parse(err.message);if(p.conflict!==undefined){X(p);return}}catch{}X({message:err.message})}}
 async function choose(slot:any){if(!modal)return;await save({summary:modal.event?.summary||"New event",description:modal.event?.description||"",timezone:slot.timezone||"Asia/Kolkata",start:localInput(slot.start),end:localInput(slot.end)})}
 async function remove(){if(!modal?.event||!confirm("Delete this event?"))return;await api.remove(modal.event.id);M(null);await load();N("Event deleted.")}
 return <main className="page"><Navbar email={email} onLogout={async()=>{await api.logout();router.push("/")}}/><div className="header"><div><h1>Shared calendar</h1><p>External changes refresh automatically.</p></div><div className="row"><button className="btn secondary" onClick={()=>load()}>Refresh</button><button className="btn" onClick={()=>M({start:new Date(),end:new Date(Date.now()+3600000)})}>+ New event</button></div></div>
 {message&&<div className="notice">{message}</div>}{error&&<ConflictAlert detail={error} onSelect={choose}/>}<CalendarView events={events} onCreate={(start,end)=>M({start,end})} onSelect={event=>M({event})}/>
 {modal&&<><EventModal initial={modal.event?{summary:modal.event.summary,start:localInput(modal.event.start),end:localInput(modal.event.end),timezone:modal.event.timezone||"Asia/Kolkata",description:modal.event.description||""}:modal.start?{start:localInput(modal.start),end:localInput(modal.end||new Date(modal.start.getTime()+3600000))}:undefined} onSubmit={save} onCancel={()=>{M(null);X(null)}}/>{modal.event&&<button className="btn danger" style={{position:"fixed",bottom:24,right:24,zIndex:1100}} onClick={remove}>Delete selected event</button>}</>}
 </main>
}
