"use client";
export default function Navbar({email,onLogout}:{email:string;onLogout:()=>void}){return <div className="header"><div><strong>Shared AI Calendar</strong><div><small>{email}</small></div></div><button className="btn secondary" onClick={onLogout}>Sign out</button></div>}
