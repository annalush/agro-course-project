# Матрица трассируемости

| Артефакт / требование | Где описан | Реализация / проверка |
|---|---|---|
| FR-01, FR-02: вход и права | Описание, роли | `ledger/views.py` auth, `ledger/permissions.py`, `AuthGate.tsx`; `test_viewer_reads_but_cannot_mutate` |
| FR-03: категории и поставщики | UC-05, ER Category/Supplier | модели и API `categories`, `suppliers`; `Suppliers.tsx` |
| FR-04, FR-05: расходы и агроцикл | UC-01, IDEF A1, DFD 1.0 | `Expense`, `ExpenseSerializer`, `/expenses`; `main.tsx` |
| FR-06, FR-07: оплата и документы | UC-02, IDEF A2/A21–A23, DFD 2.0, BPMN-1 | `services.record_payment`, `Payment`, `/expenses/{id}/pay`, `/payments/{id}/documents`; `test_partial_and_full_payment` |
| FR-08: поиск и фильтры | Описание | фильтрация массива расходов в React `main.tsx` |
| FR-09: аналитика | UC-03, IDEF A3, DFD 3.0 | GET расходов и оплат, расчёты и графики в `main.tsx`, `exportReport.ts` |
| FR-10: импорт | UC-04 | `ImportExpenses.tsx`, `/expenses/import`; `test_import_is_atomic` |
| FR-11: профиль | ER Profile | `Profile`, `/profile`, `Profile.tsx` |
| FR-12: демонстрация и администрирование | README | `create_demo`, Django admin |
| DFD D1: категории, поставщики | DFD-1 | `ledger_category`, `ledger_supplier`; API соответствующих справочников |
| DFD D2: расходы, платежи | DFD-1 | `ledger_expense`, `ledger_payment`; API расходов и оплат |
| DFD входы сотрудника и результаты учёта | DFD-0/1 | POST/PUT/DELETE расходов и справочников, POST оплаты, GET списков |
| DFD запрос аналитики и отчёт руководителя | DFD-0/1 | GET расходов и оплат, расчёт на клиенте и экспорт XLSX |
| BPMN: ввод / исправление | BPMN-1 | действие сотрудника в форме React |
| BPMN: проверка / сохранение / расчёт | BPMN-1 | сериализатор `PaymentInputSerializer`, `record_payment` |
| ER Category | ER-1 | `Category`, `ledger_category`, миграции `0001`, `0002` |
| ER Supplier | ER-1 | `Supplier`, `ledger_supplier`, `0001` |
| ER Profile | ER-1 | `Profile`, `ledger_profile`, `0001` |
| ER Expense | ER-1 | `Expense`, `ledger_expense`, `0001` |
| ER Payment | ER-1 | `Payment`, `ledger_payment`, `0001` |
| Роли User / Session | ER-1 | Django `auth_user` и `django_session`, стандартные миграции |
| Платёж поставщику, хранение файлов документов | Границы проекта | за пределами реализации / перспективное развитие |
