"""Request-time calendar for the shared front page (Gregorian, as announced)."""
from calendar import Calendar
from datetime import date
from html import escape
import re
from zoneinfo import ZoneInfo
from django.utils import timezone
from .events import COPY, EVENTS

LABELS = {
    "en": [["January","February","March","April","May","June","July","August","September","October","November","December"],["Mon","Tue","Wed","Thu","Fri","Sat","Sun"],["Monday","Tuesday","Wednesday","Thursday","Friday","Saturday","Sunday"],"Exhibition calendar","Previous month","Next month","Current month","Full calendar","No exhibitions are listed this month.","The calendar currently covers 2027.","Exhibitions this month"],
    "fa": [["ژانویه","فوریه","مارس","آوریل","مه","ژوئن","ژوئیه","اوت","سپتامبر","اکتبر","نوامبر","دسامبر"],["د","س","چ","پ","ج","ش","ی"],["دوشنبه","سه‌شنبه","چهارشنبه","پنج‌شنبه","جمعه","شنبه","یکشنبه"],"تقویم نمایشگاه‌ها","ماه قبل","ماه بعد","ماه جاری","تقویم کامل","برای این ماه نمایشگاهی در فهرست نیست.","تقویم فعلاً نمایشگاه‌های ۲۰۲۷ را پوشش می‌دهد.","نمایشگاه‌های این ماه"],
    "tr": [["Ocak","Şubat","Mart","Nisan","Mayıs","Haziran","Temmuz","Ağustos","Eylül","Ekim","Kasım","Aralık"],["Pzt","Sal","Çar","Per","Cum","Cmt","Paz"],["Pazartesi","Salı","Çarşamba","Perşembe","Cuma","Cumartesi","Pazar"],"Fuar takvimi","Önceki ay","Sonraki ay","Bu ay","Tam takvim","Bu ay için listelenen fuar yok.","Takvim şu anda 2027 yılını kapsıyor.","Bu ayki fuarlar"],
    "ar": [["يناير","فبراير","مارس","أبريل","مايو","يونيو","يوليو","أغسطس","سبتمبر","أكتوبر","نوفمبر","ديسمبر"],["ن","ث","ر","خ","ج","س","ح"],["الاثنين","الثلاثاء","الأربعاء","الخميس","الجمعة","السبت","الأحد"],"تقويم المعارض","الشهر السابق","الشهر التالي","الشهر الحالي","التقويم الكامل","لا توجد معارض مدرجة لهذا الشهر.","يغطي التقويم حاليًا عام ٢٠٢٧.","معارض هذا الشهر"],
    "ru": [["январь","февраль","март","апрель","май","июнь","июль","август","сентябрь","октябрь","ноябрь","декабрь"],["Пн","Вт","Ср","Чт","Пт","Сб","Вс"],["Понедельник","Вторник","Среда","Четверг","Пятница","Суббота","Воскресенье"],"Календарь выставок","Предыдущий месяц","Следующий месяц","Текущий месяц","Весь календарь","На этот месяц выставки не внесены.","Календарь пока охватывает 2027 год.","Выставки в этом месяце"],
    "zh": [["一月","二月","三月","四月","五月","六月","七月","八月","九月","十月","十一月","十二月"],["一","二","三","四","五","六","日"],["星期一","星期二","星期三","星期四","星期五","星期六","星期日"],"展会日历","上个月","下个月","本月","完整日历","本月暂无收录展会。","日历目前涵盖2027年的展会。","本月展会"],
    "it": [["gennaio","febbraio","marzo","aprile","maggio","giugno","luglio","agosto","settembre","ottobre","novembre","dicembre"],["Lun","Mar","Mer","Gio","Ven","Sab","Dom"],["Lunedì","Martedì","Mercoledì","Giovedì","Venerdì","Sabato","Domenica"],"Calendario fiere","Mese precedente","Mese successivo","Mese corrente","Calendario completo","Nessuna fiera in elenco per questo mese.","Il calendario copre al momento il 2027.","Fiere del mese"],
    "de": [["Januar","Februar","März","April","Mai","Juni","Juli","August","September","Oktober","November","Dezember"],["Mo","Di","Mi","Do","Fr","Sa","So"],["Montag","Dienstag","Mittwoch","Donnerstag","Freitag","Samstag","Sonntag"],"Messekalender","Voriger Monat","Nächster Monat","Aktueller Monat","Vollständiger Kalender","Für diesen Monat sind keine Messen eingetragen.","Der Kalender deckt derzeit das Jahr 2027 ab.","Messen in diesem Monat"],
}
SITE_TZ = ZoneInfo('Asia/Tehran')
DATED = tuple((i, row, date.fromisoformat(row['start']), date.fromisoformat(row['end']))
              for i, row in enumerate(EVENTS, 1))
FIRST = min(start for _, _, start, _ in DATED).replace(day=1)
LAST = max(end for _, _, _, end in DATED).replace(day=1)

def masthead_date_markup(lang):
    """Render the edition date at request time, using the calendar's timezone."""
    today = timezone.localdate(timezone=SITE_TZ)
    months, _, weekdays = LABELS[lang][:3]
    month = months[today.month - 1]
    weekday = weekdays[today.weekday()]
    digits = str.maketrans('0123456789', '۰۱۲۳۴۵۶۷۸۹' if lang == 'fa' else '٠١٢٣٤٥٦٧٨٩') if lang in ('fa', 'ar') else {}
    day, year = str(today.day).translate(digits), str(today.year).translate(digits)
    if lang == 'zh':
        label = f'{year}年{today.month}月{day}日 {weekday}'
    elif lang == 'de':
        label = f'{weekday}, {day}. {month} {year}'
    elif lang == 'ru':
        month = 'января февраля марта апреля мая июня июля августа сентября октября ноября декабря'.split()[today.month - 1]
        label = f'{weekday}, {day} {month} {year}'
    elif lang == 'tr':
        label = f'{day} {month} {year} {weekday}'
    elif lang == 'fa' or lang == 'ar':
        label = f'{weekday}، {day} {month} {year}'
    else:
        label = f'{weekday}, {day} {month} {year}'
    return f'<time class="edition-date" datetime="{today.isoformat()}">{escape(label)}</time>'


def shift(month, delta):
    year, offset = divmod(month.year*12 + month.month-1 + delta, 12)
    return date(year, offset+1, 1)

def selected_month(raw, today):
    current = today.replace(day=1)
    if not re.fullmatch(r'[0-9]{4}-[0-9]{2}', raw):
        return current
    try:
        requested = date.fromisoformat(raw+'-01')
    except ValueError:
        return current
    return requested if min(FIRST, current) <= requested <= max(LAST, current) else current

def render_home_calendar(request, lang):
    from .localized import localized_url
    months, weekdays, full_weekdays, title, prev, next_, reset, full, empty, coverage, month_events = LABELS[lang]
    today = timezone.localdate(timezone=SITE_TZ)
    current = today.replace(day=1)
    month = selected_month(request.GET.get('month', ''), today)
    before, after = shift(month, -1), shift(month, 1)
    day_order = list(Calendar(5 if lang in ('fa','ar') else 0).iterweekdays())
    weeks = Calendar(day_order[0]).monthdatescalendar(month.year, month.month)
    month_end = after.replace(day=1).toordinal()-1
    found = [entry for entry in DATED if entry[2].toordinal() <= month_end and entry[3] >= month]
    events_path=localized_url(lang, '/events/')
    digits = str.maketrans('0123456789', '۰۱۲۳۴۵۶۷۸۹' if lang=='fa' else '٠١٢٣٤٥٦٧٨٩') if lang in ('fa','ar') else {}
    def num(n):
        return str(n).translate(digits)
    def month_key(d):
        return d.isoformat()[:7]
    def month_label(d):
        y, m = num(d.year), months[d.month-1]
        return f'{y}年{m}' if lang=='zh' else f'{m} {y}'
    def day_label(d):
        d0, m = num(d.day), months[d.month-1]
        if lang=='zh':
            return f'{d.month}月{d0}日'
        if lang=='ru':
            months_gen = 'января февраля марта апреля мая июня июля августа сентября октября ноября декабря'.split()
            return f'{d0} {months_gen[d.month-1]}'
        if lang=='de':
            return f'{d0}. {m}'
        return f'{d0} {m}'
    def control(target, label, icon, direction, enabled):
        content=f'<span aria-hidden="true">{icon}</span>'
        if not enabled:
            return f'<span class="month-arrow is-disabled" aria-hidden="true">{content}</span>'
        name=escape(f'{label}: {month_label(target)}')
        return f'<a class="month-arrow" rel="{direction}" href="?month={month_key(target)}#home-calendar" aria-label="{name}" title="{name}">{content}</a>'
    th=''.join(f'<th scope="col"><abbr title="{escape(full_weekdays[i])}">{escape(weekdays[i])}</abbr></th>' for i in day_order)
    lines=[]
    for week in weeks:
        cells=[]
        for d in week:
            if d.month != month.month:
                cells.append('<td class="month-blank"></td>')
                continue
            mark = [row['name'] for _, row, start, end in found if start <= d <= end]
            attrs=f'datetime="{d.isoformat()}"'+(' aria-current="date"' if d==today else '')
            val=f'<time {attrs}>{num(d.day)}</time>'
            if mark:
                tip=escape(day_label(d)+': '+', '.join(mark))
                val=f'<a class="has-event" href="#month-event-list" aria-label="{tip}" title="{tip}">{val}</a>'
            cells.append(f'<td>{val}</td>')
        lines.append('<tr>'+''.join(cells)+'</tr>')
    if found:
        rows=[]
        for i, row, start, end in found:
            dates=f'<time datetime="{start}">{escape(day_label(start))}</time>'
            if end!=start:
                dates+=f' <span aria-hidden="true">–</span> <time datetime="{end}">{escape(day_label(end))}</time>'
            location=escape(COPY.get(lang,{}).get(row['place'],row['place']))
            rows.append(f'<li><a href="{events_path}#event-{i}"><bdi>{escape(row["name"])}</bdi></a><span>{dates} · {location}</span></li>')
        note=f'<h3 id="month-event-list">{escape(month_events)}</h3><ul class="month-events">{"".join(rows)}</ul>'
    else:
        note=f'<p class="month-empty">{escape(empty)}</p>'
        if month < FIRST or month > LAST:
            note+=f'<p class="month-empty month-coverage">{escape(coverage)}</p>'
    reset_link=(f'<a class="textlink month-reset" href="?month={month_key(current)}#home-calendar">{escape(reset)}</a>'
                if month!=current else '')
    return (f'<aside class="home-agenda" id="home-calendar" aria-labelledby="home-calendar-title" data-month="{month_key(month)}">'
            f'<div class="month-head"><h2 id="home-calendar-title">{escape(title)}</h2>'
            f'<a class="textlink" href="{events_path}">{escape(full)}</a></div>'
            f'<div class="month-switch">{control(before,prev,"‹","prev",before>=min(FIRST,current))}'
            f'<bdi id="visible-calendar-month">{escape(month_label(month))}</bdi>'
            f'{control(after,next_,"›","next",after<=max(LAST,current))}</div>'
            f'<table class="home-month-grid" aria-labelledby="visible-calendar-month">'
            f'<thead><tr>{th}</tr></thead><tbody>{"".join(lines)}</tbody></table>{note}{reset_link}</aside>')
