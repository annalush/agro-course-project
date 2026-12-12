import { useEffect, useState } from 'react';
import type { FormEvent, ReactNode } from 'react';
import axios from 'axios';
import { Sprout } from 'lucide-react';
import s from './auth.module.css';

axios.defaults.xsrfCookieName='csrftoken';
axios.defaults.xsrfHeaderName='X-CSRFToken';
type Account={email:string;role:'editor'|'viewer'};
export default function AuthGate({children}:{children:(account:Account,logout:()=>Promise<void>)=>ReactNode}) {
 const [account,setAccount]=useState<Account|null>(null);const [registered,setRegistered]=useState<boolean|null>(null);const [checking,setChecking]=useState(true);const [busy,setBusy]=useState(false);const [email,setEmail]=useState('');const [password,setPassword]=useState('');const [confirm,setConfirm]=useState('');const [error,setError]=useState('');
 useEffect(()=>{let mounted=true;Promise.all([axios.get('/api/auth/status'),axios.get<Account>('/api/auth/me').catch(()=>null)]).then(([status,me])=>{if(mounted){setRegistered(status.data.registered);setAccount(me?.data||null);}}).catch(()=>{if(mounted)setError('Не удалось подключиться к серверу. Обновите страницу.');}).finally(()=>{if(mounted)setChecking(false)});return()=>{mounted=false}},[]);
 useEffect(()=>{const id=axios.interceptors.response.use(response=>response,error=>{if(error.response?.status===401 && !String(error.config?.url||'').startsWith('/api/auth/')){setAccount(null);setRegistered(true);setError('Сессия завершена. Войдите снова.');}return Promise.reject(error)});return()=>axios.interceptors.response.eject(id)},[]);
 const submit=async(e:FormEvent)=>{e.preventDefault();if(!registered && password!==confirm){setError('Пароли не совпадают.');return;}setBusy(true);setError('');try{const result=await axios.post<Account>(registered?'/api/auth/login':'/api/auth/register',{email,password});setAccount(result.data);setRegistered(true);setPassword('');setConfirm('');}catch(e){setError(axios.isAxiosError(e)?e.response?.data?.message || 'Не удалось подключиться к серверу.':'Не удалось выполнить запрос.');}finally{setBusy(false)}};
 const logout=async()=>{
  setError('');
  try {
   // Refresh the CSRF cookie before ending the session, including after a long idle period.
   await axios.get('/api/auth/status');
   await axios.post('/api/auth/logout',{});
   setAccount(null);setPassword('');
  } catch(e) {
   if(axios.isAxiosError(e) && e.response?.status===401){setAccount(null);setPassword('');setRegistered(true);return;}
   setError(axios.isAxiosError(e) && e.response?.status===403
    ? 'Не удалось подтвердить выход. Обновите страницу и попробуйте снова.'
    : 'Не удалось выйти. Проверьте подключение и повторите попытку.');
  }
 };
 if(checking)return <div className={s.screen}><div className={s.card}>Загрузка...</div></div>;
 if(account)return <>{error&&<div role="alert" className={s.globalError}>{error}</div>}{children(account,logout)}</>;
 return <main className={s.screen}><div className={s.card}><div className={s.brand}><span><Sprout size={23}/></span><strong>АгроУчёт</strong></div><h1>{registered?'Вход в аккаунт':'Создание аккаунта предприятия'}</h1><p>{registered?'Войдите, чтобы продолжить работу с расходами.':'Первый аккаунт получит доступ к существующим данным предприятия.'}</p>{error&&<div className={s.error} role="alert">{error}</div>}{registered!==null&&<form onSubmit={e=>void submit(e)}><label>Электронная почта<input type="email" value={email} onChange={e=>setEmail(e.target.value)} required maxLength={160} autoComplete="username"/></label><label>Пароль<input type="password" value={password} onChange={e=>setPassword(e.target.value)} required minLength={10} maxLength={128} autoComplete={registered?'current-password':'new-password'}/></label>{!registered&&<><small>Не менее 10 символов. Сохраните пароль в надёжном месте.</small><label>Повторите пароль<input type="password" value={confirm} onChange={e=>setConfirm(e.target.value)} required minLength={10} maxLength={128} autoComplete="new-password"/></label></>}<button disabled={busy}>{busy?'Подождите...':registered?'Войти':'Зарегистрироваться'}</button></form>}</div></main>;
}
