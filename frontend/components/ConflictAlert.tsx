"use client";
import AlternativeSlots from "./AlternativeSlots";
export default function ConflictAlert({detail,onSelect}:{detail:any;onSelect:(s:any)=>void}){return <div className="error"><b>Scheduling conflict detected</b>{(detail?.conflicts||[]).map((e:any)=><p key={e.id}>{e.summary} — {e.creator_email} ({new Date(e.start).toLocaleString()} to {new Date(e.end).toLocaleTimeString()})</p>)}<AlternativeSlots slots={detail?.alternative_slots||[]} onSelect={onSelect}/></div>}
