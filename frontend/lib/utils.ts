export function localInput(iso:string){const d=new Date(new Date(iso).getTime()-new Date(iso).getTimezoneOffset()*60000);return d.toISOString().slice(0,16)}
export function asOffset(value:string){return new Date(value).toISOString()}
