"use client";
import FullCalendar from "@fullcalendar/react";
import dayGridPlugin from "@fullcalendar/daygrid";
import timeGridPlugin from "@fullcalendar/timegrid";
import interactionPlugin from "@fullcalendar/interaction";
import type {CalendarEvent} from "@/types/calendar";
import UserBadge from "./UserBadge";
export default function CalendarView({events,onCreate,onSelect}:{events:CalendarEvent[];onCreate:(s:Date,e:Date)=>void;onSelect:(e:CalendarEvent)=>void}){
 return <div className="fc"><FullCalendar plugins={[dayGridPlugin,timeGridPlugin,interactionPlugin]} initialView="timeGridWeek" headerToolbar={{left:"prev,next today",center:"title",right:"dayGridMonth,timeGridWeek,timeGridDay"}} selectable select={i=>onCreate(i.start,i.end)} events={events.map(e=>({id:e.id,title:e.summary,start:e.start,end:e.end,extendedProps:e}))} eventClick={i=>onSelect(i.event.extendedProps as CalendarEvent)} eventContent={a=><div><b>{a.event.title}</b><br/><UserBadge email={(a.event.extendedProps as CalendarEvent).creator_email}/></div>} height="auto"/></div>
}
