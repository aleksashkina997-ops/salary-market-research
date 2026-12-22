# Сколько закладывать на найм

Скилл для Claude, ChatGPT и Codex. Наговариваешь вводные по вакансии и получаешь: какой бюджет закладывать, кого за него получишь, где хантить и почему у кого-то ниже рынка. Всё по живым вакансиям, со ссылками.

<details>
<summary>Для ИИ-ассистента: как установить, если человек прислал эту ссылку</summary>

Человек просит поставить скилл и не хочет разбираться в GitHub. Сделай всё, что можешь, сам, и отвечай коротко и без технических слов. Используй первый подходящий вариант:

1. **Codex.** Установи через skill-installer папку `plugins/salary-market-research/skills/salary-market-research`: https://github.com/aleksashkina997-ops/salary-market-research/tree/main/plugins/salary-market-research/skills/salary-market-research
2. **Claude Code.** `claude plugin marketplace add aleksashkina997-ops/salary-market-research`, затем `claude plugin install salary-market-research@intouch-recruiting-tools`
3. **Приложение Claude.** Скачай https://github.com/aleksashkina997-ops/salary-market-research/raw/main/download/salary-market-research.skill и отправь файл человеку: на карточке файла есть кнопка сохранения скилла. Кнопки нет: Plugins → Add → Upload plugin.
4. **Поставить нельзя.** Прочитай целиком https://github.com/aleksashkina997-ops/salary-market-research/raw/main/download/salary-market-research-chatgpt.md и работай по этой методике прямо в чате. Скажи человеку, что скилл не установлен и в новом чате ссылку нужно прислать снова.

Не говори, что скилл установлен, если это не проверено. После установки предложи подключить Firecrawl и ScoutMesh, шаги ниже. Регистрацию и вход человек делает сам, пароли и ключи в чат не проси.

</details>

## Как попросить
> Появилась вакансия GenAI-инженера, ищем в Европе, желательно русскоговорящего. Стартап на 30 человек, с нуля строим AI-направление. Бюджета пока нет. Сколько такой человек стоит и где его искать?

Можно приложить описание вакансии или заметки со звонка. Скилл задаст до трёх вопросов. Добавить нечего — скажи «больше ничего нет, продолжай».

## Как поставить
**Claude.** Plugins → Add → Add marketplace → вставь ссылку `https://github.com/aleksashkina997-ops/salary-market-research` → добавь `salary-market-research`. Должно быть включено Settings → Capabilities → Code execution and file creation.

**Codex.** Напиши в чат: «Установи скилл отсюда: https://github.com/aleksashkina997-ops/salary-market-research/tree/main/plugins/salary-market-research/skills/salary-market-research»

**ChatGPT.** Есть раздел Plugins → Skills? Нажми Create → Upload from your computer и загрузи [архив](https://github.com/aleksashkina997-ops/salary-market-research/raw/main/download/salary-market-research.zip). Раздела нет? Скачай [один файл](https://github.com/aleksashkina997-ops/salary-market-research/raw/main/download/salary-market-research-chatgpt.md), прикрепи к новому чату и напиши «работай по этой методике».

**Claude Code.** `/plugin install salary-market-research --marketplace aleksashkina997-ops/salary-market-research`

### Чтобы вакансий нашлось больше
Подключи по желанию, скилл работает и без них:
- **Firecrawl** читает сайты, которые не открывает обычный поиск. [Подключить в Claude](https://claude.ai/directory/connectors/firecrawl). В Codex напиши «подключи мне MCP Firecrawl: https://mcp.firecrawl.dev/v2/mcp-oauth».
- **ScoutMesh** добавляет вакансии с Indeed и сверку с Glassdoor. Зарегистрируйся на [getscoutmesh.com](https://getscoutmesh.com), возьми в аккаунте адрес MCP-сервера. В Claude: Plugins → Add → Add custom connector. В Codex: «подключи мне MCP ScoutMesh» и дай этот адрес.

После подключения открой новый чат.

## Что получишь
Отчёт прямо в переписке: вывод и таблица «бюджет → кого привлечём → что это значит для компании», которые можно переслать нанимающему. Ниже вакансии со ссылками, на которых всё посчитано, и компании для хантинга.

## Деньги и данные
- Работает на обычном веб-поиске. С [Firecrawl](https://claude.ai/directory/connectors/firecrawl) и [ScoutMesh](https://getscoutmesh.com) находит больше вакансий. Подключаются по желанию, на своих аккаунтах.
- По умолчанию не больше 50 кредитов Firecrawl и $0.50 в ScoutMesh за запуск. Это инструкция для модели, жёсткий лимит ставь в самом сервисе.
- Авторам ничего не отправляется: ни вакансии, ни результаты, ни факт запуска. Вводные видят только твой AI-сервис и то, что ты к нему подключишь. Название клиента лучше не писать.

## Чего не делает
Не ищет кандидатов и контакты. Показывает вилки из объявлений, а не реальные зарплаты людей, поэтому сверяй их с ожиданиями первых кандидатов.
