"use client";
import {useState} from "react";
export type FormValue={summary:string;start:string;end:string;timezone:string;description:string};
export default function EventForm({initial,onSubmit,onCancel}:{initial?:Partial<FormValue>;onSubmit:(v:FormValue)=>Promise<void>;onCancel:()=>void}){
 const [summary,S]=useState(initial?.summary||""),[start,A]=useState(initial?.start||""),[end,B]=useState(initial?.end||""),[timezone,T]=useState(initial?.timezone||"Asia/Kolkata"),[description,D]=useState(initial?.description||""),[busy,Q]=useState(false);
 async function submit(e:React.FormEvent){e.preventDefault();Q(true);try{await onSubmit({summary,start,end,timezone,description})}finally{Q(false)}}
 return <form onSubmit={submit}><label className="field">Title<input required value={summary} onChange={e=>S(e.target.value)}/></label><label className="field">Start<input required type="datetime-local" value={start} onChange={e=>A(e.target.value)}/></label><label className="field">End<input required type="datetime-local" value={end} onChange={e=>B(e.target.value)}/></label><label className="field">Timezone<input value={timezone} onChange={e=>T(e.target.value)}/></label><label className="field">Description<textarea value={description} onChange={e=>D(e.target.value)}/></label><div className="row"><button className="btn" disabled={busy}>{busy?"Saving...":"Save event"}</button><button type="button" className="btn secondary" onClick={onCancel}>Cancel</button></div></form>
}
