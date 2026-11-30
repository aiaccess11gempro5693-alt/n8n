# Союзфарма: ролик «История одного флакона» (задача от Олега, 30.11.2026)

## Что нужно
Обучающий ролик по сценарию `scenariy-flakon.docx` (11 абзацев, ~3–3,5 мин, тема — лекарственная безопасность: путь флакона приёмка → хранение → отделение → назначение → введение → наблюдение → фармаконадзор).

Указания Олега (дословно по смыслу):
- **Фон №3** («Больничная аптека: белые стеллажи и выдвижные ящики, тележка, клиническая атмосфера») и **образ ведущей №8** («M08 · Шиньон, жемчуг») из `soyuzfarma_litvinova_review_v02.pdf`.
- **Расположение рук и положение в кадре — как на скрине** `primer-poza-ruk.webp`: ведущая по центру, в кадре по пояс, руки сложены в замок перед собой, белый халат с логотипом, фон — светлая аптека со стеллажами.
- **«В остальном всё как мы делали по тому аватару: такие же плашки, такие же титры, такой же дизайн»** — пользователь подтвердил: образец — **фарм-ролик 22.09.2026** (последняя версия визуальной системы `render/visual/` + монтаж `render/build_trend_video.py`: аватар на весь кадр, карточки-пункты с картинками появляются синхронно с речью, караоке-субтитры на белой плашке, Ken Burns, переходы). История и все решения — в `CLAUDE.md`, записи 17.09–22.09.2026.
- Плашки и картинки — генерировать через GPT (CometAPI, `gpt-image-2` — как в ветке Instagram, мост `call-brand-images.yml` / `tools/gen_brand_images.py` в ветке `claude/busy-edison-chik0w`) и/или Nano Banana, как в `render/visual/illustration.py`.
- **Голос:** ElevenLabs **Mariya Litvinova** `iEj6jdjLFMupQA9nJM6N` (клонированный, ru, женский, middle-aged) — проверено 30.11.2026, голос есть в аккаунте.

## Технические заметки
- Песочница без прямого интернета — всё через GitHub Actions (`.github/workflows/*.yml`); на 30.11.2026 MCP-инструменты GitHub отключены, диспатч — через `gh api -X POST repos/aiaccess11gempro5693-alt/n8n/actions/workflows/<file>/dispatches -f ref=<branch> -f inputs[...]=...`.
- HeyGen: загрузка файлов теперь только `POST https://api.heygen.com/v3/assets` (multipart, поле `file`; `v1/asset` закрыт 26.11.2026) — в ветке `claude/busy-edison-chik0w` мост `call-heygen-api.yml` поддерживает это через `content_type: multipart`. Клип: `POST /v3/videos` (`type: avatar`, `audio_asset_id`, `engine.type: avatar_iv`, `motion_prompt`, `aspect_ratio`), статус `GET /v3/videos/{id}`.
- Для нового образа (фон 03 + ведущая M08 + поза рук как на скрине) — сначала собрать кадр-фото (gpt-image-2/Nano Banana по PDF-референсам), затем создать из него фото-аватар в HeyGen.
- ElevenLabs: папка `scratch/<name>/` должна существовать на ветке до запуска TTS-моста.

## Статус на 30.11.2026 (первый рабочий чат) — сводка для продолжения

**Согласовано пользователем:**
- Кадр-образ ведущей — вариант Nano Banana (фон 03 + M08 + руки в замке). Итоговый исходник для HeyGen — `scratch/img/soyuz-host-final3.png` (то же фото, губы слегка приоткрыты для лип-синка + расширен кадр, чтобы над головой было место под заголовок; без изменения образа).
- Голос — Mariya Litvinova `iEj6jdjLFMupQA9nJM6N`, `eleven_multilingual_v2`, настройки «A» (увереннее/чище): `{"stability":0.65,"similarity_boost":0.6,"style":0.0,"use_speaker_boost":true,"speed":1.0}`.

**Готово:**
- Озвучка 11 абзацев: `scratch/soyuz-ttsA/01..11.mp3` (≈3:35). Ударения проверены Gemini (`tools/check_audio.py`, `scratch/img/soyuz-audiocheck-*.json`) — чисто. В абз. 8 для TTS написано «фармако надзор», «Росздрав надзор» (знак ударения ElevenLabs игнорирует; слитно читает «нАдзор»); в субтитрах — обычное написание (`narration.json`).
- HeyGen photo avatar: **`c70fa1d8eda02a59d0a4de52d7d29f6f`** («Союзфарма — Литвинова M08 v2», status completed). (Первый, `579ec8bc…`, — без запаса над головой, не использовать.)
- Аудио загружены в HeyGen как assets (`scratch/soyuz-audio-asset-NN.json`): 01 `fea026922e014c36949702820e360a6f`, 02 `a32683b833204c3981736e78af8a1c41`, 03 `a27aea922a7d45f39445d08522fc5f30`, 04 `d6ac39e5f71e43ca8e7183b85d649ab0`, 05 `79edebbe1b754f4a868708f15d3bb4a7`, 06 `3bb9c89fb6ba4ef7b1a8a5109085b30b`, 07 `b372cc19ce4649fab7999f6c23d397dc`, 08 `83d00714d1c04a5bb37229eedf0b1507`, 09 `a58e0f402b2d431b90fc694fec36b2df`, 10 `cf4a67f5f7c346699525d78734f000ba`, 11 `5b521dc6be874f8a9d0437b91316d8b9`.
- Пословные тайминги whisper (`scratch/soyuz-whisper-NN.json`) → `render/soyuz/build_word_layout.py` → `render/soyuz/word_layout.json` (реальные тайминги, не пропорциональная оценка).
- Монтаж: `render/soyuz/build_soyuz.py` — копия логики `render/build_trend_video.py` (образец 22.09.2026) на 11 сцен `sf1..sf11`; `--visual-only` строит смысловой разбор + картинки + карточки (`render/soyuz/visual_assets/`), без флага — финальная сборка из `$SOYUZ_CLIPS/scene-sfN.mp4` (по умолчанию `/tmp/soyuz-scenes`).
- Смысловой разбор 11 абзацев — `scratch/semantic-analysis-soyuzfarma-flakon.json`; картинки к карточкам дозаказываются (`ILLUSTRATION_REUSE=1` — переиспользует уже сгенерированные `scratch/illustration-sf*.png`).

**Блокер:** клипы HeyGen не сгенерированы — API-кошелёк HeyGen $0.50 (`Insufficient credit ... 'api' credits`), кредиты подписки (3830) через REST API не тратятся. Пользователь решил подключить HeyGen-коннектор в claude.ai и продолжить в новом чате.

**Следующие шаги:**
1. Через HeyGen-коннектор: пробный клип сцены 1 — avatar `c70fa1d8eda02a59d0a4de52d7d29f6f`, audio asset сцены 1, `avatar_iv` + `expressiveness: high` + motion prompt «руки остаются в замке на уровне талии, спокойные кивки, без больших жестов», 1080p 16:9. Показать пользователю, проверить, что списываются кредиты подписки.
2. Остальные 10 клипов → скачать в `/tmp/soyuz-scenes/scene-sfN.mp4` (домены файлов HeyGen из песочницы закрыты — качать через мост `call-heygen-api.yml`, он сам скачивает `video_url` по GET `/v3/videos/{id}`).
3. `python3 render/soyuz/build_word_layout.py` (пересчёт длительностей по клипам) → `python3 render/soyuz/build_soyuz.py --rebuild-visual` → покадровая проверка → отправить пользователю.
