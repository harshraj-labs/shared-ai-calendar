"use client";
export default function UserBadge({email}:{email?:string}){return <span style={{fontSize:11,background:"#e9edf6",color:"#243b72",padding:"3px 7px",borderRadius:20}}>{email||"Unknown"}</span>}
