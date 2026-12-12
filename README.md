# skills-hub

> Для ИИ-ассистентов: инструкция по установке — [INSTALL.md](INSTALL.md).

Одни и те же скиллы в Claude, ChatGPT, Gemini и Grok-боте. Источник правды — Claude: скиллы правятся только там, хаб раз в неделю забирает изменения и раздаёт.

## Как устроено
| Шаг | Где | Что |
|---|---|---|
| 1. Экспорт | Claude, задача по понедельникам | `export_from_claude.py` копирует скиллы из `allowlist.txt` в `skills/` |
| 2. Проверка | там же + GitHub Actions | `leak_check.py` блокирует пуш при токенах, ID Slack, хостах joom.it, рабочих email |
| 3. Сборка | GitHub Actions | `build_targets.py` → `dist/` |
| 4. Раздача | каждая среда | см. ниже |
| 5. Уведомление | бот в личку Slack | какие скиллы изменились и что перезалить в ChatGPT |

## Среды
| Среда | Формат | Как обновляется |
|---|---|---|
| Claude | оригинал | — |
| Gemini CLI | `skills/` как есть | авто: `mac/sync.sh` раз в неделю делает `git pull` + `gemini skills link` |
| ChatGPT | `dist/chatgpt/<name>.zip` | вручную: Skills → Create → Upload, только изменённые из уведомления |
| Grok-бот | `dist/grok/ALL_SKILLS.md` или `<name>.md` | зависит от того, откуда бот берёт инструкции |
| Ask GPT / Ask Gemini | `scripts/load_skill.py <name>` | авто из локального клона: параметр `skill=` в инструменте |

## Установка на мак (один раз)
```bash
git clone git@github.com:<you>/skills-hub.git ~/skills-hub
chmod +x ~/skills-hub/mac/sync.sh && ~/skills-hub/mac/sync.sh
cp ~/skills-hub/mac/com.skills-hub.sync.plist ~/Library/LaunchAgents/
launchctl load ~/Library/LaunchAgents/com.skills-hub.sync.plist
```

## Добавить или убрать скилл
Правка `allowlist.txt` → следующий экспорт подхватит. Убранный из списка скилл удаляется из хаба.

## Откат
`git revert` нужного коммита — следующий sync вернёт старую версию в Gemini и инструменты. Отключить всё: `launchctl unload` на маке и пауза задачи в Claude.
