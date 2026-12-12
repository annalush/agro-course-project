import { useEffect, useState } from 'react';
import type { FormEvent } from 'react';
import axios from 'axios';
import { CheckCircle2, Save } from 'lucide-react';
import base from './styles.module.css';
import extra from './profile-import.module.css';
const s = {...base, ...extra};

type ProfileData = { name:string; position:string; email:string; phone:string; company:string; industry:string; address:string; inn:string };
const blank: ProfileData = { name:'', position:'', email:'', phone:'', company:'', industry:'', address:'', inn:'' };

export default function Profile({canEdit}:{canEdit:boolean}) {
  const [data, setData] = useState<ProfileData>(blank);
  const [loading, setLoading] = useState(true);
  const [loadFailed, setLoadFailed] = useState(false);
  const [saving, setSaving] = useState(false);
  const [notice, setNotice] = useState('');
  const [error, setError] = useState('');
  useEffect(() => {
    let mounted = true;
    axios.get<ProfileData>('/api/profile').then(response => { if (mounted) setData(response.data); }).catch(() => { if (mounted) { setLoadFailed(true); setError('Не удалось загрузить профиль. Обновите страницу и попробуйте ещё раз.'); } }).finally(() => { if (mounted) setLoading(false); });
    return () => { mounted = false; };
  }, []);
  const update = (field: keyof ProfileData, value: string | boolean | number) => { setData(previous => ({...previous, [field]:value})); setNotice(''); };
  const save = async (event: FormEvent<HTMLFormElement>) => {
    event.preventDefault(); setSaving(true); setError(''); setNotice('');
    try { const response = await axios.put<ProfileData>('/api/profile', data); setData(response.data); setNotice('Данные профиля сохранены'); }
    catch (e) { setError(axios.isAxiosError(e) ? e.response?.data?.message || 'Не удалось сохранить профиль. Проверьте соединение.' : 'Не удалось сохранить профиль.'); }
    finally { setSaving(false); }
  };
  const initials = data.name.trim().split(/\s+/).filter(Boolean).slice(0,2).map(part => part[0].toUpperCase()).join('') || 'А';
  if (loading) return <div className={s.empty}>Загружаем профиль...</div>;
  if (loadFailed) return <div className={s.error} role="alert">{error}</div>;
  return <div className={s.profileLayout}>
    <aside className={s.profileSummary}>
      <div className={s.profileAvatar}>{initials}</div>
      <h2>{data.name || 'Профиль сотрудника'}</h2>
      <p>{data.position || 'Укажите должность'}</p>
      <div className={s.profileDivider}/>
      <span className={s.profileLabel}>Предприятие</span>
      <strong>{data.company || 'Название не указано'}</strong>
      <small>{data.industry || 'Направление деятельности'}</small>
    </aside>
    <form onSubmit={event => void save(event)} className={s.profileForm}><fieldset disabled={!canEdit} className={s.profileFieldset}>
      <section className={s.card}>
        <div className={s.profileSectionHead}><div><h3>Данные сотрудника</h3><p>Контактная информация ответственного за учёт</p></div></div>
        <div className={s.formGrid}>
          <label>Имя и фамилия<input maxLength={160} value={data.name} onChange={e=>update('name',e.target.value)} placeholder="Например, Анна Иванова"/></label>
          <label>Должность<input maxLength={160} value={data.position} onChange={e=>update('position',e.target.value)} placeholder="Например, экономист"/></label>
          <label>Электронная почта<input type="email" maxLength={160} value={data.email} onChange={e=>update('email',e.target.value)} placeholder="name@company.ru"/></label>
          <label>Телефон<input type="tel" maxLength={160} value={data.phone} onChange={e=>update('phone',e.target.value)} placeholder="+7 (___) ___-__-__"/></label>
        </div>
      </section>
      <section className={s.card}>
        <div className={s.profileSectionHead}><div><h3>Данные предприятия</h3><p>Информация о вашем хозяйстве</p></div></div>
        <div className={s.formGrid}>
          <label>Название предприятия<input maxLength={160} value={data.company} onChange={e=>update('company',e.target.value)} placeholder="Например, ООО «Колос»"/></label>
          <label>Направление деятельности<input maxLength={160} value={data.industry} onChange={e=>update('industry',e.target.value)} placeholder="Например, растениеводство"/></label>
          <label>ИНН<input inputMode="numeric" pattern="[0-9]{10}|[0-9]{12}" title="Введите 10 или 12 цифр" maxLength={12} value={data.inn} onChange={e=>update('inn',e.target.value)} placeholder="10 или 12 цифр"/></label>
          <label>Адрес<input maxLength={250} value={data.address} onChange={e=>update('address',e.target.value)} placeholder="Регион, населённый пункт"/></label>
        </div>
      </section>
      {error && <div className={s.error} role="alert">{error}</div>}
      <div className={s.profileActions}>{notice && <span className={s.profileNotice}><CheckCircle2 size={16}/>{notice}</span>}<button className={s.primary} disabled={saving}><Save size={17}/>{saving?'Сохраняем...':'Сохранить изменения'}</button></div>
    </fieldset></form>
  </div>;
}
