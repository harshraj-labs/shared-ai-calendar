"use client";
import EventForm,{FormValue} from "./EventForm";
export default function EventModal({initial,onSubmit,onCancel}:{initial?:Partial<FormValue>;onSubmit:(v:FormValue)=>Promise<void>;onCancel:()=>void}){return <div style={{position:"fixed",inset:0,background:"#10182888",display:"grid",placeItems:"center",padding:20,zIndex:1000}}><div className="panel" style={{width:"min(520px,100%)",maxHeight:"90vh",overflow:"auto"}}><h2>{initial?"Edit event":"Create event"}</h2><EventForm initial={initial} onSubmit={onSubmit} onCancel={onCancel}/></div></div>}
