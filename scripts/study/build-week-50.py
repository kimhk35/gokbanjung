"""Assign the audited Haggai and Zechariah sources to six study days."""

import sys

sys.dont_write_bytecode = True

from weekly_allocation import Week


def allocate(week):
    for details in [
        ("주님을 우선에 두기", "Put the Lord first", "주님을 우선에 두기 위해 이번 주에 무엇을 바꾸고 싶나요?",
         "내 시간을 어떻게 쓸까요?", "How will I use my time?", "우리 가족은 주님께 중요한 무엇을 먼저 할 수 있나요?",
         "학개의 말씀에서 한 장면을 그리거나 몸짓으로 표현하고, 먼저 할 일을 골라 보세요."),
        ("일상에서 거룩함을 배우기", "Learn holiness in everyday life", "오늘 평범한 일 하나를 어떻게 주님께 드릴 수 있을까요?",
         "가정에서 하나님을 첫째로", "Put God first at home", "우리 집에서 복음을 배우는 시간을 어떻게 만들 수 있나요?",
         "함께 할 봉사나 가정 학습 한 가지를 정해 보세요."),
        ("주님과 함께 사는 백성", "Become a people who live with the Lord", "주님이 함께 거하시는 공동체를 만드는 데 내가 할 수 있는 일은 무엇인가요?",
         "성약을 기억해요", "Remember our covenants", "침례 성약은 예수님을 따라가는 데 어떤 도움을 주나요?",
         "침례 사진과 노래를 살펴보고 깨끗한 옷이 무엇을 떠올리게 하는지 이야기해요."),
        ("약속된 왕을 맞아들이기", "Welcome the promised King", "내 삶에 구주를 기쁘게 맞아들이는 모습은 어떤 모습인가요?",
         "겸손한 왕을 맞이해요", "Welcome the humble King", "예루살렘 사람들이 예수님을 보고 왜 기뻐했나요?",
         "예루살렘 입성 이야기나 영상을 보고 사람들의 기쁨을 표현해요."),
        ("예언과 성취를 연결하기", "Connect prophecy and fulfillment", "스가랴의 예언과 성취를 함께 읽을 때 구주에 대해 무엇을 더 알게 되나요?",
         "예수님에 대한 예언을 찾아요", "Find prophecies about Jesus", "선지자의 말씀과 신약전서 이야기는 어떻게 연결되나요?",
         "한 쌍의 성구를 골라 먼저 일어난 일과 나중에 일어난 일을 이야기해요."),
        ("주님을 만날 준비", "Prepare to meet the Lord", "구주를 다시 만날 준비를 위해 오늘 무엇을 실천할 수 있나요?",
         "구주를 기억해요", "Remember the Savior", "예수님의 이름 하나를 고른다면 그 이름은 나에게 어떤 뜻인가요?",
         "예수님의 이름 하나를 알아보고 이번 주에 실천할 일과 함께 그림에 담아 보세요."),
        ("휴식 · 이어 읽기", "Rest · Catch up", "", "휴식 · 이어 읽기", "Rest · Catch up", "", ""),
    ]:
        week.add_day(*details, rest=len(week.days) == 6)

    def add(day, sid, track="adult", **kwargs):
        return week.add(day, track, sid, **kwargs)

    def manual(day, first, last, label, track="adult", **kwargs):
        prefix = "가족 교재 · " if track == "family" else "교재 · "
        return week.section(day, track, "manual", first, last, prefix + label, **kwargs)

    def helps(day, first, last, label):
        return week.section(day, "adult", "helps", first, last, "경전 도움말 · " + label)

    def child(day, first, last, label):
        return week.section(day, "family", "children", first, last, "어린이용 자료 · " + label)

    def verses(day, sid, numbers, label):
        return week.verses(day, "adult", sid, numbers, label)

    def remainder(day, sid, label):
        return week.verses(day, "adult", sid, (), label, remaining=True)

    # Monday: place the two temple accounts directly after their respective prompts.
    intro = manual(1, None, "p3", "도입 · 성전과 백성의 회복")
    week.follows(1, "adult", intro, add(1, "gs-haggai"), add(1, "gs-zechariah"))
    temple = manual(1, "title2", "p7", "우선순위를 돌아보기")
    hag1 = add(1, "haggai1")
    hag2 = verses(1, "haggai2", range(1, 10), "학개 2:1~9 · 함께하시는 주님")
    week.follows(1, "adult", temple, hag1, hag2, add(1, "ezra4"))
    restoration = manual(1, "p8", "p8", "후기 성도들의 성전 재건과 비교하기")
    week.follows(1, "adult", restoration, add(1, "dc95"))
    family_history = manual(1, "p9", "p9", "성전과 가족 역사")
    week.follows(1, "adult", family_history,
                 week.media(1, "adult", "manual", "figure8", "동영상 · 프로보 시티센터 성전", "video"),
                 add(1, "vinson"), add(1, "love-thy-house"))
    hag_context = helps(1, None, "p_mb5VZ", "학개와 스룹바벨")
    week.media(1, "adult", "helps", "img_qs0RB", "그림 · 구약전서 연대표", "activity")
    hag2_end = remainder(1, "haggai2", "학개 2:10~23 · 축복과 인장")
    week.related(hag_context, hag1, hag2, hag2_end)
    bednar_context = helps(1, "p_ic4Uv", "p_czpjp", "너희의 행위를 살필지니라")
    week.follows(1, "adult", bednar_context, add(1, "bednar"))

    # Tuesday: the four exact passages called out in p10 stay adjacent.
    holiness = manual(2, "scripture_title2", "p10", "일상에서 주님께 거룩함")
    exodus = add(2, "ex28")
    z1 = verses(2, "zechariah1", range(1, 7), "스가랴 1:1~6 · 주님께 돌아오기")
    z3 = verses(2, "zechariah3", range(1, 8), "스가랴 3:1~7 · 깨끗한 옷을 입은 여호수아")
    z7 = verses(2, "zechariah7", range(8, 11), "스가랴 7:8~10 · 인애와 긍휼")
    z8_truth = verses(2, "zechariah8", range(16, 18), "스가랴 8:16~17 · 진실과 화평")
    week.follows(2, "adult", holiness, exodus, z1, z3, z7, z8_truth)
    helps(2, "p_qm8o3", "p_sf05D", "스가랴에 관하여")
    remainder(2, "zechariah1", "스가랴 1:7~21 · 회복에 대한 시현")
    branch = helps(2, "p_coc5t", "p_nsiAQ", "주의 종 싹")
    week.follows(2, "adult", branch,
                 remainder(2, "zechariah3", "스가랴 3:8~10 · 주님의 종 싹"), add(2, "zechariah6"))
    add(2, "zechariah4")
    gong_context = helps(2, "p_zR8LL", "p_yLdFB", "주님께 거룩함")
    week.follows(2, "adult", gong_context, add(2, "gong"))

    # Wednesday: chapters 2 and 8 and the promise in chapter 14 form one chain.
    future = manual(3, "p11", "p11", "주님이 함께하시는 예루살렘")
    z2 = verses(3, "zechariah2", (10, 11), "스가랴 2:10~11 · 주님이 우리 가운데 거하심")
    z8_future = verses(3, "zechariah8", range(1, 9), "스가랴 8:1~8 · 시온의 회복")
    z14_holy = verses(3, "zechariah14", (9, 10, 11, 20, 21), "스가랴 14:9~11, 20~21 · 평안과 거룩함")
    week.follows(3, "adult", future, z2, z8_future, z14_holy)
    week.related(intro, hag2, z14_holy)
    week.related(holiness, z14_holy)
    remainder(3, "zechariah2", "스가랴 2:1~9, 12~13 · 예루살렘에 주시는 약속")
    remainder(3, "zechariah7", "스가랴 7:1~7, 11~14 · 참된 금식")
    remainder(3, "zechariah8", "스가랴 8:9~15, 18~23 · 힘을 내어 평화를 사랑하기")
    bells = helps(3, "p_vskGk", "p_jdcS2", "말 방울에도 새겨지는 거룩함")
    bread = helps(3, "p_yv2P8", "p_yv2P8", "생명의 떡")
    week.follows(3, "adult", bread, add(3, "christofferson"))
    week.related(bells, z14_holy)
    priorities = add(3, "renlund-priorities")
    week.related(family_history, priorities)
    holy_music = helps(3, "p_z5Uqu", "p_z5Uqu", "음악 · 거룩함도 더욱")
    week.follows(3, "adult", holy_music, add(3, "more-holiness"))

    # Thursday: the triumphal entry is immediately followed by its fulfillment.
    entry = manual(4, "figure2_p1", "p13", "예언된 왕이 오시다")
    z9 = verses(4, "zechariah9", range(9, 12), "스가랴 9:9~11 · 예루살렘에 임하시는 왕")
    matt21 = add(4, "matt21")
    peter = add(4, "pet3")
    week.follows(4, "adult", entry, z9, matt21, peter)
    welcome = manual(4, "p17", "p18", "구주를 맞아들이는 선택")
    week.follows(4, "adult", welcome, add(4, "gs-messiah"),
                 week.media(4, "adult", "manual", "figure9", "동영상 · 예루살렘으로 승리의 입성을 하신 구주", "video"),
                 add(4, "rasband"))
    king_context = helps(4, "p_y4qLP", "p_qojR2", "스가랴가 본 겸손한 왕")
    week.related(welcome, z9)
    week.related(king_context, z9, matt21)
    remainder(4, "zechariah9", "스가랴 9:1~8, 12~17 · 시온의 구원")
    add(4, "zechariah10")
    kings_music = helps(4, "p_zZpQF", "p_uW5wx", "음악 · 오래 기다리던 만왕의 왕")
    week.follows(4, "adult", kings_music, add(4, "king-of-kings"))

    # Friday: keep the two prophecy and fulfillment pairs separate and contiguous.
    betrayal = manual(5, "p14", "p14", "은 삼십과 가룟 유다")
    z11 = verses(5, "zechariah11", (12, 13), "스가랴 11:12~13 · 은 삼십")
    matt26_betrayal = verses(5, "matt26", range(14, 17), "마태복음 26:14~16 · 배반의 대가")
    matt27 = add(5, "matt27")
    week.follows(5, "adult", betrayal, z11, matt26_betrayal, matt27)
    pierced = manual(5, "p15", "p15", "찔림과 다시 오심")
    z12 = verses(5, "zechariah12", (10,), "스가랴 12:10 · 그들이 바라볼 이")
    week.follows(5, "adult", pierced, z12, add(5, "john19"), add(5, "rev1"))
    silver = helps(5, "p_s4nhi", "p_inCSt", "은 삼십과 선한 목자")
    week.related(silver, z11, matt26_betrayal, matt27)
    remainder(5, "zechariah11", "스가랴 11:1~11, 14~17 · 목자와 두 막대기")
    remainder(5, "zechariah12", "스가랴 12:1~9, 11~14 · 예루살렘의 구원")
    future_church = helps(5, "p_cz1Me", "p_cz1Me", "교회의 미래와 예수 그리스도의 재림")
    week.follows(5, "adult", future_church, add(5, "nelson-future"))

    # Saturday: verse 14:9 is linked to its Wednesday assignment.
    coming = manual(6, "p16", "p16", "목자와 구주의 재림",
                    note="스가랴 14:9은 같은 주 3일차의 스가랴 14:9~11, 20~21 항목과 연결됩니다.")
    z13 = verses(6, "zechariah13", (6, 7), "스가랴 13:6~7 · 상처 입은 목자")
    z14_coming = verses(6, "zechariah14", range(1, 9), "스가랴 14:1~8 · 감람산에 오시는 주님")
    matt26_shepherd = verses(6, "matt26", (31,), "마태복음 26:31 · 목자와 흩어질 양")
    week.follows(6, "adult", coming, z13, z14_coming, matt26_shepherd, add(6, "dc45"))
    week.related(coming, z14_holy)
    help_index = manual(6, "figure3_p1", "p_tEEV6", "주간 참고 자료와 경전 도움말")
    final_help = helps(6, "p_t3gbQ", "p_kiF4W", "큰 전쟁과 예루살렘의 구원")
    week.related(help_index, hag_context, branch, final_help)
    week.related(final_help, z12, z14_coming, z14_holy)
    remainder(6, "zechariah13", "스가랴 13:1~5, 8~9 · 깨끗하게 하시는 주님")
    remainder(6, "zechariah14", "스가랴 14:12~19 · 주님을 예배하는 땅")
    nelson_context = helps(6, "p_fhmf5", "p_v1odr", "주 예수 그리스도께서 다시 오실 것입니다")
    week.follows(6, "adult", nelson_context, add(6, "nelson-coming"))
    renlund_context = helps(6, "p_xEkxz", "p_xEkxz", "구주를 만나기 위한 개인적인 준비")
    week.follows(6, "adult", renlund_context, add(6, "renlund"))
    music = helps(6, "p_lz7Ct", "p_lz7Ct", "음악 · 사랑하는 주 다시 오실 때")
    week.follows(6, "adult", music, add(6, "savior-comes"))
    helps(6, "p_aUvM9", None, "성전과 재림에 관한 이미지")
    week.media(6, "adult", "helps", "img_tijwQ", "그림 · 주님께 거룩함", "activity")

    family = "family"
    consider = manual(1, "title6", "p20", "시간과 우선순위", family)
    week.related(consider, hag1)
    early_choices = child(1, None, "p_t7NSO", "친절과 옳은 선택")
    week.follows(1, family, early_choices, add(1, "kindness", family), add(1, "good-choices", family),
                 add(1, "jesus-served", family))

    at_home = manual(2, "figure4_p1", "figure4_p1", "가정에서 복음 배우기", family)
    week.follows(2, family, at_home, add(2, "nelson-example", family))

    clean = manual(3, "scripture_title5", "p22", "깨끗한 옷과 침례 성약", family)
    week.related(clean, z3)
    week.follows(3, family, clean, add(3, "when-baptized", family),
                 week.media(3, family, "manual", "img4", "그림 · 침례", "activity"))
    covenant = child(3, "p_i8pA1", "p_bh0UL", "성약을 맺고 지키기")
    week.follows(3, family, covenant, add(3, "let-god", family))

    meet = manual(4, "scripture_title6", "p23", "예루살렘에 오신 왕", family)
    story = add(4, "story", family)
    story["printEdition"] = {
        "pages": "110~112",
        "ko": "https://www.churchofjesuschrist.org/bc/content/shared/content/korean/pdf/language-materials/36618_kor.pdf#page=119",
        "en": "https://www.churchofjesuschrist.org/bc/content/shared/content/english/pdf/language-materials/36618_eng.pdf#page=119",
    }
    week.related(meet, z9)
    week.follows(4, family, meet, story,
                 week.media(4, family, "manual", "figure10", "동영상 · 구주께서 예루살렘으로 가심", "video"))
    savior_song = child(4, "p_xK1jL", "p_eL521", "약속된 메시야")
    week.follows(4, family, savior_song, add(4, "sent-his-son", family))

    compare = manual(5, "p24", "p24", "예언과 성취 비교하기", family,
                     note="연결 자료에서 이미 배정된 예언과 신약전서의 성취 구절을 함께 열 수 있어요.")
    week.related(compare, z9, matt21, peter, z11, matt26_betrayal, z13, matt26_shepherd)
    need = child(5, "p_pV9oI", "p_pV9oI", "우리는 매일 예수님이 필요해요")
    week.follows(5, family, need, add(5, "need-jesus", family))
    patience = child(5, "p_nQ1wn", "p_nQ1wn", "성약을 기다린 카롤")
    week.follows(5, family, patience, add(5, "carol", family))

    names = child(6, "p_aA2B9", "p_aA2B9", "예수 그리스도의 이름")
    week.follows(6, family, names, add(6, "names-jesus", family))
    neighbor = child(6, "p_hNjSr", "p_hNjSr", "선한 이웃")
    week.follows(6, family, neighbor, add(6, "good-neighbor", family), add(6, "luke10", family))
    manual(6, "figure5_p1", None, "가족 더 읽기와 성전 그림", family)
    week.media(6, family, "manual", "figure6_img2", "활동지 · 예수 그리스도께서는 내 영을 깨끗하게 하실 수 있어요", "activity")

    expected = {
        "haggai1": 15, "haggai2": 23, "zechariah1": 21, "zechariah2": 13,
        "zechariah3": 10, "zechariah4": 14, "zechariah7": 14, "zechariah8": 23,
        "zechariah9": 17, "zechariah10": 12, "zechariah11": 17, "zechariah12": 14,
        "zechariah13": 9, "zechariah14": 21,
    }
    talks = {sid for sid, entry in week.entries.items() if "/general-conference/" in entry["path"]} | {"nelson-future"}
    for day in week.days:
        assigned = {task["sourceId"] for track in ("adult", "family") for task in day[track + "Tasks"]}
        assert len(assigned & talks) <= 2, (day["day"], sorted(assigned & talks))
        for sid in expected:
            assert not any(task["sourceId"] == sid for task in day["familyTasks"]), sid
    week.finish(expected)


if __name__ == "__main__":
    allocate(Week(50, "2026-12-07/2026-12-13"))
