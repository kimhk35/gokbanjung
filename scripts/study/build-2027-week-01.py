"""Assign the audited sources of 2027 week 1 (stored week 53) to six study days."""

import sys

sys.dont_write_bytecode = True

from english_edition import write_english
from weekly_allocation import Week

week = Week(53, "2026-12-28/2027-01-03", year=2027)
labels = {}

for index, details in enumerate([
    ("들려온 기도의 응답", "A prayer that was heard",
     "사가랴처럼 맡은 일을 하던 평범한 날에 하나님의 응답을 느낀 적이 있나요?",
     "오래 기도한 부부", "A couple who kept praying",
     "사가랴와 엘리사벳은 기도의 응답을 기다리는 친구에게 무슨 말을 해 줄까요?",
     "침례 요한이 태어난 이야기를 읽고, 사가랴처럼 말없이 몸짓으로 한 장면을 전해 보세요."),
    ("기다리는 동안에도 충실하게", "Faithful while waiting",
     "아직 이루어지지 않은 소망이 있을 때, 나는 무엇을 계속하고 싶나요?",
     "기도를 몸짓으로", "Acting out our prayers",
     "하나님 아버지께 감사한 일과 부탁드리고 싶은 일은 무엇인가요?",
     "기도할 때 말하는 것을 한 사람씩 몸짓으로 나타내고 서로 맞혀 보세요."),
    ("다시 열린 입, 찬송", "A voice restored in praise",
     "소망이 이루어졌을 때 사가랴가 가장 먼저 한 일은 나에게 무엇을 가르쳐 주나요?",
     "하나님의 계획을 돕는 사람", "Helping in God’s plan",
     "마리아와 엘리사벳은 하나님의 계획을 어떻게 도왔나요?",
     "내가 하나님의 사랑을 나누는 모습을 그림으로 그려 보세요."),
    ("말씀대로 내게 이루어지이다", "According to thy word",
     "다 이해하지 못한 채로도 주님께 ‘네’라고 답할 수 있게 하는 것은 무엇인가요?",
     "하나님께는 불가능이 없어요", "Nothing is impossible with God",
     "경전이나 우리 가족에게 있었던 놀라운 일에는 무엇이 있나요?",
     "놀라운 일을 하나씩 말할 때마다 누가복음 1장 37절을 함께 외쳐 보세요."),
    ("내 영혼이 주를 찬양하며", "My soul doth magnify the Lord",
     "주님이 나에게 하신 ‘큰 일’ 한 가지를 꼽는다면 무엇인가요?",
     "예수님은 누구의 아들일까요?", "Whose Son is Jesus?",
     "예수님이 하나님 아버지와 마리아의 아들이라는 사실은 왜 중요할까요?",
     "가족 사진을 보며 서로 닮은 점을 찾고, 예수님의 부모님에 대해 이야기해요."),
    ("하나님이 우리와 함께", "God with us",
     "‘예수’와 ‘임마누엘’이라는 이름 가운데 지금 나에게 더 필요한 이름은 무엇인가요?",
     "이번 주 이야기 다시 보기", "Looking back at the stories",
     "이번 주에 만난 네 사람 가운데 누구를 닮고 싶나요?",
     "영상을 보고 마리아, 요셉, 사가랴, 엘리사벳 역할을 나누어 짧은 역할극을 해 보세요."),
    ("휴식 · 이어 읽기", "Rest · Catch up", "", "휴식 · 이어 읽기", "Rest · Catch up", "", ""),
]):
    week.add_day(*details, rest=index == 6)


def named(task, en):
    labels[task["id"]] = en
    return task


def part(day, sid, first, last, ko, en, track="adult", **kwargs):
    return named(week.section(day, track, sid, first, last, ko, **kwargs), en)


def whole(day, sid, en, track="adult"):
    return named(week.add(day, track, sid), en)


def media(day, sid, anchor, ko, en, track="adult", kind="video"):
    return named(week.media(day, track, sid, anchor, ko, kind), en)


CFM, HELPS = "Come, Follow Me", "Scripture Helps"


def manual(day, first, last, ko, en, track="adult", **kwargs):
    prefix = "교재 · " if track == "adult" else "가족 교재 · "
    return part(day, "manual", first, last, prefix + ko, f"{CFM} · {en}", track, **kwargs)


def helps(day, first, last, ko, en):
    return part(day, "helps", first, last, "경전 도움말 · " + ko, f"{HELPS} · {en}")


# Monday: the introduction, its two authors, then the temple scene and its table.
intro = manual(1, None, "p_ucUgN", "도입 · 불가능해 보이는 일", "Introduction · What seems impossible")
week.follows(1, "adult", intro, whole(1, "gs-matthew", "Guide to the Scriptures · Matthew"),
             whole(1, "gs-luke", "Guide to the Scriptures · Luke"))
church = manual(1, "p_vV1tU", "p_xibJK", "고대 교회와 회복된 교회", "The ancient Church and the restored Church")
temple = part(1, "luke1", None, "p17", "누가복음 1:1~17 · 성전에 나타난 천사", "Luke 1:1–17")
week.follows(1, "adult", church, temple)
article = manual(1, "p_aYSSX", "p_cEe9j", "신앙개조와 그림", "The sixth article of faith and a painting")
week.follows(1, "adult", article, whole(1, "aof6", "Articles of Faith 1:6"))
helps(1, None, "title2", "이번 주 한눈에 보기", "This week at a glance")
abijah = helps(1, "title_number11", "p24", "아비야 반열과 분향", "The course of Abia and the incense")
elias = helps(1, "title_number13", "p28", "엘리야의 심령과 능력", "The spirit and power of Elias")
week.related(abijah, temple)
week.related(elias, temple)

# Tuesday: the unanswered prayer, the angel’s reply, and the linked message.
waiting = manual(2, "p_mLCMA", "p_oy81u", "의로운 소망이 이루어지지 않을 때", "When righteous desires are unfulfilled")
answer = part(2, "luke1", "p18", "p25", "누가복음 1:18~25 · 때가 이르면", "Luke 1:18–25")
week.follows(2, "adult", waiting, answer)
week.related(waiting, temple)
helps(2, "title_number12", "p26", "자녀가 없던 부부", "A couple without children")
week.follows(2, "adult",
             manual(2, "p_fq6GX", "p_fq6GX", "홀런드 회장의 약속", "President Holland’s promise"),
             whole(2, "holland", "Jeffrey R. Holland · Waiting on the Lord"))
manual(2, "p_h7Xwk", "p_h7Xwk", "기다리는 동안 주님이 바라시는 것", "What the Lord expects while I wait")

# Wednesday: the birth of John, then hope that outlasts disappointment.
praise = manual(3, "p_a0EmY", "p_a0EmY", "소망이 이루어진 뒤의 신앙", "Faith after the blessing comes")
birth = part(3, "luke1", "title7", "p80", "누가복음 1:57~80 · 요한의 탄생과 사가랴의 예언", "Luke 1:57–80")
week.follows(3, "adult", praise, birth)
week.related(helps(3, "title_number18", "p35", "구원의 뿔", "An horn of salvation"), birth)
more = manual(3, "p_ox1Wu", "p_ox1Wu", "더 볼 자료", "More resources")
week.follows(3, "adult", more,
             media(3, "manual", "figure8", "동영상 · 침례 요한의 명명", "Video · The Naming of John the Baptist"),
             whole(3, "andersen", "Neil L. Andersen · The Triumph of Hope"))

# Thursday: prophecies of Mary come before her conversation with the angel.
mary = manual(4, "p_xxLCS", "p_izJlg", "예언된 어머니, 마리아", "Mary, a mother foretold")
week.follows(4, "adult", mary, whole(4, "1ne11", "1 Nephi 11:13–20"), whole(4, "mosiah3", "Mosiah 3:8"),
             whole(4, "alma7", "Alma 7:10"))
talk = manual(4, "p_vQM1R", "p_kzIIV", "마리아와 천사의 대화", "Mary’s conversation with the angel")
annunciation = part(4, "luke1", "title4", "p38", "누가복음 1:26~38 · 천사의 소식과 마리아의 대답", "Luke 1:26–38")
week.follows(4, "adult", talk, annunciation)
week.related(intro, annunciation)
week.related(manual(4, "p_ifkj1", "p_ifkj1", "능하지 못하심이 없느니라", "With God nothing shall be impossible"),
             annunciation)
week.related(helps(4, "title_number14", "p34", "가브리엘, 마리아, 하나님의 아들", "Gabriel, Mary, and the Son of God"),
             annunciation)

# Friday: Mary’s song and the hymn and videos printed after it.
magnify = manual(5, "p_ymDXN", "p_jTCsw", "마리아의 간증", "Mary’s testimony")
song = part(5, "luke1", "title5", "p56", "누가복음 1:39~56 · 엘리사벳을 찾아간 마리아", "Luke 1:39–56")
week.follows(5, "adult", magnify, song)
music = manual(5, "p_aGlC0", "p_iMLND", "찬송과 영상", "Music and videos")
week.follows(5, "adult", music, whole(5, "come-lord-jesus", "Hymn · Come, Lord Jesus"),
             media(5, "manual", "figure9", "동영상 · 마리아에게 그리스도의 탄생을 예견하는 천사",
                   "Video · An Angel Foretells Christ’s Birth to Mary"),
             media(5, "manual", "figure10", "동영상 · 함께 기뻐하는 마리아와 엘리사벳",
                   "Video · Mary and Elisabeth Rejoice Together"),
             media(5, "manual", "figure11", "동영상 · 예수의 어머니, 마리아 (영어)",
                   "Video · Mary, the Mother of Jesus"))
helps(5, "title20", None, "더 알아보기와 그림", "Learn more, videos, and images")

# Saturday: Joseph, the genealogy, and the names of the Savior.
joseph = manual(6, "p_qBoEb", "p_qBoEb", "준비된 사람, 요셉", "Joseph, a man prepared")
matt_birth = part(6, "matt1", "title3", None, "마태복음 1:18~25 · 요셉의 선택", "Matthew 1:18–25")
week.follows(6, "adult", joseph, matt_birth)
titles = manual(6, "p_dOyNn", "p_dOyNn", "예수 그리스도의 칭호", "The titles of Jesus Christ")
week.follows(6, "adult", titles,
             whole(6, "teach-christ", "Teaching in the Savior’s Way · Teach about Jesus Christ"))
week.related(titles, matt_birth, annunciation)
line = part(6, "matt1", None, "p17", "마태복음 1:1~17 · 예수 그리스도의 계보", "Matthew 1:1–17")
manual(6, "p_h1Wql", "p_srYG6", "경전 도움말의 질문", "Questions for the Scripture Helps")
week.related(helps(6, "title_number2", "p12", "계보와 다섯 여인", "The genealogy and five women"), line)
week.related(helps(6, "title_number5", "p22", "약혼, 요셉의 선택, 두 이름", "Espousal, Joseph’s choice, and two names"),
             matt_birth)


# Children and family course.
def family(day, first, last, ko, en):
    return manual(day, first, last, ko, en, "family")


pray = family(1, "p_keek7", "p_jdjcA", "내 기도에 응답하세요", "Heavenly Father answers my prayers")
week.follows(1, "family", pray, whole(1, "story-john", "New Testament Stories · John the Baptist Is Born", "family"),
             whole(1, "porter", "Susan H. Porter · Pray, He Is There", "family"))
week.related(pray, temple, answer, birth)
family(2, "p_dnmnc", "p_dnmnc", "노래 · 어린이의 기도", "Song · A Child’s Prayer")
week.follows(2, "family", family(2, "p_fD37S", "p_fD37S", "기도 몸짓 놀이", "Acting out prayer topics"),
             media(2, "manual", "img_aBAjN", "활동 페이지 · 하나님 아버지는 내 기도에 응답하세요",
                   "Activity page · Heavenly Father answers my prayers", "family", "activity"))
plan = family(3, "p_ys5Vj", "p_mnInt", "하나님의 계획을 이루는 사람", "God can use me in His plan")
week.follows(3, "family", plan,
             whole(3, "story-angels", "New Testament Stories · Angels Visit Mary and Joseph", "family"))
week.related(plan, annunciation, song, birth)
nothing = family(4, "p_zydNF", "p_kUuk0", "불가능한 일이 없어요", "With God nothing is impossible")
week.related(nothing, annunciation)
son = family(5, "p_diDFc", "p_zCKdA", "하나님 아버지와 마리아의 아들", "The Son of Heavenly Father and Mary")
week.related(son, annunciation)
media(6, "manual", "figure12", "동영상 · 침례 요한이 태어났어요", "Video · John the Baptist Is Born", "family")
media(6, "manual", "figure13", "동영상 · 천사들이 마리아와 요셉을 찾아왔어요",
      "Video · Angels Visit Mary and Joseph", "family")

week.finish({"matt1": 25, "luke1": 80})
write_english(week, labels, "2026-12-27")
