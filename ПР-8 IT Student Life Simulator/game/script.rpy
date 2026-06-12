## ============================================================
##  IT Student Life Simulator
##  Главный сценарий
## ============================================================

# ---------- ПЕРЕМЕННЫЕ ----------
default score_skills = 0       # очки навыков (программирование)
default score_motivation = 0   # очки мотивации
default score_rest = 0         # очки отдыха

# ---------- ПЕРСОНАЖИ ----------
define artem   = Character("Артём",    color="#2A6F97") # Глубокий синий вместо блёклого голубого
define amina   = Character("Амина",    color="#C94A70") # Насыщенный розово-малиновый вместо бледного
define daniyar = Character("Данияр",   color="#387A57") # Тёмно-зелёный вместо светлого салатового
define teacher = Character("Ержан",    color="#A66E00") # Горчично-коричневый вместо светло-жёлтого
# Стандартный ADV-персонаж для закадрового текста
define narrator = Character(None, kind=adv) 

# ---------- ГЛАВНОЕ МЕНЮ ----------
label splashscreen:
    return

label start:

    ## ── СЦЕНА 1: Первый день ──────────────────────────────────
    scene bg_college_exterior with fade:
        xysize (1.0, 1.0)
    # Атмосфера: Спокойная, учебная, мотивирующая
    play music "audio/study.mp3" loop fadeout 1.0

    show artem_neutral at center
    with dissolve

    narrator "Сентябрь. ASTANA POLITECHNIC. Первый день первого курса."
    narrator "Солнце светит. Рюкзак тяжёлый. Всё впереди."

    artem "Ну… вот и колледж."
    artem "Надеюсь, здесь будет нормально."

    scene bg_classroom with fade:
        xysize (1.0, 1.0)
    # Продолжаем играть учебную атмосферу на парах
    show teacher_normal at center
    with dissolve

    teacher "Добро пожаловать на курс программирования."
    teacher "Через три года кто-то из вас станет сильным разработчиком…"
    teacher "…а кто-то останется мечтателем."

    hide teacher_normal
    show artem_neutral at left
    show daniyar_cheerful at right
    with dissolve

    daniyar "Артём! Ты тоже сюда попал? Отлично!"
    artem "Данияр? Ха, не ожидал тебя здесь увидеть."
    daniyar "После пар — пойдём гулять? Тут рядом классный торговый центр."

    ## ── ПЕРВЫЙ ВЫБОР ──────────────────────────────────────────
    hide daniyar_cheerful
    hide artem_neutral
    scene bg_college_exterior with fade:
        xysize (1.0, 1.0)
    show artem_neutral at center
    with dissolve

    artem "Пары закончились. Что делать дальше?"

    menu choice_day1:
        "🎮 Пойти домой и поиграть":
            $ score_rest += 1
            jump night_games

        "📚 Посмотреть курсы по Python":
            $ score_skills += 2
            $ score_motivation += 1
            jump night_study

        "🚶 Пойти гулять с Данияром":
            $ score_rest += 2
            jump night_walk


    ## ── ВЕТКА: Игры ───────────────────────────────────────────
    label night_games:
        scene bg_artem_room_night with fade:
            xysize (1.0, 1.0)
        # Атмосфера: Ночной вайб за компом
        play music "audio/night_coding.mp3" loop fadeout 1.0
        show artem_tired at center
        with dissolve

        artem "Ладно… только пару часиков."
        narrator "Пара часиков превратилась во всю ночь."
        artem "Уже 5 утра?! Серьёзно?!"
        jump morning_scene


    ## ── ВЕТКА: Учёба ──────────────────────────────────────────
    label night_study:
        scene bg_artem_room_night with fade:
            xysize (1.0, 1.0)
        # Атмосфера: Концентрация и поздний кодинг
        play music "audio/night_coding.mp3" loop fadeout 1.0
        show artem_neutral at center
        with dissolve

        artem "Ладно, посмотрю что это за Python такой."
        narrator "Артём открывает YouTube. Первый урок. Второй. Третий."
        artem "О, оказывается print('Hello World') — это несложно!"
        narrator "К полуночи у Артёма есть первый мини-скрипт."
        show artem_happy at center
        with dissolve
        artem "Это… на самом деле интересно."
        jump morning_scene


    ## ── ВЕТКА: Прогулка ───────────────────────────────────────
    label night_walk:
        scene bg_street_day with fade:
            xysize (1.0, 1.0)
        # Для обычной прогулки оставим фоновую учебную/дневную тему
        play music "audio/study.mp3" loop fadeout 1.0
        show artem_happy at left
        show daniyar_cheerful at right
        with dissolve

        daniyar "Видел? В кафе новое меню! Пошли!"
        artem "Ха, ладно. Один вечер ничего не решит."
        narrator "Хороший вечер. Смех, разговоры, отдых."
        narrator "Артём возвращается домой в 22:00. Спокойный и отдохнувший."
        jump morning_scene


    ## ── СЦЕНА 3: Утро ─────────────────────────────────────────
    label morning_scene:
        scene bg_artem_room_night with fade:
            xysize (1.0, 1.0)
        show artem_tired at center
        with dissolve
        play sound "audio/alarm.wav"

        narrator "Пи-пи-пи! Будильник. 7:30 утра."

        menu choice_morning:
            "😴 Поспать ещё 30 минут":
                $ score_rest += 1
                # Атмосфера: Осознание лени и пропущенного времени
                play music "audio/sad_moment.mp3" loop fadeout 1.0
                show artem_sad at center
                with dissolve
                narrator "30 минут стали двумя часами. Артём опоздал."
                artem "Ай, ладно… не смертельно."
                jump scene_amina

            "✅ Встать и пойти на пары":
                $ score_skills += 1
                $ score_motivation += 1
                # Атмосфера: Бодрый настрой на учёбу
                play music "audio/study.mp3" loop fadeout 1.0
                show artem_neutral at center
                with dissolve
                narrator "Артём встаёт вовремя. Он один из первых в аудитории."
                jump scene_amina

            "📱 Прогулять и смотреть YouTube":
                $ score_rest += 1
                # Атмосфера: Потеря времени
                play music "audio/sad_moment.mp3" loop fadeout 1.0
                show artem_lazy at center
                with dissolve
                narrator "Артём открывает телефон. Ролик за роликом…"
                narrator "День прошёл мимо."
                jump scene_amina


    ## ── СЦЕНА 4: Разговор с Аминой ────────────────────────────
    label scene_amina:
        scene bg_library with fade:
            xysize (1.0, 1.0)
        # Атмосфера: Развитие, разговор про хакатон, учебный вайб
        play music "audio/study.mp3" loop fadeout 1.0
        show amina_calm at left
        show artem_neutral at right
        with dissolve

        amina "Привет. Ты из нашей группы, да? Артём?"
        artem "Да. А ты… Амина, кажется?"
        amina "Верно. Слушай, ты уже думал о своих проектах?"
        artem "Проектах? Мы только начали учиться…"
        show amina_serious at left
        with dissolve
        amina "Одной учёбы мало. Настоящий опыт появляется,"
        amina "когда ты сам что-то создаёшь."
        artem "Хм… не думал об этом."
        show amina_smile at left
        with dissolve
        amina "Я участвую в хакатоне на следующей неделе. Подумай, может присоединишься?"
        jump scene_project


    ## ── СЦЕНА 5: Первый проект ────────────────────────────────
    label scene_project:
        scene bg_artem_room_night with fade:
            xysize (1.0, 1.0)
        show artem_neutral at center
        with dissolve

        artem "Что сделать для начала?"

        menu choice_project:
            "🖩 Сделать простой калькулятор":
                $ score_skills += 2
                # Атмосфера: Ночной кодинг над проектом
                play music "audio/night_coding.mp3" loop fadeout 1.0
                show artem_happy at center
                with dissolve
                narrator "Артём пишет калькулятор. Работает! Небольшой, но настоящий проект."
                artem "Я… сам это написал. Это круто!"
                jump scene_end_year1

            "😴 Забить и отдохнуть":
                $ score_rest += 2
                # Атмосфера: Разочарование и лень
                play music "audio/sad_moment.mp3" loop fadeout 1.0
                show artem_sad at center
                with dissolve
                narrator "Артём закрывает ноутбук. 'Потом сделаю.'"
                narrator "Потом не наступает."
                jump scene_end_year1

            "🌐 Сделать мини-сайт и выложить в интернет":
                $ score_skills += 3
                $ score_motivation += 2
                # Атмосфера: Усиленная ночная работа над сайтом
                play music "audio/night_coding.mp3" loop fadeout 1.0
                show artem_confident at center
                with dissolve
                narrator "Артём тратит неделю. HTML, CSS, немного JavaScript."
                narrator "Сайт выходит в интернет. Первый живой проект!"
                artem "Вот это да… его может увидеть весь мир!"
                jump scene_end_year1


    ## ── СЦЕНА 6: Конец первого курса ─────────────────────────
    label scene_end_year1:
        scene bg_classroom with fade:
            xysize (1.0, 1.0)
        show teacher_normal at center
        with dissolve

        teacher "Итоги первого курса."

        if score_skills >= 5:
            # Хорошие результаты — мотивирующая музыка
            play music "audio/study.mp3" loop fadeout 1.0
            show teacher_normal at center
            teacher "Есть студенты, которые уже показывают реальные результаты."
            teacher "Продолжайте — вы на правильном пути."
            show artem_happy at right
            with dissolve
            artem "Я чувствую, что расту."
        elif score_skills >= 3:
            play music "audio/study.mp3" loop fadeout 1.0
            teacher "Средние результаты. Учёба идёт, но потенциал выше."
            show artem_neutral at right
            with dissolve
            artem "Надо стараться больше."
        else:
            # Осознание потерянного времени и долгов
            play music "audio/sad_moment.mp3" loop fadeout 1.0
            teacher "Есть долги. Пора серьёзнее относиться к учёбе."
            show artem_sad at right
            with dissolve
            artem "Как-то незаметно год прошёл…"

        jump scene_summer


    ## ── СЦЕНА 7: Летние каникулы ─────────────────────────────
    label scene_summer:
        scene bg_street_day with fade:
            xysize (1.0, 1.0)
        show artem_happy at center
        with dissolve

        narrator "Лето! Три месяца свободы."
        artem "Что делать этим летом?"

        menu choice_summer:
            "🎮 Играть всё лето":
                $ score_rest += 2
                play music "audio/sad_moment.mp3" loop fadeout 1.0
                narrator "Лето прошло в играх. Весело, но ничего нового."
                jump scene_year2

            "🏋️ Отдыхать и заниматься спортом":
                $ score_rest += 3
                $ score_motivation += 1
                play music "audio/study.mp3" loop fadeout 1.0
                narrator "Артём отдыхает, гуляет, занимается спортом."
                narrator "На второй курс идёт энергичным и здоровым."
                jump scene_year2

            "💻 Изучать фриланс и делать проекты":
                $ score_skills += 3
                $ score_motivation += 2
                # Атмосфера: Работа, фриланс, кодинг ради будущего
                play music "audio/night_coding.mp3" loop fadeout 1.0
                narrator "Артём регистрируется на биржах. Первый маленький заказ."
                narrator "Заработок небольшой, но опыт — бесценный."
                show artem_confident at center
                with dissolve
                artem "Я зарабатываю своим кодом. Пусть немного, но это реально!"
                jump scene_year2


    ## ── СЦЕНА 8: Второй курс ─────────────────────────────────
    label scene_year2:
        scene bg_classroom with fade:
            xysize (1.0, 1.0)
        # Атмосфера: Сравнение себя с успешной Аминой
        play music "audio/sad_moment.mp3" loop fadeout 1.0
        show amina_calm at left
        show artem_neutral at right
        with dissolve

        amina "Привет! Как лето?"
        artem "Нормально. У тебя?"
        show amina_smile at left
        amina "Я сделала три проекта и попала в топ-10 хакатона в Алматы!"
        artem "Серьёзно?!"
        show amina_serious at left
        amina "Время идёт быстро, Артём. Очень быстро."
        narrator "Артём смотрит вокруг. Некоторые одногруппники уже проходят практику."
        narrator "Кто-то уже подрабатывает. Время действительно уходит."

        jump scene_internship


    ## ── СЦЕНА 9: Стажировка ──────────────────────────────────
    label scene_internship:
        scene bg_it_office with fade:
            xysize (1.0, 1.0)
        # Атмосфера: IT-мероприятия, предложение стажировки
        play music "audio/hackathon.mp3" loop fadeout 1.0
        show teacher_strict at center
        with dissolve

        teacher "Есть возможность стажировки в IT-компании."
        teacher "Нужны базовые знания Python и желание развиваться."
        teacher "Кто хочет попробовать?"

        hide teacher_strict
        show artem_neutral at center
        with dissolve

        menu choice_internship:
            "❌ Не идти — страшно и неудобно":
                $ score_rest += 1
                play music "audio/sad_moment.mp3" loop fadeout 1.0
                show artem_sad at center
                with dissolve
                artem "Я… наверное, ещё не готов."
                narrator "Возможность уходит."
                jump scene_year3

            "🚀 Пойти, попробовать без подготовки":
                $ score_skills += 1
                $ score_motivation += 1
                play music "audio/hackathon.mp3" loop fadeout 1.0
                show artem_neutral at center
                with dissolve
                narrator "Артём идёт. Трудно, много непонятного."
                narrator "Но опыт есть опыт."
                artem "Страшно, но я не жалею."
                jump scene_year3

            "📖 Усиленно готовиться и собрать портфолио":
                $ score_skills += 4
                $ score_motivation += 3
                # Подготовка к стажировке до ночи
                play music "audio/night_coding.mp3" loop fadeout 1.0
                show artem_confident at center
                with dissolve
                narrator "Артём тратит месяц на подготовку. GitHub, проекты, резюме."
                narrator "На стажировке его замечают с первой недели."
                artem "Подготовка стоила каждой минуты."
                jump scene_year3


    ## ── СЦЕНА 10: Третий курс ────────────────────────────────
    label scene_year3:
        scene bg_hackathon with fade:
            xysize (1.0, 1.0)
        show artem_neutral at center
        with dissolve

        narrator "Третий курс. Финишная прямая."
        narrator "Артём оглядывается назад и видит все свои решения."

        if score_skills >= 10:
            # Успешная ветка — технологичная музыка
            play music "audio/hackathon.mp3" loop fadeout 1.0
            show artem_confident at center
            with dissolve
            artem "Я сделал много. Проекты, стажировка, хакатоны."
            artem "Я готов к настоящей работе."
        elif score_skills >= 5:
            play music "audio/study.mp3" loop fadeout 1.0
            show artem_neutral at center
            artem "Я учился. Справлялся. Мог бы больше, но — ладно."
        else:
            # Герой не справился
            play music "audio/sad_moment.mp3" loop fadeout 1.0
            show artem_sad at center
            artem "Три года… и что у меня есть?"

        jump scene_final_choice


    ## ── СЦЕНА 11: Финальный выбор ────────────────────────────
    label scene_final_choice:
        scene bg_graduation with fade:
            xysize (1.0, 1.0)
        show artem_neutral at center
        with dissolve

        narrator "Выпускной. Диплом в руках. Вся жизнь впереди."
        artem "И что дальше?"

        menu choice_final:
            "🌊 Жить «как получится»":
                jump ending_lost

            "🏢 Найти стабильную работу":
                jump ending_stable

            "🌟 Рискнуть ради большой цели":
                if score_skills >= 8:
                    jump ending_success
                else:
                    jump ending_stable_risk


    ## ── КОНЦОВКА 1: Потерянный потенциал ─────────────────────
    label ending_lost:
        scene bg_artem_room_night with fade:
            xysize (1.0, 1.0)
        # Атмосфера: Плохая концовка, упущенное время
        play music "audio/sad_moment.mp3" loop fadeout 1.0
        show artem_sad at center
        with dissolve

        narrator "Прошло два года после выпуска."
        artem "Когда-нибудь я тоже стану успешным…"
        narrator "Артём смотрит видео об успешных разработчиках."
        narrator "Лайкает. Сохраняет. Мечтает."
        narrator "Но ничего не делает."
        show artem_tired at center
        with dissolve
        artem "Просто надо найти правильный момент…"
        narrator "Момент так и не нашёлся."

        narrator "КОНЦОВКА 1: Потерянный потенциал"
        narrator "Успех не приходит к тем, кто только ждёт."

        jump credits


    ## ── КОНЦОВКА 2: Стабильная жизнь ─────────────────────────
    label ending_stable:
        scene bg_it_office with fade:
            xysize (1.0, 1.0)
        # Спокойная рабочая атмосфера
        play music "audio/study.mp3" loop fadeout 1.0
        show artem_neutral at center
        with dissolve

        narrator "Артём работает junior-разработчиком в IT-компании."
        artem "Хорошая работа. Нормальная зарплата. Стабильность."
        show artem_happy at center
        with dissolve
        narrator "Он доволен. У него есть всё необходимое."
        narrator "Иногда он думает…"
        show artem_neutral at center
        artem "Интересно, а что было бы, если бы я тогда не сдался?"
        narrator "Но эта мысль быстро уходит."
        narrator "Жизнь хорошая. И этого достаточно."

        narrator "КОНЦОВКА 2: Стабильная жизнь"
        narrator "Хорошие решения дают хорошую жизнь."
        narrator "Но великие решения — меняют всё."

        jump credits


    ## ── КОНЦОВКА 2b: Риск без подготовки ─────────────────────
    label ending_stable_risk:
        scene bg_it_office with fade:
            xysize (1.0, 1.0)
        # Атмосфера: Сожаление и разочарование
        play music "audio/sad_moment.mp3" loop fadeout 1.0
        show artem_sad at center
        with dissolve

        narrator "Артём пытался рискнуть, но без нужных навыков."
        narrator "Несколько отказов. Разочарование."
        show artem_neutral at center
        artem "Ладно… начну с малого. Найду обычную работу."
        narrator "Он находит работу. Средняя зарплата, стабильность."
        narrator "И каждый день он думает: 'Надо было лучше готовиться.'"

        narrator "КОНЦОВКА 2: Стабильная жизнь"
        narrator "Риск без подготовки — это не смелость, а лотерея."

        jump credits


    ## ── КОНЦОВКА 3: Большой успех ────────────────────────────
    label ending_success:
        scene bg_hackathon with fade:
            xysize (1.0, 1.0)
        # Атмосфера: Энергичный финал, получение оффера, триумф!
        play music "audio/hackathon.mp3" loop fadeout 1.0
        show artem_confident at center
        with dissolve

        narrator "Третий курс. Артём получает письмо."
        show artem_happy at center
        with dissolve
        artem "Это… оффер? От крупной IT-компании?!"
        narrator "Три года работы, проектов, хакатонов и отказов."
        narrator "Всё это привело сюда."
        show amina_smile at left
        with dissolve
        amina "Я говорила — ты можешь. Поздравляю, Артём!"
        show artem_confident at right
        artem "Спасибо. Ты тоже меня вдохновляла."
        hide amina_smile
        scene bg_it_office with fade:
            xysize (1.0, 1.0)
        show artem_confident at center
        with dissolve
        narrator "Через год — переезд. Новый офис. Новые задачи."
        narrator "Артём стал разработчиком международного уровня."
        narrator "Но он помнит: это началось с маленьких решений."
        show artem_happy at center
        artem "Успех — это не удача."
        artem "Это сумма всех твоих маленьких выборов."

        narrator "КОНЦОВКА 3: Большой успех"
        narrator "Успех строится из маленьких ежедневных решений."
        narrator "Каждый выбор имеет значение."

        jump credits


    ## ── ТИТРЫ ────────────────────────────────────────────────
    label credits:
        scene black with fade:
            xysize (1.0, 1.0)
        stop music fadeout 3.0

        centered "IT Student Life Simulator"
        centered "Разработано с любовью к программированию"
        centered " "
        centered "Спасибо, что прошли игру!"
        centered " "
        centered "Помни: твоё будущее в твоих руках."

        return