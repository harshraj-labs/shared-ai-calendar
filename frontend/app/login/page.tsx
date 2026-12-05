const API=process.env.NEXT_PUBLIC_API_BASE_URL || "https://shared-ai-calendar-api.onrender.com";
export default function Login(){return <main className="page"><section className="panel"><h1>Sign in</h1><a className="btn" href={`${API}/auth/google`}>Continue with Google</a></section></main>}
